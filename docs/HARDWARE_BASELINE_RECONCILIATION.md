# Hardware Baseline Reconciliation

**Date:** 2026-12-15
**Baseline Commit:** `bfb08b48217ea38a43735978e0f3d1e194ec6567` (main)
**Status:** READ-ONLY RECONCILIATION PLAN — Live execution pending
**Prerequisites:** `HARDWARE_BASELINE_INVENTORY.md`, `HARDWARE_PRODUCER_PROVENANCE.json`, `HARDWARE_MEASUREMENT_COMPARISON.json` (template)

---

## **Objective**

Establish a side-by-side reconciliation between historical hardware baselines and a new live measurement from `reacquire_hardware_baseline.py`, preserving all historical evidence unchanged.

---

## **Reconciliation Scope**

| Baseline Artifact | Producer Classification | Reconciliation Target |
|---|---|---|
| `environment_fingerprint.json` | ORIGIN_UNRESOLVED | New live fingerprint from `reacquire_hardware_baseline.py` |
| `environment_qualification_matrix_2026-11-29.md` | PRODUCER_VERIFIED | Updated matrix with current readings |
| Historical CUDA benchmarks (`benchmarks/results_2026-11-20_cuda.json`) | SHELL_MANUAL_CAPTURE | Not re-run; preserved as historical reference |
| HWTEL telemetry records | PRODUCER_VERIFIED | New telemetry run with same producers |
| EXEC-D273 execution records | PRODUCER_VERIFIED | Not re-run; preserved as historical |
| Phase 3.7 lineage | PRODUCER_VERIFIED | Not re-run; preserved |

---

## **Reconciliation Protocol**

### **1. Pre-Execution Checks**
- [ ] Verify `reacquire_hardware_baseline.py` script SHA-256 matches downloaded version
- [ ] Confirm baseline file `environment_fingerprint.json` exists and is readable
- [ ] Record current Git commit (`bfb08b4`) and dirty state
- [ ] Record Python executable and version (WindowsApps 3.11.9)
- [ ] Record CUDA driver version via `nvidia-smi`

### **2. Execution**
```powershell
# From audit workspace root
python scripts/reacquire_hardware_baseline.py `
  --baseline environment_fingerprint.json `
  --output forward/hw_telemetry/reacquisitions/current.json
```

### **3. Post-Execution Validation**
- [ ] Output file exists and is valid JSON
- [ ] Output contains `run_id`, `started_at_utc`, `ended_at_utc`, `duration_ms`
- [ ] Output contains `cpu`, `gpu`, `ram`, `cuda`, `comparison` sections
- [ ] `comparison.fields` array populated with all template fields
- [ ] Each field has `qualification`: SAME / DIFFERENT / COMPARABLE / HISTORICAL_ONLY / CURRENT_ONLY / UNAVAILABLE_HISTORICAL / UNAVAILABLE_CURRENT
- [ ] No field marked as qualification without explicit evidence

### **4. Comparison Qualification Rules**

| Qualification | Meaning | When Applied |
|---|---|---|
| `SAME` | Values identical within tolerance | Static identifiers (cores, total VRAM, driver version) |
| `COMPARABLE` | Values differ but units/methods comparable | GPU temp, power, utilization, clocks, VRAM used/free |
| `DIFFERENT_IF_AVAILABLE` | Historical unavailable, current available | CuPy status (historical FAIL, current may work) |
| `SAME` | Static values identical | GPU total memory, CPU cores, driver version |
| `COMPARABLE` | Dynamic values with same units/method | GPU temp, power, utilization, clocks, VRAM used/free, RAM available |
| `HISTORICAL_ONLY` | Historical has value, current N/A | Baseline had value, current producer doesn't measure |
| `CURRENT_ONLY` | Current has value, historical N/A | Current producer measures field baseline didn't |
| `UNAVAILABLE_HISTORICAL` | Historical NA, current has value | Baseline didn't measure, current does |
| `UNAVAILABLE_CURRENT` | Current NA, historical had value | Current producer can't measure, baseline did |

### **4. Tolerance Thresholds**

| Measurement | Tolerance | Rationale |
|---|---|---|
| GPU temperature | ±2°C | Sensor noise, workload variation |
| GPU power | ±5W | Sensor noise, workload variation |
| GPU utilization | ±5% | Sampling window variation |
| GPU clocks | ±50 MHz | Dynamic clock scaling |
| VRAM used/free | ±50 MB | Allocation fragmentation |
| RAM available | ±0.5 GB | OS caching, background processes |
| CPU frequency | ±100 MHz | Dynamic scaling |
| CPU load | ±10% | Sampling window (0.1s) variation |

---

## **5. Reconciliation Output**

### **Primary Deliverable: `HARDWARE_MEASUREMENT_COMPARISON.json`**
- Populated template from `docs/HARDWARE_MEASUREMENT_COMPARISON.json`
- Written to `forward/hw_telemetry/reacquisitions/current.json`
- Also copied to `docs/HARDWARE_MEASUREMENT_COMPARISON_2026-12-15_live.json`

### **Secondary Deliverable: `HARDWARE_BASELINE_RECONCILIATION.md` (this document updated)**
- Summary table of all field qualifications
- Discrepancy analysis for each `DIFFERENT` qualification
- Updated `environment_qualification_matrix_2026-11-29.md` if needed
- Updated `environment_fingerprint.json` if regeneration authorized

---

## **6. Discrepancy Handling**

### **If DISC-01 (Python version conflict) persists:**
- Document whether new fingerprint matches `environment_fingerprint.json` (3.11.9) or matrix claim (3.14.9)
- Do not modify historical files; document in reconciliation

### **If DISC-02 (fan unit) affects comparison:**
- New producer measures fan as percentage
- Historical has no fan data (null)
- Qualify as `CURRENT_ONLY` with note about unit

### **If DISC-03 (CPU CIM overwrite) affects comparison:**
- New producer should separate psutil vs CIM sources
- Compare each source independently if possible

### **If CUDA/CuPy status changes:**
- Historical: CuPy import FAIL
- Current: May succeed (if `.venv_p3_cu12_runtime` fixed)
- Qualify as `DIFFERENT_IF_AVAILABLE` with explicit note

---

## **7. Preservation Rules**

- **No historical files modified** — all reconciliation outputs are new files
- **Historical baselines preserved** — `environment_fingerprint.json` unchanged
- **All evidence preserved** — raw output, comparison, qualification stored
- **Qualifications explicit** — no `SAME` claimed without evidence
- **Differences documented** — not suppressed or explained away

---

## **8. Authorization Required**

| Action | Authorization |
|---|---|
| Execute `reacquire_hardware_baseline.py` | **REQUIRED** |
| Regenerate `environment_fingerprint.json` | **REQUIRED** (separate from reconciliation) |
| Update `environment_qualification_matrix_2026-11-29.md` | **REQUIRED** |
| Modify any historical baseline file | **FORBIDDEN** |

---

## **9. Current Status**

| Step | Status |
|---|---|
| Inventory complete | ✅ `HARDWARE_BASELINE_INVENTORY_2026-12-15.md` |
| Producer provenance complete | ✅ `HARDWARE_PRODUCER_PROVENANCE.json` |
| Comparison template ready | ✅ `HARDWARE_MEASUREMENT_COMPARISON.json` |
| New producer script | ✅ `scripts/reacquire_hardware_baseline.py` (not installed) |
| **Live execution** | **PENDING AUTHORIZATION** |
| Comparison output | **PENDING** |
| Reconciliation report | **PENDING** |

---

## **10. Next Action**

**Authorize execution of `reacquire_hardware_baseline.py`** with the protocol above. The script is ready at `scripts/reacquire_hardware_baseline.py` (downloaded artifact, not yet in repo). Installation into repo and execution requires explicit authorization.

**Command to run (from audit workspace root):**
```powershell
python scripts/reacquire_hardware_baseline.py `
  --baseline environment_fingerprint.json `
  --output forward/hw_telemetry/reacquisitions/current.json
```