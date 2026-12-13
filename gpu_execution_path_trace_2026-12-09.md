# GPU Execution Path Trace — Production Repo

**Date:** 2026-12-09
**Scope:** Read-only inspection of the production repo (`C:\Users\krist\Desktop\quantum-simulation-main\quantum-simulation-main`).
**Governance:** Production repo untouched. No source modifications, no installs, no test execution that writes repo artifacts, no benchmark regeneration, no commits/pushes. This is a new additive audit artifact; it does not modify the recovered-producer deliverables or their classifications.

**Subject:** The production GPU execution path — `runner.py → SplitStep3DGPU → CuPy` — and the role of `quantumlab/solvers/backends.py`.

---

## 1. Corrected execution path (confirmed)

```
runner.py  (quantumlab/runner.py:103,124)
   | cfg["gpu"] == True  AND  dimension == 3
   v
SplitStep3DGPU  (quantumlab/solvers/split_step_3d_gpu.py)
   | internal CUPY_AVAILABLE + device selection + fallback  (lines 45-56)
   | own cp.asarray / cp_fftn / cp_ifftn  (lines 60-62, 147-160)
   v
CuPy operations on CUDA device
   | cp.asnumpy(psi_gpu) at line 115 / 145  (implicit default-stream sync via D2H copy)
   v
Numerical results (CPU WaveFunction3D)
```

**`backends.py` is NOT on this path.** It is not imported by `runner.py`, `split_step_3d_gpu.py`, or `perf_comparison.py`. It is live only for a different solver (`SplitOperatorSolver`, via `split_operator.py:34,129`), its benchmark (`gpu_split_operator.py:18`), and its tests (`test_backends.py`). See §3.

---

## 2. Evidence collection — findings

### 2.1 `runner.py` — configuration and dispatch

`quantumlab/runner.py`:
- line 16: `from quantumlab.solvers.split_step_3d_gpu import SplitStep3DGPU` (direct import, not via `backends`).
- line 103: `gpu = bool(cfg.get("gpu", False))`.
- lines 107-116: for `solver == "split_operator"`, `gpu=True` maps `backend` to `"cupy"` and constructs `SplitOperatorSolver(..., backend=solver_backend)`. This is the one place `backends`-style backend naming is wired — but to `SplitOperatorSolver`, not `SplitStep3DGPU`.
- lines 122-125: for `dimension == 3`, `if gpu: return SplitStep3DGPU(...)` else `return SplitStep3DSolver(...)`.

**Determination:** `runner.py` dispatches GPU by a config boolean (`cfg["gpu"]`) directly to `SplitStep3DGPU`. It does not consult `backends.py` and does not perform any backend resolution itself. GPU is *requested* by config; *initialization* and *fallback* are decided inside `SplitStep3DGPU.__init__`.

### 2.2 `split_step_3d_gpu.py` — array allocation, backend resolution, kernels

`quantumlab/solvers/split_step_3d_gpu.py` (self-contained; does not import `backends`):
- lines 15-19: `try: import cupy ... CUPY_AVAILABLE=True / except ImportError: CUPY_AVAILABLE=False, cp=None`. **Note: `CUPY_AVAILABLE` is import-only, not device-aware.**
- line 45: `self._gpu = CUPY_AVAILABLE`.
- lines 49-56: if `_gpu`, `cp.cuda.runtime.getDeviceCount()`, validate `device_id`, `cp.cuda.Device(device_id).use()`; on any exception prints `[WARN] ... Falling back to CPU.` and sets `self._gpu = False`. **So device-selection failure is a runtime fallback, not an exception.**
- lines 60-62: `self.V_static = cp.asarray(...)` and `self.T_k = cp.asarray(..., dtype=cp.float64)` — grid operators transferred to device once at init.
- line 115 / 145: `return WaveFunction3D(self.grid, cp.asnumpy(psi_gpu))` — final D2H copy (blocking, implicitly synchronizes the default stream).
- line 129: `step_sequence()` — batched in-VRAM stepping; transfers `initial_wf.psi` to GPU once, loops `steps` via `_step_gpu_internal`, downloads final state once.
- line 147: `_step_gpu_internal` — the kernel body: `psi_gpu *= self.U_V; psi_k = cp_fftn(psi_gpu); psi_k *= self.U_T; psi_gpu = cp_ifftn(psi_k); psi_gpu *= self.U_V`, plus optional renormalization.
- line 162: `backend` property returns `"cupy"` if `self._gpu` else `"scipy-cpu"`.

**Determination:** array allocation, backend resolution (import + device select + fallback), and kernels are all internal to `SplitStep3DGPU`. The "Backend / array resolution" stage in the corrected path is *this module's own logic*, not `backends.py`. `step()` (line ~108) returns a CPU `WaveFunction3D` after a single D2H per call; `step_sequence()` keeps everything on-device until one final D2H.

### 2.3 `backends.py` — actual callers and responsibility

`quantumlab/solvers/backends.py` defines `ArrayBackend` (dataclass), `cupy_available()`, `numpy_backend()`, `cupy_backend()`, `get_backend()`.

**Import graph (grep over all .py):**
- `quantumlab/solvers/split_operator.py:34,129` — `from quantumlab.solvers.backends import get_backend`; constructs `self._be = get_backend(backend, workers, device_id)` and uses `_be.to_device/_be.to_host/_be.xp`. **This is the live consumer.**
- `benchmarks/gpu_split_operator.py:18` — `from quantumlab.solvers.backends import cupy_available`.
- `tests/test_backends.py:19` — `from quantumlab.solvers.backends import ArrayBackend, get_backend, cupy_available`.
- **Not imported by:** `runner.py`, `split_step_3d_gpu.py`, `perf_comparison.py`, `split_step_3d*.py` (CPU), `multicomponent.py` (uses its own path).

**Determination:** `backends.py` is a real, used abstraction — but for the **SplitOperatorSolver** path (the nonlinear/rotating-frame GPE solver), not for the production `SplitStep3DGPU` path from `runner.py`. It is *not* "effectively disconnected" — it is connected to a different solver. For `SplitStep3DGPU`, backend resolution is duplicated inline (lines 45-56) rather than routed through `backends.get_backend`.

### 2.4 GPU synchronization

Scan of ALL text files in the production repo (`.py/.ipynb/.md/.json/.txt/.toml/.cfg/.ini`) for `synchron|Stream.null|deviceSynchronize` → **0 hits**. There is **no explicit synchronization anywhere** in the production source.

The only implicit synchronization is via `cp.asnumpy()` (lines 115, 145): a device→host copy that blocks until the default-stream work completes. `perf_comparison.py` times `step_sequence` (lines 127-129) with `time.perf_counter()`, and that timed region includes the final `cp.asnumpy` at line 145 — so the measurement implicitly includes a device sync at the end. The CPU path (`perf_comparison.py` lines 99-107) times a per-step `solver_cpu.step` loop.

**Asymmetry worth recording:** the GPU timing is *batched* (`step_sequence`, N steps in one device-resident call, one D2H at the end), while the CPU timing is *per-step* (`solver_cpu.step` in a Python loop, one call per step). The comparison is therefore batched-GPU vs per-step-CPU — the GPU avoids per-step host/launch overhead that the CPU loop pays. This is a real methodological asymmetry, not a bug, but it means the speedup is not a like-for-like per-step comparison. (The warm-up covers both entry points, lines 118-123.)

### 2.5 GPU attribution

`benchmarks/results_2026-11-20_cuda.json` (6 rows) and `results_2026-11-20_cuda.meta.json`:
- rows: N=32..192, all `backend="cupy"`, `run_status="PASSED"`, `gpu_device="NVIDIA RTX A1000 6GB Laptop GPU"`, `gpu_cuda_version="13020"`, `relative_error` ~1e-14, speedups 3.98–16.81.
- meta: `cupy=14.2.0`, `cuda_driver=13020`, `gpu="NVIDIA RTX A1000 6GB Laptop GPU"`, `git_sha=78eaff6aa68e37c4f302ecaf5cedeaeae22e14f9`, `git_branch=remediation/2026-11-20`, **`git_dirty=true`**, timestamp 2026-11-20T19:58:13Z.

`perf_comparison.py` has an anti-fabrication guard: lines 138-146 null every GPU field if `backend != "cupy"` (i.e. if the solver silently fell back), and line 155 sets `run_status="PASSED"` only when `backend=="cupy"`. `probe_gpu_status()` (lines 42-75) reads device name/driver/device-count.

**Determination:** GPU *execution* is attested by `backend=="cupy"` (self-reported by the solver, which is true only if `self._gpu` survived device selection) plus numerical parity vs CPU plus a populated device/CuPy/CUDA metadata block. There is **no device UUID, no explicit synchronization/readback verification, and no independent attestation** that the work ran on the device rather than producing identical numbers some other way. `git_dirty=true` means the recorded tree had uncommitted changes (same provenance gap as the audit lab).

Contrast: `results_2026-11-20_gpu_unavailable.json` records the no-CuPy case with all-null GPU fields and `run_status="UNAVAILABLE"` — correct null-not-zero behavior. Legacy `results.json` has `speedup: 0.0` with null GPU times (inconsistent; stale).

### 2.6 `test_3d_gpu_solver.py` — what the tests prove

`tests/test_3d_gpu_solver.py`:
- lines 40/55/72/94/136: `@pytest.mark.skipif(not CUPY_AVAILABLE, reason="CuPy not installed")`. **Critical gap: `CUPY_AVAILABLE` is import-only (line 17-19), not device-aware.** On a machine with CuPy installed but no CUDA device, these would NOT skip; `SplitStep3DGPU` would fall back to `scipy-cpu`, and `assert solver.backend == "cupy"` (line 44) would **FAIL** (not skip). The skip condition is too weak — it should be `cupy_available()` (device-aware) as `test_backends.py:155` correctly does.
- line 44: `assert solver.backend == "cupy"` (attempts to assert device path).
- line 88: CPU/GPU parity `rtol=1e-5` (`test_3d_gpu_matches_cpu`).
- line 106: `step_sequence` vs per-step `rtol=1e-12` (`test_step_sequence_matches_individual_steps`).
- lines 123-130: `test_cpu_fallback_produces_valid_result` uses `device_id=999` to force fallback and asserts `backend=="scipy-cpu"` — this one runs everywhere and is the only deterministic fallback test.
- line 153: `assert solver.backend in ("cupy","scipy-cpu")`.

**What the tests prove:** norm conservation, energy conservation, CPU/GPU numerical parity (1e-5), `step_sequence` batch equivalence (1e-12), forced CPU fallback correctness, varied potentials, and backend string. They do **not** prove device execution independently — `backend=="cupy"` is the solver's self-report, and parity would also pass if both sides were CPU (except the explicit `backend=="cupy"` assert, which catches the fallback in the GPU tests). The `skipif` weakness means a CuPy-no-GPU host produces a **failure**, not a clean skip, on the GPU tests — a test-logic defect, not a false pass.

### 2.7 `gpu_validation.ipynb` — notebook evidence and limitations

`notebooks/gpu_validation.ipynb`: 8 cells (7 code, 1 markdown), **0 code cells with outputs, 0 with `execution_count`** — i.e. **unexecuted**. It is a recipe, not evidence. It instructs: clone upstream `rasidi3112/quantum-simulation`, `pip install ./quantum-simulation[dev]`, run full pytest, run `tests/test_backends.py::test_real_cupy_matches_cpu` + `tests/test_3d_gpu_solver.py`, and run `benchmarks/gpu_split_operator.py`. Cell 3 imports `cupy_available, get_backend` from `backends` (the SplitOperatorSolver path). **No executed output exists in the notebook**, so it corroborates nothing on its own.

### 2.8 `gpu_split_operator.py` and `validation_suite.py` / `validation_report.md`

- `benchmarks/gpu_split_operator.py`: benchmarks `SplitOperatorSolver` (not `SplitStep3DGPU`) via `backends.cupy_available`; `timed_run` includes the final device→host copy inside the timed region. It is the SplitOperatorSolver GPU benchmark.
- `benchmarks/validation_suite.py`: **0 references to cupy/gpu** — it is a CPU-only validation suite. `benchmarks/validation_report.md` header: "Platform: Python 3.14.6, NumPy 2.4.6, **arm64**." That is an ARM64 platform, not the Windows x86_64 RTX A1000 host. So the validation report is from a different architecture/platform and contains no GPU tests; it does not corroborate GPU execution.

---

## 3. Import and call graph (production GPU path)

```
runner.py
  ├─ imports SplitStep3DGPU  (line 16)
  └─ _build_solver:
       cfg["gpu"]==True & dim==3  ->  SplitStep3DGPU(...)          (line 124)
       cfg["gpu"]==False & dim==3 ->  SplitStep3DSolver(...)        (line 125)
       solver=="split_operator"   ->  SplitOperatorSolver(backend = "cupy" if gpu else cfg backend)  (lines 107-116)

SplitStep3DGPU  (self-contained; does NOT import backends)
  ├─ __init__: CUPY_AVAILABLE (import) -> getDeviceCount -> Device(device_id).use() -> fallback _gpu=False
  ├─ allocates V_static, T_k as cp.float64
  ├─ step() / step_sequence() / _step_gpu_internal(): cp_fftn/cp_ifftn + U_V/U_T
  └─ backend property -> "cupy" | "scipy-cpu"

backends.py (separate, SplitOperatorSolver path only)
  ├─ split_operator.py -> get_backend(...) -> ArrayBackend (cupy/numpy)
  ├─ gpu_split_operator.py -> cupy_available()
  └─ test_backends.py -> ArrayBackend/get_backend/cupy_available()
```

`perf_comparison.py` imports `SplitStep3DGPU, CUPY_AVAILABLE` directly (line 39) and does **not** use `backends`.

---

## 4. CPU/GPU array ownership and transitions

- **CPU ownership:** `WaveFunction3D.psi` is a NumPy array (CPU). `runner.py` holds CPU wavefunctions; observables (`total_energy_expectation`, `position_expectation`) run on CPU arrays.
- **GPU ownership:** inside `SplitStep3DGPU`, `psi_gpu`, `V`, `U_V`, `U_T`, `T_k` are CuPy arrays (device). `step()` transfers psi→device, runs the whole step on-device, transfers result→CPU (one D2H per step). `step_sequence()` transfers psi→device once, runs all steps on-device, transfers final→CPU once (one D2H total).
- **Transitions:** H2D at entry (`cp.asarray`), D2H at exit (`cp.asnumpy`). No persistent device residency is exposed to the caller; the `WaveFunction3D` boundary is always CPU. `potential_at`/`_update_operators` keep `V` on-device (re-wrapped via `cp.asarray` in `_update_operators`).

---

## 5. Synchronization and timing boundaries

- **No explicit synchronization** anywhere (0 hits). 
- Implicit sync only via `cp.asnumpy()` (lines 115/145) — a blocking D2H that completes the default stream.
- `perf_comparison.py`: GPU timing (lines 127-129) wraps `step_sequence`, so the timer includes the final implicit sync via the terminal `cp.asnumpy` (line 145). CPU timing (lines 99-107) wraps a per-step loop (no sync concept).
- **Asymmetry:** batched-GPU (one D2H) vs per-step-CPU (N calls). Not a like-for-like per-step comparison.
- No `Stream.null.synchronize()`, no event-based timing, no CUDA events.

---

## 6. Test coverage mapped to individual claims

| Claim | Test | Status |
|-------|------|--------|
| GPU requested (config branch) | runner.py:103/124 (no test) | source-only |
| GPU initialized (device select) | test_cpu_fallback (device_id=999) forces fallback; no positive init test | partial |
| GPU executed | backend=="cupy" assert (line 44) + parity (88/106) | self-reported, not independent |
| GPU synchronized | none (no sync; implicit via asnumpy) | not tested |
| GPU verified (independent device evidence) | none — no UUID/readback attestation | **not established** |
| GPU numerically validated | parity 1e-5 (88), step_sequence 1e-12 (106), norm/energy conservation | established for tested configs |
| fallback correctness | test_cpu_fallback (123-130) | established (runs everywhere) |
| skip logic correctness | skipif(not CUPY_AVAILABLE) import-only | **defect** — should be cupy_available() |

Note `test_backends.py:155` correctly uses `cupy_available()` (device-aware) for its real-CuPy test; `test_3d_gpu_solver.py` uses the import-only `CUPY_AVAILABLE`. Inconsistent.

---

## 7. Notebook evidence and limitations

`gpu_validation.ipynb`: unexecuted (0 outputs, 0 execution_count). It is a runbook, not evidence. It references `test_real_cupy_matches_cpu` (SplitOperatorSolver, device-aware skip) and the full suite and `gpu_split_operator.py`. It cannot corroborate execution because it was never run and contains no recorded outputs.

---

## 8. Contradictions, gaps, unresolved questions

1. **`backends.py` is not on the `SplitStep3DGPU` path** despite the review's corrected path implying a shared backend layer. It is live for `SplitOperatorSolver` only. `SplitStep3DGPU` duplicates backend logic inline. (Not a defect per se — a duplication/divergence question: two backend-resolution mechanisms for two 3D solvers.)
2. **Test skip-condition defect:** `test_3d_gpu_solver.py` skips on `CUPY_AVAILABLE` (import-only), so a CuPy-no-GPU host yields a **failure**, not a skip, on GPU tests. `test_backends.py` correctly uses `cupy_available()`. Inconsistent and fragile.
3. **No independent device attestation:** no UUID, no explicit sync/readback verification, no CUDA-event timing. `backend=="cupy"` is self-reported. "GPU verified" is not established.
4. **Timing asymmetry:** batched-GPU vs per-step-CPU. Speedup is not a per-step like-for-like.
5. **`git_dirty=true`** in the benchmark meta — uncommitted changes at record time; provenance gap (same as audit lab). Which files modified is unrecoverable.
6. **Platform mismatch:** `validation_report.md` is arm64 / py3.14.6 / NumPy 2.4.6, no GPU tests — cannot corroborate the Windows x86_64 RTX A1000 benchmark.
7. **Notebook unexecuted** — no corroboration.
8. **Legacy `results.json`** has `speedup: 0.0` with null GPU times (inconsistent; stale).
9. **Unresolved:** whether `SplitStep3DGPU` inline backend logic and `backends.py` should be unified (design question, not a finding); whether the batched-vs-per-step asymmetry is intended.

---

## 9. Updated gate assessment (no silent promotion)

Recorded separately per the requested six-level distinction. Existing classifications preserved; nothing promoted without evidence.

| Level | Determination | Basis |
|-------|---------------|-------|
| GPU **requested** | Yes | `runner.py:103,124` config branch to `SplitStep3DGPU` |
| GPU **initialized** | Partial | `SplitStep3DGPU.__init__` selects device and falls back on failure (lines 49-56); no positive init test; `backend=="cupy"` is the only signal |
| GPU **executed** | Partial (self-reported) | `backend=="cupy"` + numerical parity + populated device/CuPy/CUDA meta in `results_2026-11-20_cuda.json`; no UUID/explicit-sync/readback attestation |
| GPU **synchronized** | Implicit only | No explicit sync; implicit default-stream sync via terminal `cp.asnumpy` inside the timed region; no event/device timing |
| GPU **verified** | **Not established** | No independent device evidence (UUID, readback verification, attestation); notebook unexecuted; validation suite is CPU-only arm64 |
| GPU **numerically validated** | Partial | CPU/GPU parity 1e-5 and step_sequence 1e-12 on tested configs (test_3d_gpu_solver.py:88/106); benchmark relative_error ~1e-14 (N=32..192). Tested configurations only; not full-corpus |

**Overall:** the production GPU path is real and its numerical results are reproducible-in-principle at the tested configurations, but **independent device execution ("verified") is not established** by the current artifacts. The `backends.py` question is resolved: it is live for `SplitOperatorSolver`, disconnected from the `SplitStep3DGPU` path (which duplicates the logic inline). No gate was silently upgraded.

---

## Provenance / governance record

- Production repo: unmodified. HEAD and working tree unchanged by this investigation.
- This report is a new additive file in the audit lab; it does not modify any existing deliverable or classification.
- No test execution, install, or benchmark regeneration was performed (all analysis static).
- Recovered-executable source (if any future run is authorized) would be placed outside the production repo.


---

## Appendix A — Governance clarification (pre-existing dirty state)

At the start of this investigation the production repo was already dirty: modified files included
`quantumlab/runner.py`, `quantumlab/solvers/split_step_3d_gpu.py`, `split_operator.py`, `split_step_1d/2d/3d.py`,
`__init__.py`, `potentials/{disorder,periodic,wells}.py`, and `ALL-FILES.md`, plus untracked
`PRE_UPDATE_BASELINE_MANIFEST_2026-11-26.md` (25,232 bytes, dated 2026-11-25/26, marked "PROVISIONAL — REVIEW REQUIRED").

This dirty state is **pre-existing** and was **not** caused by this investigation, which performed read-only
static inspection only (no writes to the production repo, no test execution, no installs, no benchmark
regeneration, no commits/pushes). The `git_dirty=true` recorded in `results_2026-11-20_cuda.meta.json`
(2026-11-20) is therefore consistent with long-standing uncommitted work in the production tree, and the
which-files-modified provenance gap noted in §2.5/§8 applies to that pre-existing state, not to any change
made during this trace.
