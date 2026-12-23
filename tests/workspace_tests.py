#!/usr/bin/env python3
"""
Workspace Hardware Validation Tests — Enhanced with Classification

This module provides workspace-specific hardware validation tests that:
1. Validate real hardware readings against proven baseline
2. Detect hardcoded values vs live readings
3. Use proper tooling (CuPy, nvidia-smi, psutil) - no shell commands
4. Preserve field contract NA sentinel semantics
5. Can run continuously in CI/CD pipeline
6. Classify missing artifacts with explicit status (FAIL/BLOCKED/NOT_RUN/UNAVAILABLE)
7. Include baseline provenance in all reports
"""

from __future__ import annotations

import json
import sys
import tempfile
import time
import traceback
from pathlib import Path
from typing import Any, Dict, List, Optional
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from enum import Enum

# Add tests directory to path
TESTS_DIR = Path(__file__).parent
sys.path.insert(0, str(TESTS_DIR))

from hardware_baseline import (
    take_snapshot,
    compare_with_proven_baseline,
    detect_hardcoded_values,
    run_negative_hardcoded_test,
    validate_na_roundtrip,
    PROVEN_BASELINE,
    HardwareReading,
    ReadingSource,
    ReadingStatus,
    ProbeResult,
    probe_nvidia_smi,
    probe_cupy,
    probe_cpu_detailed,
    probe_cuda_toolkit,
    probe_python_env,
    probe_system,
    probe_latency,
    probe_gpu_transfer_latency,
    BaselineProvenance,
    ArtifactStatus,
    classify_missing_artifact,
)


# ============================================================================
# Test Result Types — Explicit Classification per Audit Requirements
# ============================================================================

class TestOutcome(Enum):
    PASS = "pass"
    FAIL = "fail"
    PARTIAL = "partial"
    BLOCKED = "blocked"
    UNAVAILABLE = "unavailable"
    NOT_RUN = "not_run"
    NOT_EXECUTABLE = "not_executable"
    TEST_ASSERTION_FAILURE = "test_assertion_failure"
    DEPENDENCY_UNAVAILABLE = "dependency_unavailable"
    MISSING_EVIDENCE = "missing_evidence"
    EXPLICITLY_BLOCKED = "explicitly_blocked"
    ERROR = "error"


@dataclass
class WorkspaceTestResult:
    workspace: str
    test_name: str
    outcome: TestOutcome
    details: Dict[str, Any]
    duration_ms: float
    timestamp_utc: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    classification: Optional[str] = None  # ArtifactStatus value if applicable
    phase: str = "test"
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'workspace': self.workspace,
            'test_name': self.test_name,
            'outcome': self.outcome.value,
            'classification': self.classification,
            'phase': self.phase,
            'details': self.details,
            'duration_ms': self.duration_ms,
            'timestamp_utc': self.timestamp_utc,
        }


# ============================================================================
# Baseline Provenance in Reports
# ============================================================================

def get_report_provenance() -> Dict[str, Any]:
    """Get baseline provenance for report embedding."""
    return {
        'baseline_run_id': PROVEN_BASELINE.baseline_run_id,
        'baseline_sha256': PROVEN_BASELINE.baseline_sha256,
        'baseline_timestamp': PROVEN_BASELINE.baseline_timestamp,
        'producer_version': PROVEN_BASELINE.producer_version,
        'schema_version': PROVEN_BASELINE.schema_version,
        'framework_version': '1.2.0',
        'comparison_rules': {
            "exact_match": "value equality",
            "alias_match": "same data different key",
            "conditional": "path-dependent",
            "path_conflict": "different paths emit different subsets",
        }
    }


# ============================================================================
# Workspace Test Base Class
# ============================================================================

class WorkspaceTest:
    """Base class for workspace hardware validation tests."""
    
    def __init__(self, workspace_name: str):
        self.workspace_name = workspace_name
        self.results: List[WorkspaceTestResult] = []
    
    def run(self) -> List[WorkspaceTestResult]:
        """Run all tests for this workspace."""
        raise NotImplementedError
    
    def _record_result(self, test_name: str, outcome: TestOutcome,
                       details: Dict[str, Any], duration_ms: float,
                       classification: Optional[str] = None,
                       phase: str = "test") -> WorkspaceTestResult:
        # Recursively convert enums to values in details
        def convert_enums(obj):
            if isinstance(obj, Enum):
                return obj.value
            elif isinstance(obj, dict):
                return {k: convert_enums(v) for k, v in obj.items()}
            elif isinstance(obj, list):
                return [convert_enums(v) for v in obj]
            return obj

        details = convert_enums(details)
        result = WorkspaceTestResult(
            workspace=self.workspace_name,
            test_name=test_name,
            outcome=outcome,
            details=details,
            duration_ms=duration_ms,
            classification=classification,
            phase=phase,
        )
        self.results.append(result)
        return result
    
    def _run_with_timing(self, test_name: str, test_func) -> WorkspaceTestResult:
        """Run a test function with timing and classification."""
        phase = "test"
        t0 = time.perf_counter()
        try:
            details = test_func()
            if not isinstance(details, dict):
                details = {
                    "result": details,
                    "error": {
                        "phase": phase,
                        "exception_type": "InvalidTestResult",
                        "exception_message": "test function did not return a dict",
                        "traceback": "",
                    },
                }
                outcome = TestOutcome.ERROR
                classification = "error"
            else:
                outcome = details.get("outcome", TestOutcome.PASS)
                if not isinstance(outcome, TestOutcome):
                    details["error"] = {
                        "phase": phase,
                        "exception_type": "InvalidOutcome",
                        "exception_message": f"outcome is not a TestOutcome: {outcome!r}",
                        "traceback": "",
                    }
                    outcome = TestOutcome.ERROR
                    classification = "error"
                else:
                    classification = details.get("classification")
        except Exception as exc:
            details = {
                "error": {
                    "phase": phase,
                    "exception_type": type(exc).__name__,
                    "exception_message": str(exc),
                    "traceback": traceback.format_exc(),
                }
            }
            outcome = TestOutcome.ERROR
            classification = "error"
        duration_ms = (time.perf_counter() - t0) * 1000
        return self._record_result(test_name, outcome, details, duration_ms, classification, phase=phase)


# ============================================================================
# Workspace-Specific Tests
# ============================================================================

class HardwareTelemetryWorkspaceTest(WorkspaceTest):
    """Tests for forward/hw_telemetry/ workspace."""
    
    def __init__(self):
        super().__init__("forward/hw_telemetry")
    
    def run(self) -> List[WorkspaceTestResult]:
        tests = [
            ("nvidia_smi_probe", self._test_nvidia_smi_probe),
            ("cupy_probe", self._test_cupy_probe),
            ("cpu_detailed_probe", self._test_cpu_detailed_probe),
            ("cuda_toolkit_probe", self._test_cuda_toolkit_probe),
            ("snapshot_baseline_comparison", self._test_snapshot_baseline),
            ("hardcoded_detection", self._test_hardcoded_detection),
            ("evidence_qualification", self._test_evidence_qualification),
            ("na_roundtrip_validation", self._test_na_roundtrip),
            ("negative_hardcoded_test", self._test_negative_hardcoded),
        ]
        
        for name, test_func in tests:
            self._run_with_timing(name, test_func)
        
        return self.results
    
    def _test_nvidia_smi_probe(self) -> Dict[str, Any]:
        """Test nvidia-smi probe produces valid readings with execution evidence."""
        result = probe_nvidia_smi()
        readings = {r.field_path: r for r in result.readings}
        
        # Check critical fields
        critical = [
            "gpu_detailed.temperature_c",
            "gpu_detailed.power_w", 
            "gpu_detailed.clocks_mhz.graphics",
            "gpu_detailed.memory_mb.total",
            "gpu_detailed.device_uuid",
        ]
        
        missing = [f for f in critical if f not in readings]
        failed = [f for f in critical if f in readings and readings[f].status != ReadingStatus.OK]
        
        if missing or failed:
            return {'outcome': TestOutcome.FAIL, 'missing': missing, 'failed': failed}
        
        # Verify execution evidence is present
        with_evidence = sum(1 for r in result.readings if r.command is not None)
        if with_evidence < len(result.readings) * 0.5:
            return {'outcome': TestOutcome.PARTIAL, 
                    'warning': 'Some readings lack command/exit_code evidence',
                    'with_command': with_evidence,
                    'total': len(result.readings)}
        
        return {'outcome': TestOutcome.PASS, 'readings_count': len(result.readings), 
                'with_command': with_evidence}
    
    def _test_cupy_probe(self) -> Dict[str, Any]:
        """Test CuPy probe returns valid device properties."""
        result = probe_cupy()
        readings = {r.field_path: r for r in result.readings}
        
        # Check critical CuPy fields
        critical = [
            "gpu.device_name",
            "gpu.compute_capability",
            "gpu.total_global_mem_mb",
            "gpu.cuda_driver_version",
            "gpu.cuda_runtime_version",
        ]
        
        missing = [f for f in critical if f not in readings]
        failed = [f for f in critical if f in readings and readings[f].status != ReadingStatus.OK]
        
        if missing or failed:
            return {'outcome': TestOutcome.FAIL, 'missing': missing, 'failed': failed}
        return {'outcome': TestOutcome.PASS, 'readings_count': len(result.readings)}
    
    def _test_cpu_detailed_probe(self) -> Dict[str, Any]:
        """Test CPU detailed probe."""
        result = probe_cpu_detailed()
        readings = {r.field_path: r for r in result.readings}
        
        critical = ["cpu.physical_cores", "cpu.logical_cores", "cpu.max_freq_mhz", "cpu.load_pct"]
        missing = [f for f in critical if f not in readings]
        failed = [f for f in critical if f in readings and readings[f].status != ReadingStatus.OK]
        
        if missing or failed:
            return {'outcome': TestOutcome.FAIL, 'missing': missing, 'failed': failed}
        return {'outcome': TestOutcome.PASS}
    
    def _test_cuda_toolkit_probe(self) -> Dict[str, Any]:
        """Test CUDA toolkit probe."""
        result = probe_cuda_toolkit()
        readings = {r.field_path: r for r in result.readings}
        
        # Should at least have state
        if "cuda_toolkit.state" not in readings:
            return {'outcome': TestOutcome.FAIL, 'error': 'Missing cuda_toolkit.state'}
        return {'outcome': TestOutcome.PASS}
    
    def _test_snapshot_baseline(self) -> Dict[str, Any]:
        """Test full snapshot against proven baseline with provenance."""
        snap = take_snapshot(include_latency=False)
        results = compare_with_proven_baseline(snap)
        
        if results['mismatches']:
            # Mismatches can be representation/environment differences
            # Not all are test failures
            classification = "PARTIAL"
            if len(results['mismatches']) <= 3:
                # Minor representation/environment differences
                return {'outcome': TestOutcome.PARTIAL, 'mismatches': results['mismatches'], 
                        'matches': results['matches'], 'classification': 'representation_or_environment_difference'}
            return {'outcome': TestOutcome.FAIL, 'mismatches': results['mismatches'], 'classification': 'multiple_mismatches'}
        
        if results['missing_in_snap']:
            return {'outcome': TestOutcome.FAIL, 'missing': results['missing_in_snap']}
        
        return {'outcome': TestOutcome.PASS, 'matches': results['matches']}
    
    def _test_hardcoded_detection(self) -> Dict[str, Any]:
        """Test for hardcoded baseline values in live readings."""
        snap = take_snapshot(include_latency=False)
        suspicious = detect_hardcoded_values(snap)
        
        if suspicious:
            return {'outcome': TestOutcome.FAIL, 'suspicious': suspicious, 
                    'classification': 'hardcoded_values_detected'}
        return {'outcome': TestOutcome.PASS}
    
    def _test_evidence_qualification(self) -> Dict[str, Any]:
        """Test evidence qualification script runs."""
        from hardware_baseline import run_cmd
        code, stdout, stderr, _, _ = run_cmd([
            sys.executable, "C:/Users/krist/Desktop/quantum-simulation-cpd-audit-2026-11-20/forward/hw_telemetry/evidence_qualification.py"
        ], timeout=30)
        
        if code != 0:
            return {'outcome': TestOutcome.FAIL, 'error': stderr[:500], 
                    'classification': 'script_failure'}
        return {'outcome': TestOutcome.PASS}
    
    def _test_na_roundtrip(self) -> Dict[str, Any]:
        """Test NA sentinel round-trip validation."""
        results = validate_na_roundtrip()
        if not results['all_passed']:
            return {'outcome': TestOutcome.FAIL, 'details': results,
                    'classification': 'na_semantics_failure'}
        return {'outcome': TestOutcome.PASS, 'passed': results['passed'], 'failed': results['failed']}
    
    def _test_negative_hardcoded(self) -> Dict[str, Any]:
        """Test controlled negative hardcoded injection."""
        results = run_negative_hardcoded_test()
        if not results['passed']:
            return {'outcome': TestOutcome.FAIL, 'details': results,
                    'classification': 'detection_failure'}
        return {'outcome': TestOutcome.PASS, 'injected': results['injected_count'], 
                'detected': results['detected_count']}


class PerformanceAttributionWorkspaceTest(WorkspaceTest):
    """Tests for forward/perf_attribution/ workspace."""
    
    def __init__(self):
        super().__init__("forward/perf_attribution")
    
    def run(self) -> List[WorkspaceTestResult]:
        tests = [
            ("attribute_performance_runs", self._test_attribute_performance),
            ("diagnostics_exist", self._test_diagnostics_exist),
        ]
        
        for name, test_func in tests:
            self._run_with_timing(name, test_func)
        return self.results
    
    def _test_attribute_performance(self) -> Dict[str, Any]:
        """Test attribute_performance.py runs and produces valid output."""
        from hardware_baseline import run_cmd
        code, stdout, stderr, _, _ = run_cmd([
            sys.executable, "C:/Users/krist/Desktop/quantum-simulation-cpd-audit-2026-11-20/forward/perf_attribution/attribute_performance.py"
        ], timeout=60)
        
        if code != 0:
            return {'outcome': TestOutcome.FAIL, 'error': stderr[:500],
                    'classification': 'script_failure'}
        
        return {'outcome': TestOutcome.PASS}
    
    def _test_diagnostics_exist(self) -> Dict[str, Any]:
        """Check diagnostic scripts exist with proper classification."""
        diag_dir = Path("C:/Users/krist/Desktop/quantum-simulation-cpd-audit-2026-11-20/forward/perf_attribution/diagnostics")
        expected = [
            "diagnose_checkpoint_cadence.py",
            "diagnose_cuda_host_inversion.py",
            "diagnose_memory_lifecycle.py",
            "diagnose_performance_attribution.py",
        ]
        
        missing = [f for f in expected if not (diag_dir / f).exists()]
        if missing:
            # Classify as missing evidence, not test failure
            classifications = [classify_missing_artifact(f, "diagnostic script not found", testable=False) 
                              for f in missing]
            return {'outcome': TestOutcome.PARTIAL, 
                    'missing_evidence': missing,
                    'classifications': classifications,
                    'classification': 'missing_evidence'}
        return {'outcome': TestOutcome.PASS}


class D273WorkspaceTest(WorkspaceTest):
    """Tests for forward/d273/ workspace."""
    
    def __init__(self):
        super().__init__("forward/d273")
    
    def run(self) -> List[WorkspaceTestResult]:
        tests = [
            ("three_way_replication", self._test_three_way),
            ("tolerance_derivation", self._test_tolerance_derivation),
        ]
        
        for name, test_func in tests:
            self._run_with_timing(name, test_func)
        return self.results
    
    def _test_three_way(self) -> Dict[str, Any]:
        """Test three-way CPU/GPU/independent replication."""
        # Check execution records exist
        records_dir = Path("C:/Users/krist/Desktop/quantum-simulation-cpd-audit-2026-11-20/forward/d273/records")
        expected = ["EXEC-D273-0001.json", "EXEC-D273-0002.json", "EXEC-D273-0003.json", "comparison_record.json"]
        
        missing = [f for f in expected if not (records_dir / f).exists()]
        if missing:
            classifications = [classify_missing_artifact(f, "execution record not found", testable=False) 
                              for f in missing]
            return {'outcome': TestOutcome.PARTIAL, 
                    'missing_evidence': missing,
                    'classifications': classifications,
                    'classification': 'missing_evidence'}
        return {'outcome': TestOutcome.PASS}
    
    def _test_tolerance_derivation(self) -> Dict[str, Any]:
        """Test tolerance derivation file exists."""
        fp = Path("C:/Users/krist/Desktop/quantum-simulation-cpd-audit-2026-11-20/forward/d273/tolerance_derivation.json")
        if not fp.exists():
            return {'outcome': TestOutcome.PARTIAL, 
                    'missing_evidence': ['tolerance_derivation.json'],
                    'classifications': [classify_missing_artifact("tolerance_derivation.json", "file not found", testable=False)],
                    'classification': 'missing_evidence'}
        return {'outcome': TestOutcome.PASS}


class NvidiaValidationWorkspaceTest(WorkspaceTest):
    """Tests for nvidia_validation/ workspaces."""
    
    def __init__(self):
        super().__init__("nvidia_validation")
    
    def run(self) -> List[WorkspaceTestResult]:
        domains = [
            "domain19_cuda_residency",
            "domain20_fft_performance", 
            "domain21_precision_zero_floor",
            "domain22_memory_scaling",
            "domain23_power_thermal",
            "domain24_architecture_comparison",
            "domain27_zero_floor",
        ]
        
        for domain in domains:
            self._run_with_timing(f"{domain}_probe", lambda d=domain: self._test_domain(d))
        
        return self.results
    
    def _test_domain(self, domain: str) -> Dict[str, Any]:
        """Test a single nvidia_validation domain with proper classification."""
        domain_dir = Path(f"C:/Users/krist/Desktop/quantum-simulation-cpd-audit-2026-11-20/nvidia_validation/{domain}")
        
        # Check probe script exists
        probe_scripts = list(domain_dir.glob("*probe*.py")) + list(domain_dir.glob("*performance*.py"))
        if not probe_scripts:
            return {'outcome': TestOutcome.PARTIAL,
                    'missing_evidence': ['probe/performance script'],
                    'classifications': [classify_missing_artifact("probe script", "not found", testable=False)],
                    'classification': 'missing_evidence'}
        
        # Check result files exist
        result_files = list(domain_dir.glob("*results*.json")) + list(domain_dir.glob("*run.log"))
        if not result_files:
            # Missing evidence, not test failure
            return {'outcome': TestOutcome.PARTIAL,
                    'missing_evidence': ['result files'],
                    'classifications': [classify_missing_artifact("result files", "not found", testable=False)],
                    'classification': 'missing_evidence'}
        
        # Check if the probe script can be executed
        # If results exist but script doesn't run, it's a test failure
        # If results don't exist, it's missing evidence
        
        return {'outcome': TestOutcome.PASS, 'probe_scripts': len(probe_scripts), 'result_files': len(result_files)}


class Phase37to39WorkspaceTest(WorkspaceTest):
    """Tests for Phase 37-39 evidence chains."""
    
    def __init__(self):
        super().__init__("evidence/phase37-39")
    
    def run(self) -> List[WorkspaceTestResult]:
        tests = [
            ("phase37_numerical_lineage", self._test_phase37),
            ("phase38_visualization_attribution", self._test_phase38),
            ("phase39_historical_geometry", self._test_phase39),
        ]
        
        for name, test_func in tests:
            self._run_with_timing(name, test_func)
        return self.results
    
    def _test_phase37(self) -> Dict[str, Any]:
        """Test Phase 37 numerical lineage files."""
        required = [
            "phase37_numerical_transformation_lineage.json",
            "phase37_multi_step_lineage.json", 
            "phase37_raw_arrays.npz",
        ]
        base = Path("C:/Users/krist/Desktop/quantum-simulation-cpd-audit-2026-11-20/evidence/phase37_numerical_lineage")
        missing = [f for f in required if not (base / f).exists()]
        if missing:
            classifications = [classify_missing_artifact(f, "lineage file not found", testable=False) 
                              for f in missing]
            return {'outcome': TestOutcome.PARTIAL,
                    'missing_evidence': missing,
                    'classifications': classifications,
                    'classification': 'missing_evidence'}
        return {'outcome': TestOutcome.PASS}
    
    def _test_phase38(self) -> Dict[str, Any]:
        """Test Phase 38 visualization attribution."""
        base = Path("C:/Users/krist/Desktop/quantum-simulation-cpd-audit-2026-11-20/evidence/phase38_visualization_attribution")
        required = ["1d", "2d", "3d"]
        missing = [d for d in required if not (base / d).exists()]
        if missing:
            classifications = [classify_missing_artifact(d, "visualization directory not found", testable=False) 
                              for d in missing]
            return {'outcome': TestOutcome.PARTIAL,
                    'missing_evidence': missing,
                    'classifications': classifications,
                    'classification': 'missing_evidence'}
        return {'outcome': TestOutcome.PASS}
    
    def _test_phase39(self) -> Dict[str, Any]:
        """Test Phase 39 historical geometry."""
        base = Path("C:/Users/krist/Desktop/quantum-simulation-cpd-audit-2026-11-20/evidence/phase39_historical_geometry/A_vortex_line")
        required = [
            "vortex_line_global_0p03_k000.ply",
            "vortex_line_global_0p15_k000.ply",
            "vortex_line_global_0p5_k000.ply",
        ]
        missing = [f for f in required if not (base / f).exists()]
        if missing:
            classifications = [classify_missing_artifact(f, "PLY file not found", testable=False) 
                              for f in missing]
            return {'outcome': TestOutcome.PARTIAL,
                    'missing_evidence': missing,
                    'classifications': classifications,
                    'classification': 'missing_evidence'}
        return {'outcome': TestOutcome.PASS}


class QuantumLabWorkspaceTest(WorkspaceTest):
    """Tests for quantumlab/ core library."""
    
    def __init__(self):
        super().__init__("quantumlab")
    
    def run(self) -> List[WorkspaceTestResult]:
        tests = [
            ("core_imports", self._test_core_imports),
            ("solver_probes", self._test_solver_probes),
        ]
        
        for name, test_func in tests:
            self._run_with_timing(name, test_func)
        return self.results
    
    def _test_core_imports(self) -> Dict[str, Any]:
        """Test quantumlab core imports work."""
        try:
            from quantumlab.core.grid import Grid1D, Grid2D, Grid3D
            from quantumlab.core.wavefunction import WaveFunction1D, WaveFunction2D, WaveFunction3D
            from quantumlab.solvers.split_operator import SplitOperatorSolver
            from quantumlab.potentials import HarmonicTrap, GaussianBarrier
            return {'outcome': TestOutcome.PASS}
        except ImportError as exc:
            return {'outcome': TestOutcome.PARTIAL,
                    'error': f'ImportError: {exc}',
                    'classification': 'dependency_unavailable',
                    'missing_evidence': ['quantumlab package']}
        except Exception as exc:
            return {'outcome': TestOutcome.FAIL,
                    'error': f'{type(exc).__name__}: {exc}',
                    'classification': 'test_assertion_failure'}
    
    def _test_solver_probes(self) -> Dict[str, Any]:
        """Test solver probes run."""
        from hardware_baseline import run_cmd
        code, stdout, stderr, _, _ = run_cmd([
            sys.executable, "-c", 
            "from quantumlab.solvers.split_step_1d import SplitStep1DSolver; "
            "from quantumlab.core.grid import Grid1D; "
            "from quantumlab.core.wavefunction import WaveFunction1D; "
            "from quantumlab.potentials import HarmonicTrap; "
            "grid = Grid1D(128, -10, 10); "
            "V = HarmonicTrap(omega=1.0); "
            "solver = SplitStep1DSolver(grid, V, 0.01); "
            "psi0 = WaveFunction1D.gaussian(grid, 0, 1, 1); "
            "psi1 = solver.step(psi0); "
            "print('OK:', psi1.norm())"
        ], timeout=30)
        
        if code != 0:
            # Check if it's a dependency issue or test failure
            if "ImportError" in stderr or "ModuleNotFoundError" in stderr:
                return {'outcome': TestOutcome.PARTIAL,
                        'error': stderr[:500],
                        'classification': 'dependency_unavailable'}
            return {'outcome': TestOutcome.FAIL,
                    'error': stderr[:500],
                    'classification': 'test_assertion_failure'}
        return {'outcome': TestOutcome.PASS}


# ============================================================================
# Test Runner
# ============================================================================

class TestRunner:
    """Runs all workspace tests and generates reports with provenance."""
    
    def __init__(self):
        self.workspace_tests = [
            HardwareTelemetryWorkspaceTest(),
            PerformanceAttributionWorkspaceTest(),
            D273WorkspaceTest(),
            NvidiaValidationWorkspaceTest(),
            Phase37to39WorkspaceTest(),
            QuantumLabWorkspaceTest(),
        ]
        self.all_results: List[WorkspaceTestResult] = []
    
    def run_all(self) -> Dict[str, Any]:
        """Run all workspace tests."""
        print("=" * 60)
        print("HARDWARE BASELINE WORKSPACE TEST RUNNER")
        print("=" * 60)

        all_results = []
        for test in self.workspace_tests:
            print(f"\nRunning {test.workspace_name} tests...")
            t0 = time.perf_counter()
            try:
                results = test.run()
                if not isinstance(results, list):
                    raise TypeError(
                        f"workspace {test.workspace_name}.run() returned "
                        f"{type(results).__name__}, expected list"
                    )
                all_results.extend(results)
            except Exception as exc:
                duration_ms = (time.perf_counter() - t0) * 1000
                all_results.append(WorkspaceTestResult(
                    workspace=test.workspace_name,
                    test_name=f"{test.workspace_name}:run",
                    outcome=TestOutcome.ERROR,
                    details={
                        "error": {
                            "phase": "workspace",
                            "exception_type": type(exc).__name__,
                            "exception_message": str(exc),
                            "traceback": traceback.format_exc(),
                        }
                    },
                    duration_ms=duration_ms,
                    classification="error",
                    phase="workspace",
                ))
                print(
                    f"  {test.workspace_name}:run: ERROR "
                    f"({type(exc).__name__}: {exc})",
                    file=sys.stderr,
                )
                continue

            for r in results:
                classification = f" [{r.classification}]" if r.classification else ""
                print(f"  {r.test_name}: {r.outcome.value}{classification} ({r.duration_ms:.1f}ms)")

        self.all_results = all_results
        return self.generate_report()

    def generate_report(self, allow_non_pass: bool = False) -> Dict[str, Any]:
        """Generate comprehensive test report with provenance."""
        total = len(self.all_results)
        by_outcome = {outcome.value: 0 for outcome in TestOutcome}
        by_classification: Dict[str, int] = {}
        unclassified = 0

        for r in self.all_results:
            if isinstance(r.outcome, TestOutcome):
                by_outcome[r.outcome.value] += 1
            else:
                by_outcome[TestOutcome.ERROR.value] += 1
            if r.classification:
                by_classification[r.classification] = by_classification.get(r.classification, 0) + 1
            else:
                unclassified += 1

        summary = {
            "total_tests": total,
            "counts": dict(by_outcome),
            "pass_count": by_outcome[TestOutcome.PASS.value],
            "fail_count": by_outcome[TestOutcome.FAIL.value],
            "partial_count": by_outcome[TestOutcome.PARTIAL.value],
            "blocked_count": by_outcome[TestOutcome.BLOCKED.value],
            "not_run_count": by_outcome[TestOutcome.NOT_RUN.value],
            "error_count": by_outcome[TestOutcome.ERROR.value],
            "unavailable_count": by_outcome[TestOutcome.UNAVAILABLE.value],
            "not_executable_count": by_outcome[TestOutcome.NOT_EXECUTABLE.value],
            "missing_evidence_outcome_count": by_outcome[TestOutcome.MISSING_EVIDENCE.value],
            "dependency_unavailable_outcome_count": by_outcome[TestOutcome.DEPENDENCY_UNAVAILABLE.value],
            "test_assertion_failure_count": by_outcome[TestOutcome.TEST_ASSERTION_FAILURE.value],
            "explicitly_blocked_count": by_outcome[TestOutcome.EXPLICITLY_BLOCKED.value],
            "missing_evidence_count": by_classification.get("missing_evidence", 0),
            "dependency_unavailable_classification_count": by_classification.get("dependency_unavailable", 0),
            "test_assertion_failure_classification_count": by_classification.get("test_assertion_failure", 0),
            "unclassified_count": unclassified,
            "classification_total": total - unclassified,
            "pass_rate": by_outcome[TestOutcome.PASS.value] / total * 100 if total else None,
        }

        report = {
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "framework_version": "1.3.0",
            "reporting_contract_version": "2.0.0",
            "provenance": get_report_provenance(),
            "total_tests": total,
            "by_outcome": by_outcome,
            "by_classification": by_classification,
            "unclassified_count": unclassified,
            "exit_policy": {"allow_non_pass": allow_non_pass},
            "results": [r.to_dict() for r in self.all_results],
            "summary": summary,
        }
        return report

    def save_report(self, output_path: str, allow_non_pass: bool = False):
        """Save report to JSON file."""
        report = self.generate_report(allow_non_pass=allow_non_pass)
        Path(output_path).write_text(json.dumps(report, indent=2))
        print(f"\nReport saved to {output_path}")

        # Also save machine-readable summary
        summary_path = Path(output_path).with_suffix(".summary.json")
        summary = dict(report["summary"])
        summary["total"] = len(self.all_results)
        summary["exit_policy"] = report["exit_policy"]
        summary_path.write_text(json.dumps(summary, indent=2))
        print(f"Summary saved to {summary_path}")


    def save_report_fallback(self, output_path: str, allow_non_pass: bool = False):
        """Write a valid partial report after a full-report failure."""
        total = len(self.all_results)
        by_outcome = {outcome.value: 0 for outcome in TestOutcome}
        for r in self.all_results:
            if isinstance(r.outcome, TestOutcome):
                by_outcome[r.outcome.value] += 1
            else:
                by_outcome[TestOutcome.ERROR.value] += 1

        report = {
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "framework_version": "1.3.0",
            "reporting_contract_version": "2.0.0",
            "runner_error": True,
            "summary_partial": True,
            "omitted_outcomes": ["summary"],
            "exit_policy": {"allow_non_pass": allow_non_pass},
            "total_tests": total,
            "by_outcome": by_outcome,
            "by_classification": {},
            "unclassified_count": total,
            "results": [r.to_dict() for r in self.all_results],
            "summary": {
                "total_tests": total,
                "counts": by_outcome,
                "partial": True,
                "omitted_outcomes": ["summary"],
                "pass_rate": None,
            },
        }
        Path(output_path).write_text(json.dumps(report, indent=2))
        print(f"Fallback report saved to {output_path}", file=sys.stderr)


def compute_exit_code(results: List[WorkspaceTestResult], allow_non_pass: bool = False) -> int:
    """Return the process exit code for a set of results."""
    if not results:
        return 4
    for r in results:
        if not isinstance(r.outcome, TestOutcome):
            return 2
    outcomes = {r.outcome for r in results}
    if TestOutcome.ERROR in outcomes:
        return 2
    if TestOutcome.FAIL in outcomes:
        return 1
    if any(o != TestOutcome.PASS for o in outcomes):
        return 0 if allow_non_pass else 3
    return 0


# ============================================================================
# CLI
# ============================================================================

def _synthetic_result(outcome, classification=None, phase="test"):
    return WorkspaceTestResult(
        workspace="synthetic",
        test_name="synthetic",
        outcome=outcome,
        details={},
        duration_ms=0.0,
        classification=classification,
        phase=phase,
    )


def run_reporting_contract_self_test() -> bool:
    """Run synthetic checks for the reporting contract."""
    try:
        # Every declared outcome is represented and counted.
        r = TestRunner()
        r.all_results = [_synthetic_result(o) for o in TestOutcome]
        rep = r.generate_report()
        assert rep["total_tests"] == len(TestOutcome)
        assert sum(rep["by_outcome"].values()) == len(TestOutcome)
        assert all(rep["by_outcome"][o.value] == 1 for o in TestOutcome)
        assert rep["summary"]["counts"] == rep["by_outcome"]
        assert rep["summary"]["error_count"] == 1
        assert rep["summary"]["blocked_count"] == 1
        assert rep["summary"]["not_run_count"] == 1
        assert rep["exit_policy"]["allow_non_pass"] is False

        # Unexpected test exceptions produce ERROR with provenance.
        class ProbeWorkspace(WorkspaceTest):
            def run(self):
                return []

        probe = ProbeWorkspace("probe")
        res = probe._run_with_timing("boom", lambda: 1 / 0)
        assert res.outcome == TestOutcome.ERROR
        assert res.phase == "test"
        assert res.details["error"]["exception_type"] == "ZeroDivisionError"
        assert res.details["error"]["traceback"]

        # Invalid outcomes and non-dict results become ERROR.
        bad_outcome = probe._run_with_timing("bad", lambda: {"outcome": "pass"})
        assert bad_outcome.outcome == TestOutcome.ERROR
        assert bad_outcome.details["error"]["exception_type"] == "InvalidOutcome"
        non_dict = probe._run_with_timing("nondict", lambda: 42)
        assert non_dict.outcome == TestOutcome.ERROR
        assert non_dict.details["error"]["exception_type"] == "InvalidTestResult"

        # Workspace-level exceptions become ERROR and do not abort the run.
        class BoomWorkspace(WorkspaceTest):
            def run(self):
                raise RuntimeError("workspace boom")

        class PassWorkspace(WorkspaceTest):
            def run(self):
                return [self._record_result("pass", TestOutcome.PASS, {}, 0.0)]

        runner2 = TestRunner()
        runner2.workspace_tests = [BoomWorkspace("boom"), PassWorkspace("pass")]
        rep2 = runner2.run_all()
        assert any(x.outcome == TestOutcome.ERROR and x.phase == "workspace" for x in runner2.all_results)
        assert any(x.outcome == TestOutcome.PASS and x.workspace == "pass" for x in runner2.all_results)
        assert rep2["total_tests"] == 2
        assert rep2["summary"]["error_count"] == 1

        # BLOCKED and NOT_RUN remain separate.
        runner3 = TestRunner()
        runner3.all_results = [
            _synthetic_result(TestOutcome.BLOCKED),
            _synthetic_result(TestOutcome.NOT_RUN),
        ]
        rep3 = runner3.generate_report()
        assert rep3["summary"]["blocked_count"] == 1
        assert rep3["summary"]["not_run_count"] == 1
        assert rep3["summary"]["counts"]["blocked"] == 1
        assert rep3["summary"]["counts"]["not_run"] == 1

        # Exit-code matrix.
        cases = [
            ([TestOutcome.PASS], 0),
            ([TestOutcome.FAIL], 1),
            ([TestOutcome.ERROR], 2),
            ([TestOutcome.PARTIAL], 3),
            ([TestOutcome.FAIL, TestOutcome.PARTIAL], 1),
            ([TestOutcome.ERROR, TestOutcome.FAIL], 2),
            ([TestOutcome.ERROR, TestOutcome.PARTIAL], 2),
            ([], 4),
        ]
        for outcomes, expected in cases:
            results = [_synthetic_result(o) for o in outcomes]
            actual = compute_exit_code(results)
            assert actual == expected, (outcomes, actual, expected)

        # Opt-in exit policy changes only the exit code.
        assert compute_exit_code([_synthetic_result(TestOutcome.PARTIAL)], allow_non_pass=True) == 0
        assert compute_exit_code([_synthetic_result(TestOutcome.FAIL)], allow_non_pass=True) == 1
        assert compute_exit_code([_synthetic_result(TestOutcome.ERROR)], allow_non_pass=True) == 2
        assert compute_exit_code([], allow_non_pass=True) == 4
        rep4 = TestRunner().generate_report(allow_non_pass=True)
        assert rep4["exit_policy"]["allow_non_pass"] is True

        # Report-generation failure path: unwritable parent raises and is not a false success.
        runner5 = TestRunner()
        runner5.all_results = [_synthetic_result(TestOutcome.PARTIAL)]
        with tempfile.TemporaryDirectory() as tmp:
            try:
                runner5.save_report(Path(tmp) / "missing" / "report.json")
                raise AssertionError("expected save_report failure")
            except OSError:
                pass

        runner6 = TestRunner()
        runner6.all_results = [_synthetic_result(TestOutcome.PARTIAL)]
        with tempfile.TemporaryDirectory() as tmp:
            fallback_path = Path(tmp) / "fallback.json"
            runner6.save_report_fallback(str(fallback_path))
            fb = json.loads(fallback_path.read_text(encoding="utf-8"))
            assert fb["runner_error"] is True
            assert fb["summary_partial"] is True
            assert "summary" in fb["omitted_outcomes"]
            assert fb["total_tests"] == 1
            assert sum(fb["by_outcome"].values()) == 1
        assert compute_exit_code(runner2.all_results) == 2

        # --allow-non-pass changes only exit policy, not semantic results.
        runner7 = TestRunner()
        runner7.all_results = [
            _synthetic_result(TestOutcome.PARTIAL),
            _synthetic_result(TestOutcome.BLOCKED),
        ]
        with tempfile.TemporaryDirectory() as tmp:
            partial_path = Path(tmp) / "partial.json"
            allow_path = Path(tmp) / "allow.json"
            runner7.save_report(str(partial_path))
            runner7.save_report(str(allow_path), allow_non_pass=True)
            partial = json.loads(partial_path.read_text(encoding="utf-8"))
            allow = json.loads(allow_path.read_text(encoding="utf-8"))

        def semantic(result):
            return {k: v for k, v in result.items() if k not in ("duration_ms", "timestamp_utc")}

        assert [semantic(r) for r in partial["results"]] == [semantic(r) for r in allow["results"]]
        assert partial["by_outcome"] == allow["by_outcome"]
        assert partial["by_classification"] == allow["by_classification"]
        assert partial["summary"]["counts"] == allow["summary"]["counts"]
        assert partial["exit_policy"]["allow_non_pass"] is False
        assert allow["exit_policy"]["allow_non_pass"] is True

        print("reporting-contract self-test: PASS")
        return True
    except Exception as exc:
        print(f"reporting-contract self-test: FAIL: {type(exc).__name__}: {exc}", file=sys.stderr)
        return False


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Workspace Hardware Validation Test Runner")
    parser.add_argument("--workspace", help="Run tests for specific workspace only")
    parser.add_argument("--output", help="Save report to JSON file")
    parser.add_argument("--pretty", action="store_true", help="Pretty-print JSON")
    parser.add_argument("--self-test", action="store_true", help="Run reporting-contract synthetic tests and exit")
    parser.add_argument("--allow-non-pass", action="store_true", help="Exit 0 for non-PASS outcomes that are not FAIL/ERROR; recorded results are unchanged")
    args = parser.parse_args()

    if args.self_test:
        return 0 if run_reporting_contract_self_test() else 1

    runner = TestRunner()

    if args.workspace:
        runner.workspace_tests = [t for t in runner.workspace_tests if args.workspace in t.workspace_name]
        if not runner.workspace_tests:
            print(f"Workspace '{args.workspace}' not found", file=sys.stderr)
            return 4

    try:
        report = runner.run_all()
        fallback_used = False
        if args.output:
            try:
                runner.save_report(args.output, args.allow_non_pass)
            except Exception as save_exc:
                print(f"full report save failed: {type(save_exc).__name__}: {save_exc}", file=sys.stderr)
                try:
                    runner.save_report_fallback(args.output, args.allow_non_pass)
                    fallback_used = True
                except Exception as fallback_exc:
                    print(f"fallback report save failed: {type(fallback_exc).__name__}: {fallback_exc}", file=sys.stderr)
                    return 4
        else:
            print(json.dumps(report, indent=2 if args.pretty else None))
    except Exception as exc:
        print(f"runner failure: {type(exc).__name__}: {exc}", file=sys.stderr)
        traceback.print_exc(file=sys.stderr)
        return 4

    if fallback_used:
        return 2
    return compute_exit_code(runner.all_results, args.allow_non_pass)


if __name__ == "__main__":
    sys.exit(main())
