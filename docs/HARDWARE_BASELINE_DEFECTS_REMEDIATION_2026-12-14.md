# Hardware Baseline Defects — Remediation Specification

**Baseline Commit:** `bfb08b4` (Hardware → Representation Architecture v1.1.0)
**Date:** 2026-12-14
**Status:** READ-ONLY SPECIFICATION — No execution, no modifications until authorized
**Purpose:** Defect-by-defect remediation with exact file paths, affected functions, expected behavior, acceptance tests

---

## Defect Index

| ID | Priority | Title | File(s) | Function(s) |
|---|---|---|---|---|
| D-01 | Critical | NA sentinel: Python class vs serialized dict mismatch | `scripts/hw_producer.py`, `scripts/field_contract_consumer.py` | `NA`, `na()`, `is_na()`, `get_value_or_none()`, `_json_enc()` |
| D-02 | Critical | Type validation missing — 88/88 only checks contract existence | `scripts/field_contract_consumer.py` | `validate_field()`, `validate_snapshot()` |
| D-03 | High | `gpu_thermals()` omits `memory_mb` — breaks adaptive quality VRAM calc | `scripts/field_contract_consumer.py` | `gpu_thermals()`, `adaptive_quality_preset()` |
| D-04 | High | Fan speed unit labeled RPM but nvidia-smi reports percentage | `scripts/hw_producer.py`, `schemas/hw_producer_field_contract_v1.json` | `probe_gpu_detailed()`, field contract `fan_rpm` |
| D-05 | High | Reader suppresses validation exceptions — invalid snapshots pass silently | `scripts/hw_producer_reader.py` | `LiveReader._run_loop()` validation block |
| D-06 | Medium | Transfer latency includes allocation + sync, not pure transfer | `scripts/hw_producer.py` | `probe_gpu_transfer_latency()` |
| D-07 | Medium | Producer Git identity environment-dependent (wrong repo) | `scripts/hw_producer.py` | `probe_git()`, `_producer_meta()` |
| D-08 | Medium | CPU readings combine different sampling mechanisms without timestamps | `scripts/hw_producer.py` | `probe_cpu_detailed()` |

---

## D-01: NA Sentinel Mismatch (Critical)

### **Files**
- `scripts/hw_producer.py` — lines 74-85 (NA class), 87-93 (`na()`), 95-105 (`_json_enc()`)
- `scripts/field_contract_consumer.py` — lines 18-25 (`is_na()`, `get_na_reason()`, `get_value_or_none()`)

### **Problem**
Producer creates `NA` class instances; `_json_enc()` serializes them to `{"value": null, "na_reason": "..."}`. But consumer's `is_na()` only recognizes **dicts**, not `NA` class instances. Direct Python call to `snapshot()` produces `NA` objects that consumer treats as valid values.

### **Expected Behavior**
1. `is_na()` recognizes **both** `NA` class instances **and** serialized dict form
2. `get_value_or_none()` returns `None` for both forms
3. Serialization round-trip preserves NA semantics: `NA("reason")` → JSON → dict with `na_reason`

### **Remediation**
**Option A (preferred):** Make `NA` a `TypedDict`/dataclass that serializes to the dict form, and update `is_na()` to check for both.

```python
# In hw_producer.py
@dataclass
class NA:
    reason: str
    def __post_init__(self): self.value = None  # for JSON

# In field_contract_consumer.py
def is_na(value) -> bool:
    if isinstance(value, NA): return True
    return isinstance(value, dict) and value.get("value") is None and "na_reason" in value
```

**Option B:** Normalize in `snapshot()` — convert all `NA` to dict before returning.

### **Acceptance Tests**
```python
# Test 1: NA class instance recognized
na_obj = na("test_reason")
assert is_na(na_obj) == True
assert get_value_or_none(na_obj) is None
assert get_na_reason(na_obj) == "test_reason"

# Test 2: Serialized dict recognized
na_dict = {"value": None, "na_reason": "test"}
assert is_na(na_dict) == True
assert get_value_or_none(na_dict) is None
assert get_na_reason(na_dict) == "test"

# Test 3: Round-trip
import json
na_obj = na("round_trip")
json_str = json.dumps({"test": na_obj}, default=_json_enc)
parsed = json.loads(json_str)
assert is_na(parsed["test"]) == True
assert get_na_reason(parsed["test"]) == "round_trip"

# Test 3: snapshot() output recognized
snap = snapshot()
assert is_na(snap["cpu"]["temperature_c"]) == True
assert get_value_or_none(snap["cpu"]["temperature_c"]) is None
```

---

## D-02: Type Validation Missing (Critical)

### **Files**
- `scripts/field_contract_consumer.py` — `validate_field()`, `validate_snapshot()` (lines 40-95)

### **Problem**
`validate_field()` only checks:
1. Contract exists for path
2. NA reason matches expected (if NA)

**Does NOT validate:** types, units, cardinality, array lengths, object structure, value ranges.

### **Expected Behavior**
`validate_field()` performs **full type validation** per contract:
- Scalar types: `int`, `float`, `string`, `boolean`, `null`
- Arrays: element type, length matches `cardinality` (e.g., `array[20]`)
- Objects: required properties present, nested types correct
- NA sentinels handled correctly
- Units not validated directly but documented

### **Remediation**
Add `validate_type(value, contract)` function:

```python
def validate_type(value: Any, contract: dict, path: str = "") -> list[str]:
    errors = []
    if is_na(value):
        return errors  # NA is valid per se
    
    ctype = contract.get("type") or contract.get("allOf")
    
    # Handle union types: ["integer", "null"]
    if isinstance(ctype, list):
        if value is None and "null" in ctype:
            return errors
        # Check if value matches any non-null type
        type_map = {"integer": int, "number": (int, float), "string": str, "boolean": bool, "object": dict, "array": list}
        matched = any(isinstance(value, type_map.get(t, type(None))) for t in ctype if t != "null")
        if not matched:
            errors.append(f"{path}: value {value!r} type {type(value).__name__} not in {ctype}")
        return errors
    
    # Single type or object/array
    if isinstance(ctype, dict):
        # Object schema
        if not isinstance(value, dict):
            errors.append(f"{path}: expected object, got {type(value).__name__}")
        else:
            # Check required properties
            required = ctype.get("required", [])
            for req in required:
                if req not in value:
                    errors.append(f"{path}.{req}: missing required property")
            # Recurse for properties
            props = ctype.get("properties", {})
            for k, v in value.items():
                if k in props:
                    errors.extend(validate_type(v, props[k], f"{path}.{k}"))
    elif ctype == "array":
        if not isinstance(value, list):
            errors.append(f"{path}: expected array, got {type(value).__name__}")
        else:
            items = contract.get("items", {})
            for i, item in enumerate(value):
                errors.extend(validate_type(item, items, f"{path}[{i}]"))
            # Cardinality check
            card = contract.get("cardinality", "")
            if card.startswith("array[") and card.endswith("]"):
                expected = int(card[6:-1])
                if len(value) != expected:
                    errors.append(f"{path}: array length {len(value)} != expected {expected}")
    else:
        # Primitive type
        type_map = {"integer": int, "number": (int, float), "string": str, "boolean": bool}
        expected = type_map.get(str(ctype))
        if expected and not isinstance(value, expected):
            errors.append(f"{path}: expected {ctype}, got {type(value).__name__}")
    
    return errors
```

Update `validate_field()` to call this and aggregate errors.

### **Acceptance Tests**
```python
# Test 1: Type mismatch detected
snap = {"test": "not_a_number"}
contract = {"type": "number", "unit": "MHz"}
result = validate_field({"test": "not_a_number"}, "test")  # with contract injected
assert result["valid"] == False
assert any("expected number" in e for e in result["errors"])

# Test 2: Array length validated
snap = {"cpu": {"per_core_load_pct": [1,2,3]}}  # only 3, contract says array[20]
result = validate_field(snap, "cpu.per_core_load_pct")
assert result["valid"] == False
assert any("array length" in e for e in result["errors"])

# Test 3: Object structure validated
snap = {"gpu_detailed": {"utilization": {"gpu_pct": 50}}}  # missing memory_pct
result = validate_field(snap, "gpu_detailed.utilization")
assert result["valid"] == False

# Test 4: NA passes type validation
snap = {"cpu": {"temperature_c": {"value": None, "na_reason": "test"}}}
result = validate_field(snap, "cpu.temperature_c")
assert result["valid"] == True  # NA is valid
```

---

## D-03: GPU Memory Missing from gpu_thermals() (High)

### **Files**
- `scripts/field_contract_consumer.py` — `gpu_thermals()` (lines ~140-160), `adaptive_quality_preset()` (lines ~200-240)

### **Problem**
`gpu_thermals()` returns: `temperature_c`, `power_w`, `fan_rpm`, `utilization_pct`, `memory_util_pct`, `clocks_mhz`, `pstate`, `timestamp`
**Missing:** `memory_mb` (used/total/free)

`adaptive_quality_preset()` does:
```python
gpu = gpu_thermals(snapshot)
gpu_mem = gpu.get("memory_mb") or {}  # Always empty!
gpu_total = gpu_mem.get("total", 0)    # Always 0
```

### **Expected Behavior**
`gpu_thermals()` includes `memory_mb` with `{used, total, free}` from `gpu_detailed.memory_mb`.

### **Remediation**
```python
def gpu_thermals(snapshot: dict) -> dict:
    # ... existing fields ...
    mem = extract_field(snapshot, "gpu_detailed.memory_mb")
    return {
        # ... existing ...
        "memory_mb": get_value_or_none(mem),  # Returns {used, total, free} or None
        "timestamp": extract_field(snapshot, "timestamp_utc")
    }
```

### **Acceptance Tests**
```python
snap = snapshot()  # live or mocked
gpu = gpu_thermals(snap)
assert "memory_mb" in gpu
assert gpu["memory_mb"] is not None
assert "total" in gpu["memory_mb"]
assert "used" in gpu["memory_mb"]
assert "free" in gpu["memory_mb"]

# Adaptive quality now uses real memory
preset = adaptive_quality_preset(snap)
# Should not log "GPU VRAM constrained" due to missing data
```

---

## D-04: Fan Speed Unit Wrong (High)

### **Files**
- `scripts/hw_producer.py` — `probe_gpu_detailed()` line ~45 (`fan_rpm = _parse_na(parts[5], "fan.speed")`)
- `schemas/hw_producer_field_contract_v1.json` — field contract for `gpu_detailed.fan_rpm`

### **Problem**
nvidia-smi `fan.speed` reports **percentage** (0-100%), not RPM. Contract says `unit: "RPM"`.

### **Expected Behavior**
- Unit corrected to `percent` in contract
- Field renamed or documented as percentage
- If RPM truly needed, note as unavailable on this hardware

### **Remediation**
1. **Contract:** Change `unit` from `"RPM"` to `"percent"` in `hw_producer_field_contract_v1.json`
2. **Producer:** Keep as-is (nvidia-smi returns percentage); optionally rename field to `fan_pct`
3. **Consumer:** Update any RPM assumptions

### **Acceptance Tests**
```python
# Contract check
with open("schemas/hw_producer_field_contract_v1.json") as f:
    contract = json.load(f)
fan_contract = contract["field_contracts"]["gpu_detailed.fan_rpm"]
assert fan_contract["unit"] == "percent"  # not "RPM"

# Producer returns percentage
snap = snapshot()
fan = snap["gpu_detailed"]["fan_rpm"]
# Should be 0-100 range if available, or NA
```

---

## D-05: Reader Suppresses Validation Exceptions (High)

### **Files**
- `scripts/hw_producer_reader.py` — `LiveReader._run_loop()` lines ~150-170

### **Problem**
```python
if self.config.validate_against_schema and self._schema:
    try:
        import jsonschema
        jsonschema.validate(snap, self._schema)
    except Exception:
        pass  # Silent swallow — invalid snapshots stored!
```

### **Expected Behavior**
- Validation failure → snapshot marked invalid, not silently stored as valid
- Option: store with `validation_status: "failed"` + errors, or reject entirely
- Never silent pass

### **Remediation**
```python
if self.config.validate_against_schema and self._schema:
    try:
        import jsonschema
        jsonschema.validate(snap, self._schema)
        snap["validation_status"] = "passed"
    except jsonschema.ValidationError as e:
        snap["validation_status"] = "failed"
        snap["validation_errors"] = str(e)
        # Option A: log and store with failure status
        # Option B: reject (don't append to history)
        logger.warning(f"Validation failed: {e}")
```

### **Acceptance Tests**
```python
# Create invalid snapshot (missing required field)
invalid_snap = {"snapshot_id": "test", "timestamp_utc": "2026-01-01T00:00:00Z"}

config = ReaderConfig(validate_against_schema=True, schema_path=schema_path)
reader = LiveReader(config)
# Inject invalid snapshot via internal method or mock
# Verify:
# 1. snapshot gets validation_status = "failed"
# 2. validation_errors populated
# 3. Does NOT silently pass as valid
```

---

## D-06: Transfer Latency Includes Allocation/Sync (Medium)

### **Files**
- `scripts/hw_producer.py` — `probe_gpu_transfer_latency()` lines ~120-170

### **Problem**
Current implementation:
```python
for _ in range(iterations):
    t0 = time.perf_counter()
    dev_buf = cp.asarray(host_buf)  # Includes allocation + H2D
    cp.cuda.Stream.null.synchronize()
    h2d_times.append(...)

    t0 = time.perf_counter()
    _ = dev_buf.get()  # Includes D2H + sync
    d2h_times.append(...)
```

**Measures:** allocation + H2D + sync + D2H + sync — not pure transfer.

### **Expected Behavior**
Separate measurements:
1. **Allocation** (separate probe)
2. **Pure H2D** (pre-allocated buffer)
3. **Pure D2H** (pre-allocated buffer)  
4. **Sync overhead** (separate)
4. **Combined** (current, labeled as "full_cycle")

### **Remediation**
```python
def probe_gpu_transfer_latency(size_mb: int = 10, iterations: int = 5) -> dict:
    # Pre-allocate buffers OUTSIDE timing loop
    n_elements = (size_mb * 1024 * 1024) // 8
    host_buf = np.random.rand(n_elements).astype(np.float64)
    dev_buf = cp.asarray(host_buf)  # Pre-alloc
    cp.cuda.Stream.null.synchronize()
    
    h2d_times = []
    d2h_times = []
    
    for _ in range(iterations):
        # Pure H2D: copy to PRE-ALLOCATED device buffer
        t0 = time.perf_counter()
        dev_buf.set(host_buf)  # or cp.copyto(dev_buf, host_buf)
        cp.cuda.Stream.null.synchronize()
        h2d_times.append((time.perf_counter() - t0) * 1000)
        
        # Pure D2H: copy from PRE-ALLOCATED device buffer
        t0 = time.perf_counter()
        _ = dev_buf.get()
        d2h_times.append((time.perf_counter() - t0) * 1000)
    
    # Also measure allocation separately
    alloc_times = []
    for _ in range(iterations):
        t0 = time.perf_counter()
        _ = cp.asarray(host_buf)
        cp.cuda.Stream.null.synchronize()
        alloc_times.append((time.perf_counter() - t0) * 1000)
    
    return {
        "h2d_ms": {...}, "d2h_ms": {...}, 
        "alloc_ms": {...},
        "bandwidth_gb_s": {...}
    }
```

### **Acceptance Tests**
```python
result = probe_gpu_transfer_latency(size_mb=10, iterations=5)
assert "h2d_ms" in result
assert "d2h_ms" in result
assert "alloc_ms" in result  # NEW
# Verify h2d_ms < combined_ms from old method
```

---

## D-07: Producer Git Identity Environment-Dependent (Medium)

### **Files**
- `scripts/hw_producer.py` — `probe_git()` lines ~290-315, `_producer_meta()` lines ~41-52

### **Problem**
`_producer_meta()` uses `git.Repo(search_parent_directories=True)` which finds **whatever repo is upward** — may be audit repo, production repo, or parent. `probe_git()` runs `git rev-parse HEAD` in CWD.

### **Expected Behavior**
- Producer identity fixed to **this module's repo** (audit lab)
- Explicit repo path, not search
- Document which repo the commit belongs to

### **Remediation**
```python
# In _producer_meta() — hardcode to this module's directory
import os
MODULE_DIR = Path(__file__).parent.parent  # audit repo root
try:
    _REPO = git.Repo(MODULE_DIR)
    _PRODUCER_COMMIT = _REPO.head.object.hexsha[:12]
    _PRODUCER_DIRTY = _REPO.is_dirty()
except Exception:
    _PRODUCER_COMMIT = None
    _PRODUCER_DIRTY = None
```

### **Acceptance Tests**
```python
# Run from different directories, producer_commit should be same
import hw_producer
assert hw_producer._PRODUCER_COMMIT is not None
# Verify it matches audit repo HEAD, not production repo
```

---

## D-08: CPU Readings Combine Sampling Mechanisms (Medium)

### **Files**
- `scripts/hw_producer.py` — `probe_cpu_detailed()` lines ~160-230

### **Problem**
Mixes:
1. `psutil.cpu_percent(interval=0.1)` — 100ms sample
2. `psutil.cpu_percent(interval=0.1, percpu=True)` — another 100ms sample
3. `psutil.cpu_freq()` — instantaneous
4. Win32 CIM — separate query

**Different timestamps, different intervals, no synchronization.**

### **Expected Behavior**
- Document each measurement's source and sampling method
- Add `measurement_ts` per field (when that specific value was read)
- Or: single synchronized sample window

### **Remediation**
```python
def probe_cpu_detailed() -> dict:
    meta = _producer_meta({"probe": "cpu_detailed"})
    out = {"state": "ok", "reason": "ok", "producer": meta}
    measure_ts = datetime.now(timezone.utc).isoformat()
    
    # Single psutil sample window
    load_pct = psutil.cpu_percent(interval=0.1)
    per_core = psutil.cpu_percent(interval=0.0, percpu=True)  # non-blocking
    freq = psutil.cpu_freq()
    
    out["load_pct"] = {"value": load_pct, "measurement_ts": measure_ts, "source": "psutil.cpu_percent(interval=0.1)"}
    out["per_core_load_pct"] = {"value": per_core, "measurement_ts": measure_ts, "source": "psutil.cpu_percent(percpu=True)"}
    out["max_freq_mhz"] = {"value": freq.max if freq else None, "source": "psutil.cpu_freq().max"}
    # ... etc
```

### **Acceptance Tests**
```python
snap = snapshot()
cpu = snap["cpu"]
# Each numeric field has measurement_ts and source
for key in ["load_pct", "current_freq_mhz", "physical_cores"]:
    val = cpu.get(key)
    if isinstance(val, dict) and "value" in val:
        assert "measurement_ts" in val
        assert "source" in val
```

---

## Cross-Cutting: Timestamp Distinction (All)

### **Requirement**
Add to contract and producer:
| Timestamp | Meaning | Where |
|---|---|---|
| `measurement_ts` | When hardware value was read | Per-field in producer |
| `snapshot_ts` | When full snapshot assembled | `timestamp_utc` in snapshot |
| `render_ts` | When consumer/renderer consumed | Consumer responsibility |

### **Implementation**
1. Add `measurement_ts` to each field in producer (D-08 pattern)
2. Keep `timestamp_utc` as snapshot assembly time
3. Consumer adds `render_ts` on receipt
4. Contract documents all three

---

## Remediation Order (Dependency-Aware)

| Phase | Defects | Reason |
|---|---|---|
| 1 | D-01 | Foundation — NA must work for all other fixes |
| 2 | D-02 | Enables verification of all other fixes |
| 3 | D-03, D-04 | Data correctness for adaptive quality |
| 4 | D-05 | Reader reliability |
| 5 | D-06, D-07, D-08 | Producer correctness |
| 6 | Timestamp distinction | Cross-cutting |

---

## Verification Gates (Post-Remediation)

| Gate | Test | Pass Criteria |
|---|---|---|
| G1 | NA round-trip (class ↔ dict ↔ JSON) | All 3 forms recognized, no leakage |
| G2 | Full type validation | 88/88 fields type-checked; injected errors caught |
| G3 | Unit integrity | Fan=percent, temp=°C, power=W, clocks=MHz, etc. |
| G4 | Reader freshness | 60s run: timestamps strictly increase, no dupes |
| G5 | Consumer integrity | `gpu_thermals.memory_mb` present; adaptive uses it |
| G6 | Renderer invariance | Numerical params unchanged when quality changes |
| G7 | Reproducibility | Independent run reproduces numerical baseline |

---

## Authorization Required

This specification is **read-only**. Remediation requires explicit authorization per defect or phase. No modifications until authorized.

**Files to modify:**
- `scripts/hw_producer.py` — D-01, D-04, D-06, D-07, D-08
- `scripts/field_contract_consumer.py` — D-01, D-02, D-03
- `scripts/hw_producer_reader.py` — D-05
- `schemas/hw_producer_field_contract_v1.json` — D-04, timestamp distinction
- `schemas/hw_producer_snapshot_v1.json` — timestamp distinction (if schema changes)

---

**End of Specification**