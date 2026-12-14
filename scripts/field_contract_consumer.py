#!/usr/bin/env python3
"""
Field Contract Validator & Consumer Utility

Reads hw_producer snapshots and validates against the field contract.
Provides helpers for consuming telemetry in creative representations.
"""

from __future__ import annotations
import json
from pathlib import Path
from typing import Any, Optional
from dataclasses import dataclass

# Load field contract
CONTRACT_PATH = Path(__file__).parent.parent / "schemas" / "hw_producer_field_contract_v1.json"
with open(CONTRACT_PATH, encoding="utf-8") as f:
    FIELD_CONTRACT = json.load(f)


def is_na(value: Any) -> bool:
    """Check if value is an NA sentinel."""
    return isinstance(value, dict) and value.get("value") is None and "na_reason" in value


def get_na_reason(value: Any) -> Optional[str]:
    """Extract NA reason if value is NA sentinel."""
    if is_na(value):
        return value.get("na_reason")
    return None


def get_value_or_none(value: Any) -> Any:
    """Return actual value if present, None if NA sentinel."""
    if is_na(value):
        return None
    return value


def extract_field(snapshot: dict, path: str) -> Any:
    """Extract field by dot-notation path (e.g., 'gpu_detailed.temperature_c')."""
    current = snapshot
    for key in path.split("."):
        if isinstance(current, dict):
            current = current.get(key)
        else:
            return None
    return current


def validate_field(snapshot: dict, path: str) -> dict:
    """
    Validate a field against the contract.
    Returns: {"valid": bool, "value": Any, "na_reason": str|None, "contract": dict|None, "errors": list}
    """
    value = extract_field(snapshot, path)
    contract = FIELD_CONTRACT["field_contracts"].get(path)
    
    result = {
        "path": path,
        "valid": True,
        "value": value,
        "na_reason": get_na_reason(value) if is_na(value) else None,
        "contract": contract,
        "errors": []
    }
    
    if contract is None:
        result["errors"].append(f"No contract defined for path: {path}")
        result["valid"] = False
        return result
    
    # Check NA handling
    if is_na(value):
        expected_na = contract.get("na_reason_expected")
        if expected_na and value.get("na_reason") != expected_na:
            result["errors"].append(f"NA reason mismatch: got {value.get('na_reason')}, expected {expected_na}")
            result["valid"] = False
    
    return result


def validate_snapshot(snapshot: dict) -> dict:
    """Validate all contracted fields in a snapshot."""
    results = {}
    for path in FIELD_CONTRACT["field_contracts"]:
        results[path] = validate_field(snapshot, path)
    
    valid_count = sum(1 for r in results.values() if r["valid"])
    total_count = len(results)
    
    return {
        "valid": all(r["valid"] for r in results.values()),
        "valid_count": valid_count,
        "total_count": total_count,
        "fields": results
    }


def get_expected_type(path: str) -> Optional[str]:
    """Get the expected type for a field path."""
    contract = FIELD_CONTRACT["field_contracts"].get(path)
    if contract:
        if "type" in contract:
            if isinstance(contract["type"], list):
                return " | ".join(t.get("type", str(t)) if isinstance(t, dict) else str(t) for t in contract["type"])
            return str(contract["type"])
        elif "allOf" in contract:
            return "object (see allOf)"
    return None


def get_field_unit(path: str) -> Optional[str]:
    """Get the unit for a field path."""
    contract = FIELD_CONTRACT["field_contracts"].get(path)
    if contract:
        return contract.get("unit")
    return None


def get_field_cardinality(path: str) -> Optional[str]:
    """Get cardinality (scalar/array/object) for a field path."""
    contract = FIELD_CONTRACT["field_contracts"].get(path)
    if contract:
        return contract.get("cardinality")
    return None


# Creative representation helpers
def gpu_thermals(snapshot: dict) -> dict:
    """Extract GPU thermal state for fluid/thermal visualization."""
    return {
        "temperature_c": get_value_or_none(extract_field(snapshot, "gpu_detailed.temperature_c")),
        "power_w": get_value_or_none(extract_field(snapshot, "gpu_detailed.power_w")),
        "fan_rpm": get_value_or_none(extract_field(snapshot, "gpu_detailed.fan_rpm")),
        "utilization_pct": get_value_or_none(extract_field(snapshot, "gpu_detailed.utilization.gpu_pct")),
        "memory_util_pct": get_value_or_none(extract_field(snapshot, "gpu_detailed.utilization.memory_pct")),
        "clocks_mhz": extract_field(snapshot, "gpu_detailed.clocks_mhz"),
        "pstate": get_value_or_none(extract_field(snapshot, "gpu_detailed.pstate")),
        "timestamp": extract_field(snapshot, "timestamp_utc")
    }


def cpu_thermals(snapshot: dict) -> dict:
    """Extract CPU thermal state."""
    return {
        "load_pct": get_value_or_none(extract_field(snapshot, "cpu.load_pct")),
        "per_core_load": get_value_or_none(extract_field(snapshot, "cpu.per_core_load_pct")),
        "current_freq_mhz": get_value_or_none(extract_field(snapshot, "cpu.current_freq_mhz")),
        "temperature_c": get_value_or_none(extract_field(snapshot, "cpu.temperature_c")),
        "power_w": get_value_or_none(extract_field(snapshot, "cpu.power_w")),
        "timestamp": extract_field(snapshot, "timestamp_utc")
    }


def memory_state(snapshot: dict) -> dict:
    """Extract memory state for capacity-aware rendering."""
    return {
        "gpu_mb": extract_field(snapshot, "gpu_detailed.memory_mb"),
        "system_total_mb": get_value_or_none(extract_field(snapshot, "system.total_physical_memory_mb")),
        "system_available_mb": get_value_or_none(extract_field(snapshot, "system.available_physical_memory_mb")),
        "timestamp": extract_field(snapshot, "timestamp_utc")
    }


def compute_capability(snapshot: dict) -> dict:
    """Extract compute capability for adaptive quality."""
    return {
        "gpu_compute_capability": get_value_or_none(extract_field(snapshot, "gpu.compute_capability")),
        "gpu_cupy_available": get_value_or_none(extract_field(snapshot, "gpu.cupy_available")),
        "gpu_multiprocessors": None,  # Not in current contract
        "cpu_cores": {
            "physical": get_value_or_none(extract_field(snapshot, "cpu.physical_cores")),
            "logical": get_value_or_none(extract_field(snapshot, "cpu.logical_cores"))
        },
        "cpu_max_freq_mhz": get_value_or_none(extract_field(snapshot, "cpu.max_freq_mhz")),
        "timestamp": extract_field(snapshot, "timestamp_utc")
    }


def adaptive_quality_preset(snapshot: dict) -> dict:
    """
    Generate quality preset based on live hardware.
    Returns: {level: "low|medium|high|ultra", reasons: [], limits: {}}
    """
    gpu = gpu_thermals(snapshot)
    cpu = cpu_thermals(snapshot)
    mem = memory_state(snapshot)
    caps = compute_capability(snapshot)
    
    score = 0
    reasons = []
    
    # GPU memory
    gpu_mem = gpu.get("memory_mb") or {}
    gpu_total = gpu_mem.get("total", 0) or 0
    gpu_used = gpu_mem.get("used", 0) or 0
    gpu_free_pct = (gpu_total - gpu_used) / gpu_total if gpu_total > 0 else 0
    
    if gpu_free_pct > 0.7:
        score += 2
        reasons.append("GPU VRAM headroom >70%")
    elif gpu_free_pct > 0.4:
        score += 1
        reasons.append("GPU VRAM headroom >40%")
    else:
        reasons.append("GPU VRAM constrained")
    
    # GPU compute
    if caps.get("gpu_cupy_available"):
        score += 2
        reasons.append("CuPy GPU path available")
    else:
        reasons.append("CPU-only compute")
    
    # CPU cores
    cpu_phys = caps.get("cpu_cores", {}).get("physical", 0) or 0
    if cpu_phys >= 16:
        score += 1
        reasons.append("High CPU core count")
    elif cpu_phys >= 8:
        score += 0.5
    
    # Thermal headroom
    gpu_temp = gpu.get("temperature_c")
    if gpu_temp is not None and gpu_temp < 70:
        score += 1
        reasons.append("GPU thermal headroom")
    
    # Map score to preset
    if score >= 5:
        level = "ultra"
    elif score >= 3.5:
        level = "high"
    elif score >= 2:
        level = "medium"
    else:
        level = "low"
    
    return {
        "level": level,
        "score": score,
        "reasons": reasons,
        "limits": {
            "max_particles": int(100000 * (1 + score/5)),
            "mesh_resolution": int(256 * (1 + score/5)),
            "fluid_iterations": int(20 * (1 + score/5)),
            "shader_complexity": level
        }
    }


if __name__ == "__main__":
    import sys
    import subprocess
    
    # Test with live snapshot
    PY311 = r"C:\Users\krist\AppData\Local\Microsoft\WindowsApps\PythonSoftwareFoundation.Python.3.11_qbz5n2kfra8p0\python.exe"
    result = subprocess.run([PY311, "C:/Users/krist/Desktop/quantum-simulation-cpd-audit-2026-11-20/scripts/hw_producer.py", "--probe", "all"],
                           capture_output=True, text=True, timeout=30)
    snap = json.loads(result.stdout)
    
    print("=== Validation ===")
    val = validate_snapshot(snap)
    print(f"Valid: {val['valid']} ({val['valid_count']}/{val['total_count']})")
    for path, r in val["fields"].items():
        if not r["valid"]:
            print(f"  INVALID: {path}: {r['errors']}")
    
    print("\n=== Creative Extracts ===")
    print("GPU Thermals:", json.dumps(gpu_thermals(snap), indent=2, default=str))
    print("\nAdaptive Quality:", json.dumps(adaptive_quality_preset(snap), indent=2, default=str))
