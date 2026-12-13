# D27.3 Implementation-Equivalence Examination — SplitOperatorSolver(backend="cupy")

**Date:** 2026-12-11
**Status:** READ-ONLY source-level examination. No benchmark, no solver rewrite, no execution, no status promotion.
**Question:** Does `SplitOperatorSolver(backend="cupy")` actually execute the canonical 1D D27.3 computation on the GPU, with mathematically equivalent inputs, operations, and boundary conditions?

**Production code examined:** `quantumlab/solvers/backends.py`, `quantumlab/solvers/split_operator.py`, `quantumlab/core/grid.py`, `quantumlab/core/wavefunction.py`, `quantumlab/observables/expectation.py`. Production repo: `quantum-simulation-main/quantum-simulation-main`.

---

## 1. Architecture found (source-level)

**ArrayBackend (`backends.py`).** A frozen dataclass bundling `name`, `xp` (array module), `fftn`/`ifftn` (callables), `to_device` (numpy→backend), `to_host` (backend→numpy). `numpy_backend` uses scipy FFT (`overwrite_x=True`) with `to_device/to_host = np.asarray`. `cupy_backend` uses `cupy` + `cupyx.scipy.fft` (`overwrite_x=True`) with `to_device=cupy.asarray`, `to_host=cupy.asnumpy`, validates `device_id`, and calls `cupy.cuda.Device(device_id).use()`. `get_backend`: `'numpy'`→numpy; `'cupy'`→**raises RuntimeError if CuPy/device unavailable (no fallback)**; `'auto'`→cupy if available else numpy; an ArrayBackend passes through.

**SplitOperatorSolver (`split_operator.py`).**
- `__init__`: `self._be = get_backend(backend, ...)`; `self._T_k = hbar²·k_squared(grid)/(2m)` (numpy); `self._V_static = potential.evaluate(grid)` (numpy, or zeros if potential is None); `_V_static_dev = to_device(_V_static)`; `_mask_dev = to_device(absorber.mask) if absorber else None`; `update_operators()` builds `_U_T` (kinetic propagator exp(c·T_k·h/hbar)) and `_U_V_half` (potential half-step propagator) **on device** via `to_device`.
- `_kinetic_step`: `fftn`/`ifftn` from the backend (`self._be.fftn/ifftn` — cupy for the cupy backend), `psi_k *= self._U_T[w]`, `ifftn` — **on device**.
- `_potential_half_step`: `psi *= self._U_V_half[w]` (device propagator) for static potential/nonlinearity, or `xp.exp(c·V·h/…)` on device — **on device**.
- `_strang`: potential-half → kinetic → potential-half (Strang), all on device. `_advance` loops substeps (Yoshida W1/W0/W1 for order 2), applies `_mask_dev` if present.
- `_upload` = `to_device(np.array(wavefunction.psi, complex))`; `_download` = `wf_class(grid, to_host(psi))`.
- `evolve(wavefunction, n_steps, callback, callback_interval)`: `psi = _upload(wavefunction)`; loop `n_steps`: `psi = _advance(psi)` (stays on device); callback every interval (downloads); **`return _download(psi)`** — final psi copied back to host.
- `step`: `_download(_advance(_upload(wf)))` — per-step upload/download.

**WaveFunction1D (`wavefunction.py`).** `self.psi = np.array(psi, dtype=complex)` — **psi is a numpy array**. `probability_density = |psi|²`, `norm = sum(|psi|²)·dx`, `gaussian(grid,x0,k0,sigma) = exp(-(x-x0)²/4σ²)·exp(i k0 x)` (numpy), `fourier_transform` uses `np.fft.fft`. The WaveFunction object holds numpy regardless of solver backend.

**Grid1D (`grid.py`).** `N`, `x_min/x_max`, `L=x_max−x_min`, `dx=L/N`, `x=np.linspace(x_min,x_max,N,endpoint=False)`, `k=2π·fftfreq(N,dx)`, `dk=2π/L` — **all numpy host arrays**.

**Energy observables (`expectation.py`).** `total_energy_expectation = kinetic_energy_expectation + potential_energy_expectation`. Kinetic = Σ_axes `momentum_squared_expectation(wf,axis,hbar)/(2m)`, where momentum_squared uses `phi_prob=|FFT(psi)|²` and `np.sum(p²·phi_prob·dk)`. Potential = `np.sum(V·probability_density)·dx·dy·dz`. **These are numpy operations on the numpy psi.**

---

## 2. What the GPU actually executes (the key architectural finding)

1. **The GPU executes the time EVOLUTION, not the energy measurement.** `evolve` uploads the numpy psi to the device once, runs all 200 split-step iterations on the device (cupy FFT in `_kinetic_step`, device potential multiplies in `_potential_half_step`), keeping psi on device between callbacks, then downloads the final psi back to host (`_download` → `cupy.asnumpy` → numpy WaveFunction1D). The returned `psi_gpu` is a **numpy** wavefunction.
2. **The energy observable is computed on the host (numpy)** from that copied-back final state. `total_energy_expectation(psi_gpu, …)` runs numpy FFT/np.sum — it does NOT run on the GPU. So "the GPU computes the energy" is **false**; "the GPU computes the dynamics whose final state is then measured on host" is **true**.
3. **Device residency:** one upload at the start of `evolve`, one download at the end (and per-callback). For 200 steps with no callback, the bulk of the work is on device with no per-step host transfer. Good residency.
4. **Synchronization:** the solver has **no explicit per-step `Stream.null.synchronize()`**. Synchronization is implicit at the final download (`cupy.asnumpy` is blocking) and at any callback download. This is correct for a final measurement but means intermediate device state is not explicitly synced per step.
5. **Automatic CPU fallback:** `backend='cupy'` **raises** if CuPy/device is unavailable — there is **no silent CPU fallback** in this path. (`'auto'` would fall back to numpy.) So the D27.3 run cannot silently run on CPU when asked for cupy; it would fail loudly. (The 3D `SplitStep3DGPU` has its own separate fallback, not this class.)
6. **Boundary:** `absorber=None` by default and the D27.3 run passes no absorber → `_mask_dev=None` → no absorbing boundary; the FFT is periodic. Both CPU and GPU paths use the same default, so boundary conditions are equivalent (both periodic/none).
7. **Inputs/operations equivalence:** the solver is backend-agnostic — the same `_U_T`/`_U_V_half` operators (computed from the same numpy `k`/`V` via `to_device`) and the same Strang/Yoshida sequence run on both backends. The differences are the FFT library (cupy vs scipy) and accumulation order → round-off differences, **not bit-identical** (documented in `split_step_3d_gpu.py`; the same principle applies here).

---

## 3. Pass / Fail / Unresolved matrix

| # | Examination item | Verdict | Basis |
|---|------------------|:-------:|-------|
| 1 | Grid1D / WaveFunction1D construction | **PASS** | Same Grid1D(256,−8,8), same gaussian(0,0.5,1).normalize(), same numpy psi/V/dt/hbar/m; psi stored numpy in WaveFunction1D; uploaded identically |
| 2 | ArrayBackend dispatch and CuPy operations | **PASS** | `get_backend('cupy')`→`cupy_backend`; `_kinetic_step`/`_potential_half_step` run on device via `self._xp`/`self._be` |
| 3 | FFT execution and device residency | **PASS** | cupy FFT in `_kinetic_step`; psi uploaded once, kept on device through `evolve`, downloaded once at end |
| 4 | Automatic CPU fallback | **PASS (with caveat)** | `'cupy'` RAISES if unavailable — no silent fallback; `'auto'` would fall back to numpy. The D27.3 explicit-'cupy' path cannot silently substitute CPU |
| 5 | Potential and kinetic energy calculations | **PARTIAL / NO for GPU** | Energy is computed on **host (numpy)** from the copied-back final state; the GPU executes the evolution, not the energy observable |
| 6 | Synchronization and device-to-host transfers | **PASS (with caveat)** | Implicit sync at final download (`asnumpy`); one upload/one download; no explicit per-step sync (correct for final measurement) |
| 7 | Numerical agreement vs an INDEPENDENT CPU reference | **UNRESOLVED** | The existing recomputation is same-code-two-backends (production solver + observable on numpy and cupy, ~1e-15) — **not** an independent implementation. A genuinely independent CPU reference does not exist in the record |

**Immediate question, answered:** The GPU **does** execute the canonical 1D D27.3 **time evolution** with mathematically equivalent inputs, operations (modulo FFT library/accumulation round-off), and boundary conditions (both periodic/none), with good device residency and implicit final synchronization, and with **no silent CPU fallback** (it raises instead). But it does **not** execute the **energy observable** — that is computed on the host from the GPU-evolved state — and the existing "agreement" is against a **same-code** CPU run, not an independent implementation.

---

## 4. Consequences for reuse vs independence

- **Reuse is defensible for the dynamics:** the production `SplitOperatorSolver(cupy)` + `total_energy_expectation` provides correct computational machinery for the D27.3 evolution, with equivalent inputs/operations/boundary and no silent fallback. A clean forward GPU execution could either reuse this path (under a new execution_id, with device-residency/sync/readback explicitly recorded) or be a separate implementation.
- **Independence is NOT established by the existing record:** the "independent recomputation" is same-code-two-backends. If the forward run needs a genuinely independent CPU reference (for the no-inheritance and independent-reproduction rules), a separate implementation (or an independent analytic/reference calculation) must be produced — the current record does not provide one.
- **Host-side energy measurement is a design fact to record, not a defect:** the GPU computes the dynamics; the host measures the energy of the final state. Any forward claim must state where the energy is computed (host) versus where the dynamics run (GPU).

This examination is read-only and does not select a reference, authorize execution, or promote any status.

---

## Related Artifacts

- `cpd_d273_backend_examination_2026-12-11.md` — prior read-only examination (probes are harnesses; authority is SplitOperatorSolver; config pinned; recomputation is same-code).
- `cpd_d273_forward_run_pregistration_2026-12-11.md` — pre-registration (§3b.2 treatment decision).
- `cpd_independent_recomputation.py` — the same-code-two-backends recomputation (not an independent implementation).
- `cpd_d273_energy_reconciliation.md` — frozen historical record.
