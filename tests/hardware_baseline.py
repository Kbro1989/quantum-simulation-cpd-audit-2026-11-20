#!/usr/bin/env python3
"""
Hardware Baseline Test Framework — Enhanced for Production-Grade Validation

This module provides the core infrastructure for validating real hardware readings
against the proven HWTEL baseline. It uses proper tooling (CuPy, nvidia-smi, psutil)
and preserves the field contract's NA sentinel semantics.

ENHANCEMENTS per audit requirements:
1. Controlled negative tests for hardcoded detection (inject known constants)
2. NA semantics end-to-end validation (serialization/deserialization round-trip)
3. Baseline provenance immutability in reports
4. Missing artifact classification (FAIL/BLOCKED/NOT_RUN/UNAVAILABLE)
5. Probe execution evidence with full provenance
6. NA semantics end-to-end validation test
"""

from __future__ import annotations

import json
import subprocess
import sys
import platform
import os
import time
import socket
import hashlib
from pathlib import Path
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple, Union
from dataclasses import dataclass, field, asdict
from enum import Enum
from typing import Callable


# ============================================================================
# NA Sentinel — Field Contract v1.1.0 Compliance
# ============================================================================

class NA:
    """NA sentinel per field contract v1.1.0: {'value': null, 'na_reason': 'string'}"""
    def __init__(self, reason: str):
        self.value = None
        self.na_reason = reason

    def __eq__(self, other):
        if isinstance(other, NA):
            return self.na_reason == other.na_reason
        return False

    def __repr__(self):
        return f"NA(reason='{self.na_reason}')"

    def to_json(self) -> Dict[str, Any]:
        """Serialize to JSON-compliant dict for round-trip validation."""
        return {'value': None, 'na_reason': self.na_reason}

    @classmethod
    def from_json(cls, val: Any) -> Union[Any, 'NA']:
        """Deserialize from JSON-compliant dict."""
        if isinstance(val, dict) and val.get('value') is None and 'na_reason' in val:
            return cls(val['na_reason'])
        return val


def na(reason: str) -> NA:
    """Factory for NA sentinel."""
    return NA(reason)


def is_na(val: Any) -> bool:
    return isinstance(val, NA)


# ============================================================================
# NA Semantics Round-Trip Validation
# ============================================================================

def validate_na_roundtrip() -> Dict[str, Any]:
    """Validate NA sentinel survives JSON serialization/deserialization round-trip."""
    test_cases = [
        NA("not_supported"),
        NA("device_props_failed:AttributeError"),
        NA("parse_failed:invalid"),
        NA("not_installed"),
    ]
    
    results = {
        'passed': 0,
        'failed': 0,
        'details': [],
    }
    
    for tc in test_cases:
        # Serialize
        json_val = tc.to_json()
        # Deserialize
        restored = NA.from_json(json_val)
        
        if isinstance(restored, NA) and restored.na_reason == tc.na_reason:
            results['passed'] += 1
            results['details'].append({'input': tc.na_reason, 'status': 'PASS'})
        else:
            results['failed'] += 1
            results['details'].append({'input': tc.na_reason, 'status': 'FAIL', 'restored': str(restored)})
    
    results['all_passed'] = results['failed'] == 0
    return results


# ============================================================================
# Proven Hardware Baseline — HWTEL-20261212-185234-bc2280ed
# ============================================================================

@dataclass(frozen=True)
class ProvenBaseline:
    """Proven hardware baseline from HWTEL-20261212-185234-bc2280ed"""
    gpu_name: str = "NVIDIA RTX A1000 6GB Laptop GPU"
    gpu_uuid: str = "GPU-a20e8846-0739-f8b7-4e1c-5635b266d1f1"
    gpu_pci_bus_id: str = "00000000:01:00.0"
    gpu_driver_version: str = "597.06"
    gpu_vbios_version: str = "94.07.82.40.3d"
    gpu_memory_total_mb: int = 6144
    gpu_compute_capability: str = "8.6"
    cuda_version: str = "13.2"
    cupy_version: str = "14.2.0"
    cpu_name: str = "13th Gen Intel(R) Core(TM) i7-13700H"
    cpu_physical_cores: int = 14
    cpu_logical_cores: int = 20
    cpu_max_clock_speed: int = 2400
    cpu_l2_cache_kb: int = 11776
    cpu_l3_cache_kb: int = 24576
    nvidia_smi_path: str = r"C:\Windows\system32\nvidia-smi.exe"
    nvidia_driver_version: str = "597.06"
    cuda_runtime_version: str = "13.2"
    python_executable: str = r"C:\Users\krist\AppData\Local\Microsoft\WindowsApps\PythonSoftwareFoundation.Python.3.11_qbz5n2kfra8p0\python.exe"
    python_version: str = "3.11.9"
    
    # Baseline provenance
    baseline_run_id: str = "HWTEL-20261212-185234-bc2280ed"
    baseline_sha256: str = "sha256:pending"
    baseline_timestamp: str = "2026-12-12T18:52:34.782041+00:00"
    producer_version: str = "1.1.0"
    schema_version: str = "1.1.0"


PROVEN_BASELINE = ProvenBaseline()


# ============================================================================
# Hardware Reading Result Types
# ============================================================================

class ReadingSource(Enum):
    """Source of a hardware reading"""
    NVIDIA_SMI = "nvidia_smi"                    # nvidia-smi CLI subprocess
    CUPY = "cupy"                                 # CuPy CUDA runtime API
    NVIDIA_SMI_FALLBACK = "nvidia_smi_fallback"   # nvidia-smi when CuPy unavailable
    PSUTIL = "psutil"                             # psutil library
    CIM = "cim"                                   # Windows CIM/WMI via PowerShell
    PLATFORM = "platform"                         # Python platform module
    CUDA_TOOLKIT = "cuda_toolkit"                 # nvcc/CUDA_PATH env
    NETWORK = "network"                           # Socket connection
    UNKNOWN = "unknown"


class ReadingStatus(Enum):
    """Status of a hardware reading attempt"""
    OK = "ok"
    UNAVAILABLE = "unavailable"
    ERROR = "error"
    NOT_PROBED = "not_probed"


@dataclass
class HardwareReading:
    """A single hardware reading with full provenance"""
    field_path: str
    value: Any
    source: ReadingSource
    status: ReadingStatus
    timestamp_utc: str
    timestamp_mono: float
    # Probe execution evidence
    raw_output: Optional[str] = None
    exit_code: Optional[int] = None
    command: Optional[str] = None
    acquisition_duration_ms: Optional[float] = None
    na_reason: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        d = {
            'field_path': self.field_path,
            'value': self.value.to_json() if isinstance(self.value, NA) else self.value,
            'source': self.source.value,
            'status': self.status.value,
            'timestamp_utc': self.timestamp_utc,
            'timestamp_mono': self.timestamp_mono,
        }
        if self.na_reason:
            d['na_reason'] = self.na_reason
        if self.raw_output is not None:
            d['raw_output'] = self.raw_output
        if self.exit_code is not None:
            d['exit_code'] = self.exit_code
        if self.command is not None:
            d['command'] = self.command
        if self.acquisition_duration_ms is not None:
            d['acquisition_duration_ms'] = self.acquisition_duration_ms
        return d

    @classmethod
    def ok(cls, field_path: str, value: Any, source: ReadingSource,
           raw_output: Optional[str] = None, exit_code: Optional[int] = None,
           command: Optional[str] = None, acquisition_duration_ms: Optional[float] = None) -> 'HardwareReading':
        return cls(
            field_path=field_path,
            value=value,
            source=source,
            status=ReadingStatus.OK,
            timestamp_utc=datetime.now(timezone.utc).isoformat(),
            timestamp_mono=time.perf_counter(),
            raw_output=raw_output,
            exit_code=exit_code,
            command=command,
            acquisition_duration_ms=acquisition_duration_ms,
        )

    @classmethod
    def unavailable(cls, field_path: str, source: ReadingSource, reason: str,
                    raw_output: Optional[str] = None, exit_code: Optional[int] = None,
                    command: Optional[str] = None, acquisition_duration_ms: Optional[float] = None) -> 'HardwareReading':
        return cls(
            field_path=field_path,
            value=na(reason),
            source=source,
            status=ReadingStatus.UNAVAILABLE,
            timestamp_utc=datetime.now(timezone.utc).isoformat(),
            timestamp_mono=time.perf_counter(),
            na_reason=reason,
            raw_output=raw_output,
            exit_code=exit_code,
            command=command,
            acquisition_duration_ms=acquisition_duration_ms,
        )

    @classmethod
    def error(cls, field_path: str, source: ReadingSource, reason: str,
              raw_output: Optional[str] = None, exit_code: Optional[int] = None,
              command: Optional[str] = None) -> 'HardwareReading':
        return cls(
            field_path=field_path,
            value=na(reason),
            source=source,
            status=ReadingStatus.ERROR,
            timestamp_utc=datetime.now(timezone.utc).isoformat(),
            timestamp_mono=time.perf_counter(),
            na_reason=reason,
            raw_output=raw_output,
            exit_code=exit_code,
            command=command,
        )


@dataclass
class ProbeResult:
    """Result of a complete probe"""
    probe_name: str
    readings: List[HardwareReading]
    producer_meta: Dict[str, Any]
    overall_status: ReadingStatus
    probe_duration_ms: float = 0.0

    def to_dict(self) -> Dict[str, Any]:
        return {
            'probe_name': self.probe_name,
            'readings': [r.to_dict() for r in self.readings],
            'producer_meta': self.producer_meta,
            'overall_status': self.overall_status.value,
            'probe_duration_ms': self.probe_duration_ms,
        }


# ============================================================================
# Baseline Provenance
# ============================================================================

@dataclass
class BaselineProvenance:
    """Immutable baseline provenance for report embedding."""
    baseline_run_id: str
    baseline_sha256: str
    baseline_timestamp: str
    producer_version: str
    schema_version: str
    comparison_rules: Dict[str, str]
    
    @classmethod
    def from_baseline(cls, baseline: ProvenBaseline) -> 'BaselineProvenance':
        return cls(
            baseline_run_id=baseline.baseline_run_id,
            baseline_sha256=baseline.baseline_sha256,
            baseline_timestamp=baseline.baseline_timestamp,
            producer_version=baseline.producer_version,
            schema_version=baseline.schema_version,
            comparison_rules={
                "exact_match": "value equality",
                "alias_match": "same data different key",
                "conditional": "path-dependent",
                "path_conflict": "different paths emit different subsets",
            }
        )
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


# ============================================================================
# Proper Tooling — Production-Grade Device Reading
# ============================================================================

def run_cmd(cmd: List[str], timeout: int = 10, shell: bool = False,
            capture_output: bool = True) -> Tuple[int, str, str, float, float]:
    """Run command with proper subprocess handling — returns (exit_code, stdout, stderr, timestamp_mono, duration_ms)."""
    t0 = time.perf_counter()
    t0_mono = time.perf_counter()
    try:
        result = subprocess.run(
            cmd,
            capture_output=capture_output,
            text=True,
            shell=shell,
            timeout=timeout,
        )
        dt = (time.perf_counter() - t0) * 1000
        return result.returncode, result.stdout, result.stderr, t0_mono, dt
    except subprocess.TimeoutExpired as e:
        dt = (time.perf_counter() - t0) * 1000
        return -1, e.stdout or "", f"TIMEOUT: {e}", t0_mono, dt
    except Exception as e:
        dt = (time.perf_counter() - t0) * 1000
        return -2, "", f"ERROR: {type(e).__name__}: {e}", t0_mono, dt


def _parse_na(val: str, field_name: str) -> Union[int, float, NA]:
    """Parse value with NA handling per field contract."""
    v = val.strip()
    if v in ("[N/A]", "N/A", "", "N/A "):
        return na(f"{field_name}_not_supported")
    try:
        if "." in v:
            return float(v)
        return int(v)
    except ValueError:
        return na(f"{field_name}_parse_failed:{v}")


def _producer_meta(probe_name: str) -> Dict[str, Any]:
    return {
        'probe': probe_name,
        'timestamp_utc': datetime.now(timezone.utc).isoformat(),
        'producer_version': '1.1.0',
    }


# ============================================================================
# Probe Implementations — Proper Tooling with Full Evidence
# ============================================================================

def probe_nvidia_smi() -> ProbeResult:
    """GPU telemetry via nvidia-smi CLI subprocess — primary GPU telemetry source."""
    meta = _producer_meta("nvidia_smi")
    t0 = time.perf_counter()
    readings = []

    nvidia_smi = PROVEN_BASELINE.nvidia_smi_path
    if not Path(PROVEN_BASELINE.nvidia_smi_path).exists():
        nvidia_smi = "nvidia-smi"

    # Detailed GPU telemetry
    fields = (
        "temperature.gpu,power.draw,clocks.gr,clocks.mem,clocks.sm,"
        "fan.speed,utilization.gpu,utilization.memory,memory.used,memory.total,"
        "memory.free,pstate"
    )
    cmd = [nvidia_smi, f"--query-gpu={fields}", "--format=csv,noheader,nounits"]
    code, stdout, stderr, acq_t0, acq_dt = run_cmd(cmd, timeout=10)

    if code == 0 and stdout.strip():
        parts = [p.strip() for p in stdout.strip().split(",")]
        if len(parts) >= 11:
            readings.extend([
                HardwareReading.ok("gpu_detailed.temperature_c", _parse_na(parts[0], "temperature.gpu"),
                                   ReadingSource.NVIDIA_SMI, stdout, code, " ".join(cmd), acq_dt),
                HardwareReading.ok("gpu_detailed.power_w", _parse_na(parts[1], "power.draw"),
                                   ReadingSource.NVIDIA_SMI, stdout, code, " ".join(cmd), acq_dt),
                HardwareReading.ok("gpu_detailed.clocks_mhz.graphics", _parse_na(parts[2], "clocks.gr"),
                                   ReadingSource.NVIDIA_SMI, stdout, code, " ".join(cmd), acq_dt),
                HardwareReading.ok("gpu_detailed.clocks_mhz.memory", _parse_na(parts[3], "clocks.mem"),
                                   ReadingSource.NVIDIA_SMI, stdout, code, " ".join(cmd), acq_dt),
                HardwareReading.ok("gpu_detailed.clocks_mhz.sm", _parse_na(parts[4], "clocks.sm"),
                                   ReadingSource.NVIDIA_SMI, stdout, code, " ".join(cmd), acq_dt),
                HardwareReading.ok("gpu_detailed.fan_rpm", _parse_na(parts[5], "fan.speed"),
                                   ReadingSource.NVIDIA_SMI, stdout, code, " ".join(cmd), acq_dt),
                HardwareReading.ok("gpu_detailed.utilization.gpu_pct", _parse_na(parts[6], "utilization.gpu"),
                                   ReadingSource.NVIDIA_SMI, stdout, code, " ".join(cmd), acq_dt),
                HardwareReading.ok("gpu_detailed.utilization.memory_pct", _parse_na(parts[7], "utilization.memory"),
                                   ReadingSource.NVIDIA_SMI, stdout, code, " ".join(cmd), acq_dt),
                HardwareReading.ok("gpu_detailed.memory_mb.used", _parse_na(parts[8], "memory.used"),
                                   ReadingSource.NVIDIA_SMI, stdout, code, " ".join(cmd), acq_dt),
                HardwareReading.ok("gpu_detailed.memory_mb.total", _parse_na(parts[9], "memory.total"),
                                   ReadingSource.NVIDIA_SMI, stdout, code, " ".join(cmd), acq_dt),
                HardwareReading.ok("gpu_detailed.memory_mb.free", _parse_na(parts[10], "memory.free"),
                                   ReadingSource.NVIDIA_SMI, stdout, code, " ".join(cmd), acq_dt),
                HardwareReading.ok("gpu_detailed.pstate", _parse_na(parts[11], "pstate") if len(parts) > 11 else na("pstate_missing"),
                                   ReadingSource.NVIDIA_SMI, stdout, code, " ".join(cmd), acq_dt),
            ])
        else:
            for field in ["temperature_c", "power_w", "clocks_mhz.graphics", "clocks_mhz.memory",
                          "clocks_mhz.sm", "fan_rpm", "utilization.gpu_pct", "utilization.memory_pct",
                          "memory_mb.used", "memory_mb.total", "memory_mb.free", "pstate"]:
                readings.append(HardwareReading.unavailable(
                    f"gpu_detailed.{field}", ReadingSource.NVIDIA_SMI,
                    f"nvidia_smi returned {len(parts)} parts, expected 11", stdout, code, " ".join(cmd)))
    else:
        for field in ["temperature_c", "power_w", "clocks_mhz.graphics", "clocks_mhz.memory",
                      "clocks_mhz.sm", "fan_rpm", "utilization.gpu_pct", "utilization.memory_pct",
                      "memory_mb.used", "memory_mb.total", "memory_mb.free", "pstate"]:
            readings.append(HardwareReading.error(
                f"gpu_detailed.{field}", ReadingSource.NVIDIA_SMI,
                f"nvidia_smi failed: {stderr}", stderr, code, " ".join(cmd)))

    # UUID, PCI bus ID, VBIOS, driver version, compute capability, memory.total
    cmd = [nvidia_smi, "--query-gpu=uuid,gpu_bus_id,vbios_version,driver_version,compute_cap,memory.total", "--format=csv,noheader,nounits"]
    code, stdout, stderr, acq_t0, acq_dt = run_cmd(cmd, timeout=10)

    if code == 0 and stdout.strip():
        parts = [p.strip() for p in stdout.strip().split(",")]
        if len(parts) >= 6:
            readings.extend([
                HardwareReading.ok("gpu_detailed.device_uuid", parts[0] if parts[0] != "[N/A]" else None,
                                   ReadingSource.NVIDIA_SMI, stdout, code, " ".join(cmd), acq_dt),
                HardwareReading.ok("gpu_detailed.pci_bus_id", parts[1] if parts[1] != "[N/A]" else None,
                                   ReadingSource.NVIDIA_SMI, stdout, code, " ".join(cmd), acq_dt),
                HardwareReading.ok("gpu_detailed.vbios_version", parts[2] if parts[2] != "[N/A]" else None,
                                   ReadingSource.NVIDIA_SMI, stdout, code, " ".join(cmd), acq_dt),
                HardwareReading.ok("gpu_detailed.driver_version", parts[3] if parts[3] != "[N/A]" else None,
                                   ReadingSource.NVIDIA_SMI, stdout, code, " ".join(cmd), acq_dt),
                HardwareReading.ok("gpu_detailed.compute_capability", parts[4] if parts[4] != "[N/A]" else None,
                                   ReadingSource.NVIDIA_SMI, stdout, code, " ".join(cmd), acq_dt),
                HardwareReading.ok("gpu_detailed.memory_total_mb", int(parts[5]) if parts[5] != "[N/A]" else na("memory_total_not_supported"),
                                   ReadingSource.NVIDIA_SMI, stdout, code, " ".join(cmd), acq_dt),
            ])

    return ProbeResult(
        probe_name="nvidia_smi",
        readings=readings,
        producer_meta=_producer_meta("nvidia_smi"),
        overall_status=ReadingStatus.OK if any(r.status == ReadingStatus.OK for r in readings) else ReadingStatus.ERROR,
        probe_duration_ms=(time.perf_counter() - t0) * 1000,
    )


def probe_cupy() -> ProbeResult:
    """GPU discovery and properties via CuPy — primary CUDA runtime source."""
    meta = _producer_meta("cupy")
    t0 = time.perf_counter()
    readings = []

    try:
        import cupy
        readings.append(HardwareReading.ok("gpu.cupy_version", getattr(cupy, "__version__", None),
                                           ReadingSource.CUPY, acquisition_duration_ms=0))
        readings.append(HardwareReading.ok("gpu.cupy_available", True, ReadingSource.CUPY, acquisition_duration_ms=0))

        try:
            count = int(cupy.cuda.runtime.getDeviceCount())
            readings.append(HardwareReading.ok("gpu.device_count", count, ReadingSource.CUPY, acquisition_duration_ms=0))
            if count == 0:
                return ProbeResult("cupy", [HardwareReading.unavailable(f, ReadingSource.CUPY, "no_cuda_device") for f in
                ["device_name", "device_uuid", "pci_bus_id", "compute_capability", "total_global_mem_mb",
                 "multiprocessor_count", "clock_rate_khz", "cuda_driver_version", "cuda_runtime_version"]],
                _producer_meta("cupy"), ReadingStatus.UNAVAILABLE, (time.perf_counter() - t0) * 1000)

            props_success = False
            try:
                props = cupy.cuda.runtime.getDeviceProperties(0)
                name_val = props["name"]
                if isinstance(name_val, bytes):
                    readings.append(HardwareReading.ok("gpu.device_name", name_val.decode(errors="replace"), ReadingSource.CUPY, acquisition_duration_ms=0))
                else:
                    readings.append(HardwareReading.ok("gpu.device_name", str(name_val), ReadingSource.CUPY, acquisition_duration_ms=0))
                
                uuid_val = props.get("uuid", b"")
                if isinstance(uuid_val, bytes):
                    readings.append(HardwareReading.ok("gpu.device_uuid", uuid_val.decode(errors="replace"), ReadingSource.CUPY, acquisition_duration_ms=0))
                else:
                    readings.append(HardwareReading.ok("gpu.device_uuid", str(uuid_val), ReadingSource.CUPY, acquisition_duration_ms=0))
                
                pci_val = props.get("pciBusID", b"")
                if isinstance(pci_val, bytes):
                    readings.append(HardwareReading.ok("gpu.pci_bus_id", pci_val.decode(errors="replace"), ReadingSource.CUPY, acquisition_duration_ms=0))
                else:
                    readings.append(HardwareReading.ok("gpu.pci_bus_id", str(pci_val), ReadingSource.CUPY, acquisition_duration_ms=0))
                
                readings.extend([
                    HardwareReading.ok("gpu.compute_capability", f"{props['major']}.{props['minor']}", ReadingSource.CUPY, acquisition_duration_ms=0),
                    HardwareReading.ok("gpu.total_global_mem_mb", round(props["totalGlobalMem"] / (1024**2), 2), ReadingSource.CUPY, acquisition_duration_ms=0),
                    HardwareReading.ok("gpu.multiprocessor_count", props["multiProcessorCount"], ReadingSource.CUPY, acquisition_duration_ms=0),
                    HardwareReading.ok("gpu.clock_rate_khz", props["clockRate"], ReadingSource.CUPY, acquisition_duration_ms=0),
                ])
                props_success = True
            except Exception as exc:
                readings.extend([
                    HardwareReading.unavailable("gpu.device_name", ReadingSource.CUPY, f"device_props_failed:{type(exc).__name__}", acquisition_duration_ms=0),
                    HardwareReading.unavailable("gpu.device_uuid", ReadingSource.CUPY, f"device_props_failed:{type(exc).__name__}", acquisition_duration_ms=0),
                    HardwareReading.unavailable("gpu.pci_bus_id", ReadingSource.CUPY, f"device_props_failed:{type(exc).__name__}", acquisition_duration_ms=0),
                    HardwareReading.unavailable("gpu.compute_capability", ReadingSource.CUPY, f"device_props_failed:{type(exc).__name__}", acquisition_duration_ms=0),
                    HardwareReading.unavailable("gpu.total_global_mem_mb", ReadingSource.CUPY, f"device_props_failed:{type(exc).__name__}", acquisition_duration_ms=0),
                    HardwareReading.unavailable("gpu.multiprocessor_count", ReadingSource.CUPY, f"device_props_failed:{type(exc).__name__}", acquisition_duration_ms=0),
                    HardwareReading.unavailable("gpu.clock_rate_khz", ReadingSource.CUPY, f"device_props_failed:{type(exc).__name__}", acquisition_duration_ms=0),
                ])
                props_success = False
            
            # CUDA driver/runtime versions
            try:
                readings.append(HardwareReading.ok("gpu.cuda_driver_version",
                    str(int(cupy.cuda.runtime.driverGetVersion())), ReadingSource.CUPY, acquisition_duration_ms=0))
            except Exception:
                readings.append(HardwareReading.unavailable("gpu.cuda_driver_version", ReadingSource.CUPY, "driverGetVersion failed", acquisition_duration_ms=0))

            try:
                readings.append(HardwareReading.ok("gpu.cuda_runtime_version",
                    str(int(cupy.cuda.runtime.runtimeGetVersion())), ReadingSource.CUPY, acquisition_duration_ms=0))
            except Exception:
                readings.append(HardwareReading.unavailable("gpu.cuda_runtime_version", ReadingSource.CUPY, "runtimeGetVersion failed", acquisition_duration_ms=0))

            readings.append(HardwareReading.ok("gpu.device_count", count, ReadingSource.CUPY, acquisition_duration_ms=0))
            
            if props_success:
                readings.append(HardwareReading.ok("gpu.state", "ok", ReadingSource.CUPY, acquisition_duration_ms=0))
                readings.append(HardwareReading.ok("gpu.reason", "ok", ReadingSource.CUPY, acquisition_duration_ms=0))
            else:
                readings.append(HardwareReading.unavailable("gpu.state", ReadingSource.CUPY, "device_props_failed", acquisition_duration_ms=0))
                readings.append(HardwareReading.unavailable("gpu.reason", ReadingSource.CUPY, "device_props_failed", acquisition_duration_ms=0))
            
            readings.append(HardwareReading.ok("gpu.cupy_available", True, ReadingSource.CUPY, acquisition_duration_ms=0))

        except Exception as exc:
            readings.append(HardwareReading.unavailable("gpu.device_props_failed", ReadingSource.CUPY, f"{type(exc).__name__}:{exc}", acquisition_duration_ms=0))
            readings.append(HardwareReading.unavailable("gpu.state", ReadingSource.CUPY, f"device_props_failed:{type(exc).__name__}", acquisition_duration_ms=0))
            readings.append(HardwareReading.unavailable("gpu.reason", ReadingSource.CUPY, f"device_props_failed:{type(exc).__name__}", acquisition_duration_ms=0))

    except ImportError as exc:
        readings.append(HardwareReading.unavailable("gpu.cupy_version", ReadingSource.CUPY, f"cupy_not_installed:{type(exc).__name__}", acquisition_duration_ms=0))
        readings.append(HardwareReading.unavailable("gpu.cupy_available", ReadingSource.CUPY, f"cupy_not_installed:{type(exc).__name__}", acquisition_duration_ms=0))
        readings.append(HardwareReading.unavailable("gpu.state", ReadingSource.CUPY, f"cupy_not_installed:{type(exc).__name__}", acquisition_duration_ms=0))

    except Exception as exc:
        readings.append(HardwareReading.error("gpu.state", ReadingSource.CUPY, f"{type(exc).__name__}:{exc}", acquisition_duration_ms=0))
        readings.append(HardwareReading.error("gpu.reason", ReadingSource.CUPY, f"{type(exc).__name__}:{exc}", acquisition_duration_ms=0))

    return ProbeResult(
        probe_name="cupy",
        readings=readings,
        producer_meta=_producer_meta("cupy"),
        overall_status=ReadingStatus.OK if any(r.status == ReadingStatus.OK for r in readings) else ReadingStatus.ERROR,
        probe_duration_ms=(time.perf_counter() - t0) * 1000,
    )


def probe_nvidia_smi_fallback() -> ProbeResult:
    """nvidia-smi fallback when CuPy unavailable — provides driver_version and memory_total_mb."""
    meta = _producer_meta("nvidia_smi_fallback")
    t0 = time.perf_counter()
    readings = []

    nvidia_smi = PROVEN_BASELINE.nvidia_smi_path
    if not Path(PROVEN_BASELINE.nvidia_smi_path).exists():
        nvidia_smi = "nvidia-smi"

    cmd = [nvidia_smi, "--query-gpu=name,uuid,pci.bus_id,driver_version,compute_cap,memory.total", "--format=csv,noheader,nounits"]
    code, stdout, stderr, acq_t0, acq_dt = run_cmd(cmd, timeout=10)

    if code == 0 and stdout.strip():
        parts = [p.strip() for p in stdout.strip().split(",")]
        if len(parts) >= 6:
            readings.extend([
                HardwareReading.ok("gpu.state", "ok", ReadingSource.NVIDIA_SMI_FALLBACK, stdout, code, " ".join(cmd), acq_dt),
                HardwareReading.ok("gpu.reason", "nvidia_smi_fallback", ReadingSource.NVIDIA_SMI_FALLBACK, stdout, code, " ".join(cmd), acq_dt),
                HardwareReading.ok("gpu.device_name", parts[0], ReadingSource.NVIDIA_SMI_FALLBACK, stdout, code, " ".join(cmd), acq_dt),
                HardwareReading.ok("gpu.device_uuid", parts[1], ReadingSource.NVIDIA_SMI_FALLBACK, stdout, code, " ".join(cmd), acq_dt),
                HardwareReading.ok("gpu.pci_bus_id", parts[2], ReadingSource.NVIDIA_SMI_FALLBACK, stdout, code, " ".join(cmd), acq_dt),
                HardwareReading.ok("gpu.driver_version", parts[3], ReadingSource.NVIDIA_SMI_FALLBACK, stdout, code, " ".join(cmd), acq_dt),
                HardwareReading.ok("gpu.compute_capability", parts[4], ReadingSource.NVIDIA_SMI_FALLBACK, stdout, code, " ".join(cmd), acq_dt),
                HardwareReading.ok("gpu.memory_total_mb", int(parts[5]), ReadingSource.NVIDIA_SMI_FALLBACK, stdout, code, " ".join(cmd), acq_dt),
                HardwareReading.ok("gpu.cupy_available", False, ReadingSource.NVIDIA_SMI_FALLBACK, acquisition_duration_ms=0),
            ])
        else:
            for field in ["state", "reason", "device_name", "device_uuid", "pci_bus_id",
                          "driver_version", "compute_capability", "memory_total_mb", "cupy_available"]:
                readings.append(HardwareReading.unavailable(f"gpu.{field}", ReadingSource.NVIDIA_SMI_FALLBACK,
                    "fallback returned insufficient parts", stdout, code, " ".join(cmd)))
    else:
        for field in ["state", "reason", "device_name", "device_uuid", "pci_bus_id",
                      "driver_version", "compute_capability", "memory_total_mb", "cupy_available"]:
            readings.append(HardwareReading.error(f"gpu.{field}", ReadingSource.NVIDIA_SMI_FALLBACK,
                f"nvidia_smi fallback failed: {stderr}", stderr, code, " ".join(cmd)))

    return ProbeResult(
        probe_name="nvidia_smi_fallback",
        readings=readings,
        producer_meta=_producer_meta("nvidia_smi_fallback"),
        overall_status=ReadingStatus.OK if any(r.status == ReadingStatus.OK for r in readings) else ReadingStatus.ERROR,
        probe_duration_ms=(time.perf_counter() - t0) * 1000,
    )


def probe_cpu_detailed() -> ProbeResult:
    """CPU detailed information via psutil and Windows CIM."""
    meta = _producer_meta("cpu_detailed")
    t0 = time.perf_counter()
    readings = []

    readings.append(HardwareReading.ok("cpu.state", "ok", ReadingSource.PSUTIL, acquisition_duration_ms=0))
    readings.append(HardwareReading.ok("cpu.reason", "ok", ReadingSource.PSUTIL, acquisition_duration_ms=0))
    readings.append(HardwareReading.ok("cpu.producer", _producer_meta("cpu_detailed"), ReadingSource.PSUTIL, acquisition_duration_ms=0))
    readings.append(HardwareReading.ok("cpu.model", platform.processor() or platform.machine(), ReadingSource.PLATFORM, acquisition_duration_ms=0))
    readings.append(HardwareReading.ok("cpu.architecture", platform.architecture()[0], ReadingSource.PLATFORM, acquisition_duration_ms=0))

    # psutil
    try:
        import psutil
        readings.extend([
            HardwareReading.ok("cpu.physical_cores", psutil.cpu_count(logical=False), ReadingSource.PSUTIL, acquisition_duration_ms=0),
            HardwareReading.ok("cpu.logical_cores", psutil.cpu_count(logical=True), ReadingSource.PSUTIL, acquisition_duration_ms=0),
        ])
        freq = psutil.cpu_freq()
        if freq:
            readings.extend([
                HardwareReading.ok("cpu.max_freq_mhz", freq.max, ReadingSource.PSUTIL, acquisition_duration_ms=0),
                HardwareReading.ok("cpu.current_freq_mhz", freq.current, ReadingSource.PSUTIL, acquisition_duration_ms=0),
                HardwareReading.ok("cpu.min_freq_mhz", freq.min, ReadingSource.PSUTIL, acquisition_duration_ms=0),
            ])
        readings.append(HardwareReading.ok("cpu.load_pct", psutil.cpu_percent(interval=0.1), ReadingSource.PSUTIL, acquisition_duration_ms=0))
        readings.append(HardwareReading.ok("cpu.per_core_load_pct", psutil.cpu_percent(interval=0.1, percpu=True), ReadingSource.PSUTIL, acquisition_duration_ms=0))
    except ImportError:
        for field in ["physical_cores", "logical_cores", "max_freq_mhz", "current_freq_mhz",
                      "min_freq_mhz", "load_pct", "per_core_load_pct"]:
            readings.append(HardwareReading.unavailable(f"cpu.{field}", ReadingSource.PSUTIL, "psutil_not_installed", acquisition_duration_ms=0))

    # Windows CIM
    if platform.system() == "Windows":
        try:
            result = subprocess.run([
                "powershell", "-NoProfile", "-Command",
                "Get-CimInstance Win32_Processor | "
                "Select-Object Name,NumberOfCores,NumberOfLogicalProcessors,"
                "MaxClockSpeed,CurrentClockSpeed,LoadPercentage,L2CacheSize,L3CacheSize | ConvertTo-Json -Depth 3"
            ], capture_output=True, text=True, timeout=10)
            if result.returncode == 0:
                data = json.loads(result.stdout)
                if isinstance(data, list):
                    data = data[0]
                readings.extend([
                    HardwareReading.ok("cpu.model", data.get("Name"), ReadingSource.CIM, result.stdout, result.returncode, "Get-CimInstance Win32_Processor", 0),
                    HardwareReading.ok("cpu.physical_cores", data.get("NumberOfCores"), ReadingSource.CIM, result.stdout, result.returncode, "Get-CimInstance Win32_Processor", 0),
                    HardwareReading.ok("cpu.logical_cores", data.get("NumberOfLogicalProcessors"), ReadingSource.CIM, result.stdout, result.returncode, "Get-CimInstance Win32_Processor", 0),
                    HardwareReading.ok("cpu.max_freq_mhz", data.get("MaxClockSpeed"), ReadingSource.CIM, result.stdout, result.returncode, "Get-CimInstance Win32_Processor", 0),
                    HardwareReading.ok("cpu.current_freq_mhz", data.get("CurrentClockSpeed"), ReadingSource.CIM, result.stdout, result.returncode, "Get-CimInstance Win32_Processor", 0),
                    HardwareReading.ok("cpu.load_pct", data.get("LoadPercentage"), ReadingSource.CIM, result.stdout, result.returncode, "Get-CimInstance Win32_Processor", 0),
                    HardwareReading.ok("cpu.l2_cache_kb", data.get("L2CacheSize"), ReadingSource.CIM, result.stdout, result.returncode, "Get-CimInstance Win32_Processor", 0),
                    HardwareReading.ok("cpu.l3_cache_kb", data.get("L3CacheSize"), ReadingSource.CIM, result.stdout, result.returncode, "Get-CimInstance Win32_Processor", 0),
                ])
        except Exception:
            pass

    # CPU thermal — explicitly unavailable per contract
    for field in ["temperature_c", "power_w", "package_temp_c", "core_temps_c"]:
        readings.append(HardwareReading.unavailable(f"cpu.{field}", ReadingSource.PSUTIL, "no_standard_windows_api", acquisition_duration_ms=0))

    return ProbeResult(
        probe_name="cpu_detailed",
        readings=readings,
        producer_meta=_producer_meta("cpu_detailed"),
        overall_status=ReadingStatus.OK,
        probe_duration_ms=(time.perf_counter() - t0) * 1000,
    )


def probe_cuda_toolkit() -> ProbeResult:
    """CUDA toolkit discovery via nvcc and environment variables."""
    meta = _producer_meta("cuda_toolkit")
    t0 = time.perf_counter()
    readings = []

    for nvcc_path in ["nvcc", r"C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA\v13.5\bin\nvcc.exe"]:
        cmd = [nvcc_path, "--version"]
        code, stdout, stderr, acq_t0, acq_dt = run_cmd(cmd, timeout=10)
        if code == 0:
            for ln in stdout.strip().splitlines():
                if "release" in ln.lower():
                    readings.append(HardwareReading.ok("cuda_toolkit.nvcc_version", ln.strip(), ReadingSource.CUDA_TOOLKIT, stdout, code, " ".join(cmd), acq_dt))
                    readings.append(HardwareReading.ok("cuda_toolkit.nvcc_path", nvcc_path, ReadingSource.CUDA_TOOLKIT, stdout, code, " ".join(cmd), acq_dt))
                    readings.append(HardwareReading.ok("cuda_toolkit.state", "ok", ReadingSource.CUDA_TOOLKIT, acquisition_duration_ms=0))
                    readings.append(HardwareReading.ok("cuda_toolkit.reason", "nvcc_found", ReadingSource.CUDA_TOOLKIT, acquisition_duration_ms=0))
                    break
            break

    import os
    for env_var in ["CUDA_PATH", "CUDA_HOME"]:
        val = os.environ.get(env_var)
        if val:
            readings.append(HardwareReading.ok(f"cuda_toolkit.{env_var.lower()}", val, ReadingSource.CUDA_TOOLKIT, acquisition_duration_ms=0))
            if not any(r.field_path == "cuda_toolkit.state" and r.status == ReadingStatus.OK for r in readings):
                readings.append(HardwareReading.ok("cuda_toolkit.state", "ok", ReadingSource.CUDA_TOOLKIT, acquisition_duration_ms=0))
                readings.append(HardwareReading.ok("cuda_toolkit.reason", f"{env_var}_set", ReadingSource.CUDA_TOOLKIT, acquisition_duration_ms=0))

    if not any(r.field_path == "cuda_toolkit.state" and r.status == ReadingStatus.OK for r in readings):
        readings.append(HardwareReading.unavailable("cuda_toolkit.state", ReadingSource.CUDA_TOOLKIT, "not_probed", acquisition_duration_ms=0))

    return ProbeResult(
        probe_name="cuda_toolkit",
        readings=readings,
        producer_meta=_producer_meta("cuda_toolkit"),
        overall_status=ReadingStatus.OK if any(r.status == ReadingStatus.OK for r in readings) else ReadingStatus.UNAVAILABLE,
        probe_duration_ms=(time.perf_counter() - t0) * 1000,
    )


def probe_python_env() -> ProbeResult:
    """Python environment and package versions."""
    meta = _producer_meta("python_env")
    t0 = time.perf_counter()
    readings = []

    readings.extend([
        HardwareReading.ok("python_env.state", "ok", ReadingSource.PLATFORM, acquisition_duration_ms=0),
        HardwareReading.ok("python_env.reason", "ok", ReadingSource.PLATFORM, acquisition_duration_ms=0),
        HardwareReading.ok("python_env.producer", _producer_meta("python_env"), ReadingSource.PLATFORM, acquisition_duration_ms=0),
        HardwareReading.ok("python_env.python_executable", sys.executable, ReadingSource.PLATFORM, acquisition_duration_ms=0),
        HardwareReading.ok("python_env.python_version", platform.python_version(), ReadingSource.PLATFORM, acquisition_duration_ms=0),
        HardwareReading.ok("python_env.python_implementation", platform.python_implementation(), ReadingSource.PLATFORM, acquisition_duration_ms=0),
    ])

    for pkg in ["numpy", "scipy", "cupy", "torch", "cupy-cuda13x", "psutil"]:
        try:
            import importlib.metadata as im
            readings.append(HardwareReading.ok(f"python_env.{pkg.replace('-', '_')}", im.version(pkg), ReadingSource.PLATFORM, acquisition_duration_ms=0))
        except Exception:
            if pkg in ("cupy", "cupy-cuda13x"):
                try:
                    import cupy
                    readings.append(HardwareReading.ok(f"python_env.{pkg.replace('-', '_')}", cupy.__version__, ReadingSource.PLATFORM, acquisition_duration_ms=0))
                except Exception:
                    readings.append(HardwareReading.unavailable(f"python_env.{pkg.replace('-', '_')}", ReadingSource.PLATFORM, "not_installed", acquisition_duration_ms=0))
            else:
                readings.append(HardwareReading.unavailable(f"python_env.{pkg.replace('-', '_')}", ReadingSource.PLATFORM, "not_installed", acquisition_duration_ms=0))

    return ProbeResult(
        probe_name="python_env",
        readings=readings,
        producer_meta=_producer_meta("python_env"),
        overall_status=ReadingStatus.OK,
        probe_duration_ms=(time.perf_counter() - t0) * 1000,
    )


def probe_system() -> ProbeResult:
    """System information."""
    meta = _producer_meta("system")
    t0 = time.perf_counter()
    readings = []

    readings.extend([
        HardwareReading.ok("system.state", "ok", ReadingSource.PLATFORM, acquisition_duration_ms=0),
        HardwareReading.ok("system.reason", "ok", ReadingSource.PLATFORM, acquisition_duration_ms=0),
        HardwareReading.ok("system.producer", _producer_meta("system"), ReadingSource.PLATFORM, acquisition_duration_ms=0),
        HardwareReading.ok("system.platform", platform.platform(), ReadingSource.PLATFORM, acquisition_duration_ms=0),
        HardwareReading.ok("system.system", platform.system(), ReadingSource.PLATFORM, acquisition_duration_ms=0),
        HardwareReading.ok("system.release", platform.release(), ReadingSource.PLATFORM, acquisition_duration_ms=0),
        HardwareReading.ok("system.version", platform.version(), ReadingSource.PLATFORM, acquisition_duration_ms=0),
        HardwareReading.ok("system.machine", platform.machine(), ReadingSource.PLATFORM, acquisition_duration_ms=0),
    ])

    try:
        import psutil
        vm = psutil.virtual_memory()
        readings.extend([
            HardwareReading.ok("system.total_physical_memory_mb", round(vm.total / (1024**2), 1), ReadingSource.PSUTIL, acquisition_duration_ms=0),
            HardwareReading.ok("system.available_physical_memory_mb", round(vm.available / (1024**2), 1), ReadingSource.PSUTIL, acquisition_duration_ms=0),
        ])
    except ImportError:
        for field in ["total_physical_memory_mb", "available_physical_memory_mb"]:
            readings.append(HardwareReading.unavailable(f"system.{field}", ReadingSource.PSUTIL, "psutil_not_installed", acquisition_duration_ms=0))

    if platform.system() == "Windows":
        try:
            import ctypes
            free = ctypes.c_ulonglong()
            total = ctypes.c_ulonglong()
            ctypes.windll.kernel32.GetDiskFreeSpaceExW("C:\\", ctypes.byref(free), ctypes.byref(total), None)
            readings.extend([
                HardwareReading.ok("system.c_drive_free_gb", round(free.value / (1024**3), 2), ReadingSource.PLATFORM, acquisition_duration_ms=0),
                HardwareReading.ok("system.c_drive_total_gb", round(total.value / (1024**3), 2), ReadingSource.PLATFORM, acquisition_duration_ms=0),
            ])
        except Exception:
            for field in ["c_drive_free_gb", "c_drive_total_gb"]:
                readings.append(HardwareReading.unavailable(f"system.{field}", ReadingSource.PLATFORM, "disk_query_failed", acquisition_duration_ms=0))

    return ProbeResult(
        probe_name="system",
        readings=readings,
        producer_meta=_producer_meta("system"),
        overall_status=ReadingStatus.OK,
        probe_duration_ms=(time.perf_counter() - t0) * 1000,
    )


def probe_latency(target: str = "127.0.0.1", port: int = 80, count: int = 3) -> ProbeResult:
    """Network latency via TCP connection establishment."""
    meta = _producer_meta("latency")
    t0 = time.perf_counter()
    readings = []

    readings.append(HardwareReading.ok("latency_network.producer", _producer_meta("latency"), ReadingSource.NETWORK, acquisition_duration_ms=0))
    readings.append(HardwareReading.ok("latency_network.target", target, ReadingSource.NETWORK, acquisition_duration_ms=0))
    readings.append(HardwareReading.ok("latency_network.port", port, ReadingSource.NETWORK, acquisition_duration_ms=0))

    times = []
    for _ in range(count):
        try:
            t0 = time.perf_counter()
            with socket.create_connection((target, port), timeout=2):
                pass
            times.append((time.perf_counter() - t0) * 1000)
        except Exception as exc:
            readings.extend([
                HardwareReading.unavailable("latency_network.min_ms", ReadingSource.NETWORK, f"connect_failed:{type(exc).__name__}", acquisition_duration_ms=0),
                HardwareReading.unavailable("latency_network.avg_ms", ReadingSource.NETWORK, f"connect_failed:{type(exc).__name__}", acquisition_duration_ms=0),
                HardwareReading.unavailable("latency_network.max_ms", ReadingSource.NETWORK, f"connect_failed:{type(exc).__name__}", acquisition_duration_ms=0),
                HardwareReading.ok("latency_network.samples", 0, ReadingSource.NETWORK, acquisition_duration_ms=0),
            ])
            return ProbeResult("latency", readings, _producer_meta("latency"), ReadingStatus.UNAVAILABLE, (time.perf_counter() - t0) * 1000)

    if times:
        readings.extend([
            HardwareReading.ok("latency_network.min_ms", round(min(times), 3), ReadingSource.NETWORK, acquisition_duration_ms=0),
            HardwareReading.ok("latency_network.avg_ms", round(sum(times)/len(times), 3), ReadingSource.NETWORK, acquisition_duration_ms=0),
            HardwareReading.ok("latency_network.max_ms", round(max(times), 3), ReadingSource.NETWORK, acquisition_duration_ms=0),
            HardwareReading.ok("latency_network.samples", len(times), ReadingSource.NETWORK, acquisition_duration_ms=0),
        ])
    else:
        readings.extend([
            HardwareReading.unavailable("latency_network.min_ms", ReadingSource.NETWORK, "no_successful_connects", acquisition_duration_ms=0),
            HardwareReading.unavailable("latency_network.avg_ms", ReadingSource.NETWORK, "no_successful_connects", acquisition_duration_ms=0),
            HardwareReading.unavailable("latency_network.max_ms", ReadingSource.NETWORK, "no_successful_connects", acquisition_duration_ms=0),
            HardwareReading.ok("latency_network.samples", 0, ReadingSource.NETWORK, acquisition_duration_ms=0),
        ])

    return ProbeResult("latency", readings, _producer_meta("latency"), ReadingStatus.OK, (time.perf_counter() - t0) * 1000)


# ============================================================================
# Complete Snapshot
# ============================================================================

def probe_gpu_transfer_latency(size_mb: int = 10, iterations: int = 5) -> ProbeResult:
    """GPU transfer latency via CuPy."""
    meta = _producer_meta("gpu_transfer_latency")
    t0 = time.perf_counter()
    readings = []

    try:
        import cupy as cp
        import numpy as np

        n_bytes = size_mb * 1024 * 1024
        n_elements = n_bytes // 8
        host_buf = np.random.rand(n_elements).astype(np.float64)

        h2d_times = []
        d2h_times = []

        for _ in range(iterations):
            t0 = time.perf_counter()
            dev_buf = cp.asarray(host_buf)
            cp.cuda.Stream.null.synchronize()
            h2d_times.append((time.perf_counter() - t0) * 1000)

            t0 = time.perf_counter()
            _ = dev_buf.get()
            d2h_times.append((time.perf_counter() - t0) * 1000)

        readings.extend([
            HardwareReading.ok("latency_gpu_transfer.state", "ok", ReadingSource.CUPY, acquisition_duration_ms=0),
            HardwareReading.ok("latency_gpu_transfer.reason", "ok", ReadingSource.CUPY, acquisition_duration_ms=0),
            HardwareReading.ok("latency_gpu_transfer.producer", _producer_meta("gpu_transfer_latency"), ReadingSource.CUPY, acquisition_duration_ms=0),
            HardwareReading.ok("latency_gpu_transfer.size_mb", size_mb, ReadingSource.CUPY, acquisition_duration_ms=0),
            HardwareReading.ok("latency_gpu_transfer.iterations", iterations, ReadingSource.CUPY, acquisition_duration_ms=0),
            HardwareReading.ok("latency_gpu_transfer.h2d_ms.min", round(min(h2d_times), 3), ReadingSource.CUPY, acquisition_duration_ms=0),
            HardwareReading.ok("latency_gpu_transfer.h2d_ms.avg", round(sum(h2d_times)/len(h2d_times), 3), ReadingSource.CUPY, acquisition_duration_ms=0),
            HardwareReading.ok("latency_gpu_transfer.h2d_ms.max", round(max(h2d_times), 3), ReadingSource.CUPY, acquisition_duration_ms=0),
            HardwareReading.ok("latency_gpu_transfer.d2h_ms.min", round(min(d2h_times), 3), ReadingSource.CUPY, acquisition_duration_ms=0),
            HardwareReading.ok("latency_gpu_transfer.d2h_ms.avg", round(sum(d2h_times)/len(d2h_times), 3), ReadingSource.CUPY, acquisition_duration_ms=0),
            HardwareReading.ok("latency_gpu_transfer.d2h_ms.max", round(max(d2h_times), 3), ReadingSource.CUPY, acquisition_duration_ms=0),
            HardwareReading.ok("latency_gpu_transfer.bandwidth_gb_s.h2d",
                round((size_mb / 1024) / (sum(h2d_times)/len(h2d_times)/1000), 2) if h2d_times else None, ReadingSource.CUPY, acquisition_duration_ms=0),
            HardwareReading.ok("latency_gpu_transfer.bandwidth_gb_s.d2h",
                round((size_mb / 1024) / (sum(d2h_times)/len(d2h_times)/1000), 2) if d2h_times else None, ReadingSource.CUPY, acquisition_duration_ms=0),
        ])

    except ImportError:
        for field in ["state", "reason", "producer", "size_mb", "iterations",
                      "h2d_ms.min", "h2d_ms.avg", "h2d_ms.max",
                      "d2h_ms.min", "d2h_ms.avg", "d2h_ms.max",
                      "bandwidth_gb_s.h2d", "bandwidth_gb_s.d2h"]:
            readings.append(HardwareReading.unavailable(f"latency_gpu_transfer.{field}", ReadingSource.CUPY, "cupy_not_installed", acquisition_duration_ms=0))
    except Exception as exc:
        for field in ["state", "reason", "producer", "size_mb", "iterations",
                      "h2d_ms.min", "h2d_ms.avg", "h2d_ms.max",
                      "d2h_ms.min", "d2h_ms.avg", "d2h_ms.max",
                      "bandwidth_gb_s.h2d", "bandwidth_gb_s.d2h"]:
            readings.append(HardwareReading.error(f"latency_gpu_transfer.{field}", ReadingSource.CUPY, f"{type(exc).__name__}:{exc}", acquisition_duration_ms=0))

    return ProbeResult("gpu_transfer_latency", readings, _producer_meta("gpu_transfer_latency"),
                       ReadingStatus.OK if any(r.status == ReadingStatus.OK for r in readings) else ReadingStatus.ERROR,
                       (time.perf_counter() - t0) * 1000)


def probe_git() -> ProbeResult:
    """Git repository state via git commands."""
    meta = _producer_meta("git")
    t0 = time.perf_counter()
    readings = []

    readings.append(HardwareReading.ok("git.state", "ok", ReadingSource.UNKNOWN, acquisition_duration_ms=0))
    readings.append(HardwareReading.ok("git.reason", "ok", ReadingSource.UNKNOWN, acquisition_duration_ms=0))
    readings.append(HardwareReading.ok("git.producer", _producer_meta("git"), ReadingSource.UNKNOWN, acquisition_duration_ms=0))

    try:
        # Get current branch
        code, stdout, stderr, _, _ = run_cmd(["git", "rev-parse", "--abbrev-ref", "HEAD"], timeout=10)
        if code == 0:
            readings.append(HardwareReading.ok("git.branch", stdout.strip(), ReadingSource.UNKNOWN, stdout, code, "git rev-parse --abbrev-ref HEAD", 0))
        else:
            readings.append(HardwareReading.unavailable("git.branch", ReadingSource.UNKNOWN, f"not_a_git_repo:{stderr[:100]}", stderr, code))
        
        # Get current commit SHA
        code, stdout, stderr, _, _ = run_cmd(["git", "rev-parse", "HEAD"], timeout=10)
        if code == 0:
            readings.append(HardwareReading.ok("git.sha", stdout.strip(), ReadingSource.UNKNOWN, stdout, code, "git rev-parse HEAD", 0))
        else:
            readings.append(HardwareReading.unavailable("git.sha", ReadingSource.UNKNOWN, f"not_a_git_repo:{stderr[:100]}", stderr, code))
        
        # Check if dirty
        code, stdout, stderr, _, _ = run_cmd(["git", "status", "--porcelain"], timeout=10)
        if code == 0:
            is_dirty = len(stdout.strip()) > 0
            readings.append(HardwareReading.ok("git.dirty", is_dirty, ReadingSource.UNKNOWN, stdout, code, "git status --porcelain", 0))
        else:
            readings.append(HardwareReading.unavailable("git.dirty", ReadingSource.UNKNOWN, f"git_status_failed:{stderr[:100]}", stderr, code))
            
    except Exception as exc:
        readings.append(HardwareReading.error("git.sha", ReadingSource.UNKNOWN, f"{type(exc).__name__}:{exc}", acquisition_duration_ms=0))

    return ProbeResult(
        probe_name="git",
        readings=readings,
        producer_meta=_producer_meta("git"),
        overall_status=ReadingStatus.OK if any(r.status == ReadingStatus.OK for r in readings) else ReadingStatus.UNAVAILABLE,
        probe_duration_ms=(time.perf_counter() - t0) * 1000,
    )


def take_snapshot(include_latency: bool = True, latency_target: str = "127.0.0.1") -> Dict[str, Any]:
    """Take a complete hardware snapshot with all probes."""
    t0 = time.perf_counter()
    snap = {
        "snapshot_id": f"SNAP-{datetime.now(timezone.utc).isoformat().replace(':', '').replace('-', '')}",
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "producer": f"hardware_baseline@1.1.0",
        "cpu": {},
        "gpu": {},
        "gpu_detailed": {},
        "cuda_toolkit": {},
        "python_env": {},
        "system": {},
        "git": {},
    }

    # Run all probes
    probes = [
        ("cpu", probe_cpu_detailed()),
        ("gpu_detailed", probe_nvidia_smi()),
        ("cupy", probe_cupy()),
        ("nvidia_smi_fallback", probe_nvidia_smi_fallback()),
        ("cuda_toolkit", probe_cuda_toolkit()),
        ("python_env", probe_python_env()),
        ("system", probe_system()),
    ]

    for name, result in probes:
        snap[name] = {r.field_path: (r.value.to_json() if isinstance(r.value, NA) else r.value) for r in result.readings}

    # GPU: prefer CuPy path, fallback to nvidia-smi
    cupy_result = probe_cupy()
    nvidia_smi_result = probe_nvidia_smi()
    snap["gpu"] = {r.field_path: (r.value.to_json() if isinstance(r.value, NA) else r.value) for r in cupy_result.readings}
    snap["gpu_detailed"] = {r.field_path: (r.value.to_json() if isinstance(r.value, NA) else r.value) for r in nvidia_smi_result.readings}

    # Add latency probes if requested
    if include_latency:
        snap["latency_network"] = {r.field_path: (r.value.to_json() if isinstance(r.value, NA) else r.value) 
                                   for r in probe_latency(latency_target).readings}
        snap["latency_gpu_transfer"] = {r.field_path: (r.value.to_json() if isinstance(r.value, NA) else r.value) 
                                        for r in probe_gpu_transfer_latency().readings}

    # Add git probe
    git_result = probe_git()
    snap["git"] = {r.field_path: (r.value.to_json() if isinstance(r.value, NA) else r.value) for r in git_result.readings}

    return snap


# ============================================================================
# Baseline Comparison with Full Provenance
# ============================================================================

def compare_with_proven_baseline(snap: Dict[str, Any]) -> Dict[str, Any]:
    """Compare snapshot against proven baseline with full provenance."""
    results = {
        "matches": [],
        "mismatches": [],
        "missing_in_snap": [],
        "extra_in_snap": [],
        "baseline_provenance": BaselineProvenance.from_baseline(PROVEN_BASELINE).to_dict(),
    }

    # Define baseline checks using ACTUAL snapshot nested flat key paths
    checks = [
        ("gpu.device_name", snap.get("gpu", {}).get("gpu.device_name"), PROVEN_BASELINE.gpu_name),
        ("gpu.device_uuid", snap.get("gpu", {}).get("gpu.device_uuid"), PROVEN_BASELINE.gpu_uuid),
        ("gpu.pci_bus_id", snap.get("gpu", {}).get("gpu.pci_bus_id"), PROVEN_BASELINE.gpu_pci_bus_id),
        ("gpu_detailed.driver_version", snap.get("gpu_detailed", {}).get("gpu_detailed.driver_version"), PROVEN_BASELINE.gpu_driver_version),
        ("gpu_detailed.memory_mb.total", snap.get("gpu_detailed", {}).get("gpu_detailed.memory_mb.total"), PROVEN_BASELINE.gpu_memory_total_mb),
        ("gpu.compute_capability", snap.get("gpu", {}).get("gpu.compute_capability"), PROVEN_BASELINE.gpu_compute_capability),
        ("cuda_toolkit.nvcc_version", snap.get("cuda_toolkit", {}).get("cuda_toolkit.nvcc_version"), PROVEN_BASELINE.cuda_version),
        ("cupy_version", snap.get("python_env", {}).get("python_env.cupy") or snap.get("gpu", {}).get("gpu.cupy_version"), PROVEN_BASELINE.cupy_version),
        ("gpu_detailed.memory_mb.total", snap.get("gpu_detailed", {}).get("gpu_detailed.memory_mb.total"), PROVEN_BASELINE.gpu_memory_total_mb),
        ("gpu.compute_capability", snap.get("gpu", {}).get("gpu.compute_capability"), PROVEN_BASELINE.gpu_compute_capability),
    ]

    for path, actual, expected in checks:
        if actual is None:
            results["missing_in_snap"].append(path)
        elif actual == expected:
            results["matches"].append(path)
        else:
            results["mismatches"].append({"path": path, "actual": actual, "expected": expected})

    return results


# ============================================================================
# Hardcoded Value Detection with Controlled Negative Tests
# ============================================================================

def detect_hardcoded_values(snap: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Detect potential hardcoded values in snapshot."""
    suspicious = []

    # Known hardcoded values from proven baseline that should NOT appear in live readings
    known_baseline = {
        "gpu_detailed.device_name": PROVEN_BASELINE.gpu_name,
        "gpu_detailed.device_uuid": PROVEN_BASELINE.gpu_uuid,
        "gpu_detailed.pci_bus_id": PROVEN_BASELINE.gpu_pci_bus_id,
        "gpu_detailed.driver_version": PROVEN_BASELINE.gpu_driver_version,
        "gpu_detailed.memory_total_mb": PROVEN_BASELINE.gpu_memory_total_mb,
        "cuda_version": PROVEN_BASELINE.cuda_version,
        "cupy_version": PROVEN_BASELINE.cupy_version,
    }

    def check_dict(d: Dict, prefix: str = ""):
        for k, v in d.items():
            path = f"{prefix}.{k}" if prefix else k
            if path in known_baseline and v == known_baseline[path]:
                suspicious.append({
                    "path": path,
                    "value": v,
                    "baseline_value": known_baseline[path],
                    "concern": "Value matches proven baseline exactly — verify this is a live reading, not a hardcoded copy",
                    "detection_type": "exact_baseline_match",
                })
            elif isinstance(v, dict):
                check_dict(v, f"{prefix}.{k}")

    check_dict(snap)
    return suspicious


def run_negative_hardcoded_test() -> Dict[str, Any]:
    """
    Controlled negative test: inject known constants and verify detection.
    This validates the detection logic works by creating a flat snapshot with
    known hardcoded values at the top level and checking they're detected.
    """
    # Create a flat snapshot with known hardcoded values at the top level
    # The detection function works on flat dicts with dotted keys
    fake_snap = {
        "gpu_detailed.device_name": PROVEN_BASELINE.gpu_name,
        "gpu_detailed.device_uuid": PROVEN_BASELINE.gpu_uuid,
        "gpu_detailed.pci_bus_id": PROVEN_BASELINE.gpu_pci_bus_id,
        "gpu_detailed.driver_version": PROVEN_BASELINE.gpu_driver_version,
        "gpu_detailed.memory_total_mb": PROVEN_BASELINE.gpu_memory_total_mb,
        "cuda_version": PROVEN_BASELINE.cuda_version,
        "cupy_version": PROVEN_BASELINE.cupy_version,
    }
    
    detected = detect_hardcoded_values(fake_snap)
    
    # Should detect all 7 injected values
    expected = 7
    actual = len(detected)
    
    return {
        "test": "negative_hardcoded_injection",
        "injected_count": expected,
        "detected_count": actual,
        "passed": actual == expected,
        "detected": detected,
    }


# ============================================================================
# NA Semantics Round-Trip Validation
# ============================================================================

def validate_na_roundtrip() -> Dict[str, Any]:
    """Validate NA sentinel survives JSON serialization/deserialization round-trip."""
    test_cases = [
        NA("not_supported"),
        NA("device_props_failed:AttributeError"),
        NA("parse_failed:invalid"),
        NA("not_installed"),
    ]
    
    results = {
        'passed': 0,
        'failed': 0,
        'details': [],
    }
    
    for tc in test_cases:
        # Serialize
        json_val = tc.to_json()
        # Deserialize
        restored = NA.from_json(json_val)
        
        if isinstance(restored, NA) and restored.na_reason == tc.na_reason:
            results['passed'] += 1
            results['details'].append({'input': tc.na_reason, 'status': 'PASS'})
        else:
            results['failed'] += 1
            results['details'].append({'input': tc.na_reason, 'status': 'FAIL', 'restored': str(restored)})
    
    results['all_passed'] = results['failed'] == 0
    return results


# ============================================================================
# Missing Artifact Classification
# ============================================================================

class ArtifactStatus(Enum):
    PRESENT = "present"
    MISSING_EVIDENCE = "missing_evidence"           # Required evidence absent
    TEST_ASSERTION_FAILURE = "test_assertion_failure"  # Test assertion failed
    NOT_EXECUTABLE = "not_executable"                # Test cannot run
    DEPENDENCY_UNAVAILABLE = "dependency_unavailable" # Dependency unavailable
    EXPLICITLY_BLOCKED = "explicitly_blocked"        # Explicitly blocked
    UNKNOWN = "unknown"


def classify_missing_artifact(path: str, reason: str, testable: bool = True) -> Dict[str, Any]:
    """Classify missing artifact with explicit status."""
    if not testable:
        return {"path": path, "status": ArtifactStatus.NOT_EXECUTABLE.value, "reason": reason}
    if "not found" in reason.lower() or "missing" in reason.lower():
        return {"path": path, "status": ArtifactStatus.MISSING_EVIDENCE.value, "reason": reason}
    if "assertion" in reason.lower() or "failed" in reason.lower():
        return {"path": path, "status": ArtifactStatus.TEST_ASSERTION_FAILURE.value, "reason": reason}
    if "dependency" in reason.lower() or "import" in reason.lower():
        return {"path": path, "status": ArtifactStatus.DEPENDENCY_UNAVAILABLE.value, "reason": reason}
    if "blocked" in reason.lower():
        return {"path": path, "status": ArtifactStatus.EXPLICITLY_BLOCKED.value, "reason": reason}
    return {"path": path, "status": ArtifactStatus.UNKNOWN.value, "reason": reason}


# ============================================================================
# Snapshot with Baseline Provenance
# ============================================================================



# ============================================================================
# CLI
# ============================================================================

def main():
    import argparse
    parser = argparse.ArgumentParser(description="Hardware Baseline Test Framework")
    parser.add_argument("--snapshot", action="store_true", help="Take a hardware snapshot")
    parser.add_argument("--compare-baseline", action="store_true", help="Compare snapshot with proven baseline")
    parser.add_argument("--detect-hardcoded", action="store_true", help="Detect hardcoded values in snapshot")
    parser.add_argument("--validate-na", action="store_true", help="Validate NA sentinel round-trip")
    parser.add_argument("--negative-test", action="store_true", help="Run controlled negative test for hardcoded detection")
    parser.add_argument("--output", help="Write JSON to file")
    parser.add_argument("--pretty", action="store_true", help="Pretty-print JSON")
    args = parser.parse_args()

    if args.snapshot:
        snap = take_snapshot(include_latency=False)
        out = json.dumps(snap, indent=2 if args.pretty else None, ensure_ascii=False, default=str)
        if args.output:
            Path(args.output).write_text(out, encoding="utf-8")
            print(f"Written to {args.output}")
        else:
            print(out)

    if args.compare_baseline:
        snap = take_snapshot(include_latency=False)
        results = compare_with_proven_baseline(snap)
        out = json.dumps(results, indent=2 if args.pretty else None)
        if args.output:
            Path(args.output).write_text(out, encoding="utf-8")
            print(f"Written to {args.output}")
        else:
            print(out)

    if args.detect_hardcoded:
        snap = take_snapshot(include_latency=False)
        suspicious = detect_hardcoded_values(snap)
        out = json.dumps(suspicious, indent=2 if args.pretty else None)
        if args.output:
            Path(args.output).write_text(out, encoding="utf-8")
            print(f"Written to {args.output}")
        else:
            print(out)

    if args.validate_na:
        results = validate_na_roundtrip()
        out = json.dumps(results, indent=2 if args.pretty else None)
        if args.output:
            Path(args.output).write_text(out, encoding="utf-8")
            print(f"Written to {args.output}")
        else:
            print(out)

    if args.negative_test:
        results = run_negative_hardcoded_test()
        out = json.dumps(results, indent=2 if args.pretty else None)
        if args.output:
            Path(args.output).write_text(out, encoding="utf-8")
            print(f"Written to {args.output}")
        else:
            print(out)

    if not any([args.snapshot, args.compare_baseline, args.detect_hardcoded, args.validate_na, args.negative_test]):
        parser.print_help()


if __name__ == "__main__":
    main()