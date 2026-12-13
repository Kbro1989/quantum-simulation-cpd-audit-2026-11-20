# Performance Investigation — Status & Continuation Plan

Date: 2026-12-12 (UTC)
Scope: QuantumLab split-operator 1D (D27.3 pinned config), GPU (CuPy/RTX A1000 6GB),
       residency vs transfer-every-step. Diagnostic only — production solver untouched.

This document records the established evidence chain and the ordered continuation.
It is additive: every diagnostic retains its own execution history and provenance.

## Established results

Area | Status | Consequence
Numerical equivalence across cadence | PASS | Residency/cadence does not change the trajectory (every checkpoint == transfer-every-step reference A, 0.0 delta)
Final energy equivalence | PASS | D27.3 agreement retained (1.11e-15)
Synchronization methodology | PASS | v4 corrects the earlier timing defect (final sync before t1 in every timed region)
Cadence timing curve | BLOCKED | GPU contention prevents a clean curve / frequency selection
Production residency change | Not authorized | Diagnostic evidence remains separate from production
Long-run residency stability | PASS (2000/5000 steps) | B vs A = 0.0 at shared checkpoints/finals; B25 vs B200 = 0.0 at 25 ckpts (5000); energy drift ~1e-6; norm 1.0
Memory lifecycle | PASS (H=400) | peak identical 992.50 MiB across A/B25/B200 (delta 0.00 MiB); transfers A=800 → B25=18 → B200=4; cleanup returns pool to ~0.01 MiB (no retained state)
Performance attribution | PASS (R=10 reps) | advance medians: A=2.62, B25=1.95, B200=2.79 ms; download medians: A=0.75, B25=0.64, B200=1.34 ms; host_step median 0 (sub-ms) with contention spikes; energy matches 10/10 all modes; GPU context captured

## The three quantities (must not be combined into one number)

1. Host-observed latency — time experienced by the application (includes sync waits).
2. Device execution time — time spent executing GPU work (CUDA events / device-side).
3. End-to-end latency — transfers + synchronization + computation + observable extraction.

Combining them hides the bottleneck. Attribution (item 3) must separate these.

## Why cadence timing is BLOCKED (measured, not assumed)

- nvidia-smi: 100% GPU utilization; clocks.sm 1200 MHz vs max 2100 MHz (~43% throttled);
  rs2client.exe (PID 12956) holding the GPU; 1727 MiB used.
- Kernel compute drifted 87 → 168 → 244 → 334 ms across v1–v4; per-transfer costs
  moved 0.11 → 2.0 ms. Cadence totals non-monotonic; fitted slopes ~15–18x the measured
  download cost (noise, not physics).
- v1–v3 kernel regions lacked a final sync (measured enqueue/backpressure, contaminated
  the next measurement → impossible negative overheads). v4 adds the final sync; the
  methodology is correct, but the environment is not clean for a median curve.
- A quiet GPU is a condition for measuring uncontended performance, NOT a requirement for
  studying real-world performance. Both controlled and contended conditions should
  eventually be characterized. No fabricated GPU-idle assumption.

## Continuation order (as recommended)

1. Long-run residency stability — numerical equivalence over extended execution (in progress).
2. Memory lifecycle — allocations, retained device memory, transfers, cleanup.
3. Performance attribution — separate host overhead, transfer latency, sync waits, device execution.
4. Cadence timing — repeat v4 under a characterized, sufficiently quiet GPU state.
5. CPU comparison — equivalent numerical work, precision, measurement boundaries.
6. Production acceptance — only after preceding evidence supports it.

## Constraints

- No fabricated GPU-idle assumption; no synthetic timing data; no production optimization
  justified by a contaminated benchmark.
- Additive work; each diagnostic keeps its own execution history and provenance.
- Production solver and the 215131 run remain untouched.

## Key artifacts

- Authoritative run: HWTEL-20261212-215131-21c43a80 / PERFATT-20261212-215131-df0e48e6,
  provenance_all.py SHA-256 44ed449f7314cb5684f8f41d224c365a9c35cf5988c65b8b1e45eb4d3d3d577a.
- Diagnostics (forward/perf_attribution/diagnostics/):
  - diagnose_cuda_host_inversion.py (+ json/log) — H1 confirmed, H2 refuted, transfer dominance.
  - diagnose_transfer_overhead.py — A/B/C transfer isolation; all final & checkpoint energies identical (0.0).
  - diagnose_checkpoint_cadence.py (v1), _timed.py (v2), _trimmed.py (v3), _final.py (v4) — cadence;
    correctness PASS all K; timing BLOCKED by contention. v4 = synchronized timing.
  - diagnose_longrun_residency_stability.py — 2000/5000-step equivalence + conservation (item 1).
  - diagnose_memory_lifecycle.py — peak/retained/cleanup + transfer counts (item 2).
  - diagnose_performance_attribution.py — host/device/transfer/sync decomposition R=10 (item 3).
- v4 sync fix retained in diagnose_checkpoint_cadence_final.py.

## Next

Items 1 (long-run stability), 2 (memory lifecycle), and 3 (performance attribution) PASS.
Next: item 4 cadence timing (repeat v4 under characterized quiet/contended GPU states).
Items 5–6 (CPU comparison, production acceptance) remain separate.