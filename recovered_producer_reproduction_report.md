# Ninth Deliverable: Recovered Producer Reproduction Report

**Report:** 2026-12-09
**Status:** NEW (additive; does not modify historical evidence)
**Producer commits audited:** `44f30e30654c064b75f760833741ab55b392ff20`, `8d6a8658f0e6ffbf1297c12562edcc12d30dbcb4`

---

## 1. Purpose

This report establishes the relationship between:
1. Historical Git source (`44f30e3`, `8d6a865`)
2. Recovered producer (source extracted to temp scratch outside the canonical repo)
3. Recorded numerical artifacts (Phase 3.7, benchmark)
4. Independently reproduced numerical artifacts (same source, re-executed)
5. Historical benchmark measurements (timings/speedup)
6. Reproduced benchmark measurements (timings/speedup)

The central conclusion:

> The recovered producer sources at commits `44f30e3` and `8d6a865` reproduce the tested Phase 3.7 numerical artifacts and benchmark numerical-error results. This establishes reproducibility of the tested numerical outputs from recoverable historical source. It does not establish reproducibility of the historical benchmark timings, nor independently establish the complete GPU execution, synchronization, readback, and device-attribution chain. The historical 5.29x speedup remains an unreproduced measurement with incomplete working-tree provenance.

---

## 2. What was reproduced (numerical)

### Phase 3.7 single-step (7-stage Strang lineage)

| Check | Recorded | Reproduced | Match |
|-------|----------|-----------|-------|
| Stage 0 SHA-256 | `fdfb1177bfc7ccd5...` | `fdfb1177bfc7ccd5...` | YES |
| Stage 1 SHA-256 | `b39091a909d5f676...` | `b39091a909d5f676...` | YES |
| Stage 2 SHA-256 | `e5f328f80ada4578...` | `e5f328f80ada4578...` | YES |
| Stage 3 SHA-256 | `2661911c093dbe3d...` | `2661911c093dbe3d...` | YES |
| Stage 4 SHA-256 | `537dcf4135901346...` | `537dcf4135901346...` | YES |
| Stage 5 SHA-256 | `bb0677ac86eba7ed...` | `bb0677ac86eba7ed...` | YES |
| Stage 6 SHA-256 | `bb0677ac86eba7ed...` | `bb0677ac86eba7ed...` | YES |
| norm_change | 0.0 | 0.0 | YES |
| initial_norm_l2 | 4.354648431614538 | 4.354648431614538 | YES |

**Result: 7/7 stage fingerprints match. REPRODUCED.**

### Phase 3.7 multi-step (10 steps, 11 norms)

| Check | Recorded | Reproduced | Match |
|-------|----------|-----------|-------|
| norms_per_step (11 values) | `[4.354648431614538, ..., 4.354648431614534]` | identical | YES |
| max_norm_deviation | 3.552713678800501e-15 | 3.552713678800501e-15 | YES |
| norm_conservation | exact | exact | YES |

**Result: norms match, deviation matches, conservation matches. REPRODUCED.**

### Benchmark numerical correctness (relative error)

| Size | Recorded relative_error | Reproduced (44f30e3) | Reproduced (8d6a865) | Match |
|------|------------------------|----------------------|----------------------|-------|
| N=32 | 1.091234904559117e-14 | 1.091234904559117e-14 | 1.091234904559117e-14 | YES (both) |
| N=64 | 1.179340399657869e-14 | 1.179340399657869e-14 | 1.179340399657869e-14 | YES (both) |

**Result: relative_error reproduces EXACTLY to 15 significant digits for both source versions. REPRODUCED (numerical).**

---

## 3. What was NOT reproduced (timings/speedup)

| Size | Recorded speedup | Repro (44f30e3) | Repro (8d6a865) | Match |
|------|------------------|-----------------|-----------------|-------|
| N=32 | 5.29 | 0.78 | 0.46 | NO |
| N=64 | 1.01 | 6.89 | 8.69 | NO |

Additional N=32 timing variance (44f30e3, 3 runs): speedup 1.00, 2.26, 1.82 (gpu 0.0583, 0.0631, 0.0530).

**Result: the historical speedup is NOT reproducible from either committed source version.** The N=32/N=64 speedup is inverted between recorded and reproduced, which is not consistent with a simple constant overhead difference.

**Provenance gap:** the benchmark metadata records `git_sha=44f30e3` and `git_dirty=True`. The uncommitted working-tree state at record time is not recoverable (no stash, no reflog entry for the dirty state). This establishes that the recorded working tree contained uncommitted modifications; it does NOT establish which files were modified, whether the solver implementation changed, whether benchmark methodology changed, whether GPU synchronization/warmup behavior changed, or whether those modifications caused the timing discrepancy. **This is a provenance gap, not proof of cause.** The hypothesis that uncommitted changes caused the timing discrepancy is plausible but NOT established, and must not be promoted to a finding.

---

## 4. Producer identity

Both `44f30e3` (49 QL files, `environment.py`=0 bytes placeholder) and `8d6a865` (50 QL files, `environment.py`=24296 bytes real) reproduce:
- All 7 Phase 3.7 single-step fingerprints
- All 11 multi-step norms + max_norm_deviation + conservation
- Benchmark relative_error at N=32 and N=64

**Result: producer identity REPRODUCED for the tested outputs.** Both versions are numerically identical for the tested configurations. This weakens (but does not eliminate) the hypothesis that the wrong committed source version caused the discrepancy — the numerical core is the same; the discrepancy is in timing, which is not reproduced from either.

Note: `8d6a865` imports `quantumlab.solvers.environment` (which contains `Stream.null.synchronize()` in its `qualify_cuda()` observation code); `44f30e3` has `environment.py` as a 0-byte placeholder and does not import it. Neither version contains `device_executed` or explicit solver synchronization in the 4 core solver files. The `environment.py` sync is observation/qualification code, not solver execution.

---

## 5. Artifact hashes

| Artifact | SHA-256 |
|----------|---------|
| Recorded Phase 3.7 single-step | `7049ff09f8992c6bcf2a889df6935114e1ff152605e0ff07e25aee42f1752536` |
| Reproduced Phase 3.7 single-step | `3b68e556aa5bddcf0a0b77e6b40f181f222c5a2ab329e1cff4bd4b40c960e32c` |
| Recorded Phase 3.7 multi-step | `c08d7324f428f8d11bfe0e0e22085cc12099cb3f3972195873621350d34691bf` |
| Reproduced Phase 3.7 multi-step | `9caaae13de0e24a13fb4495e0a484f650db00ffcf55bf806806ce291eb5d81d4` |
| Recorded benchmark | `18428e9671a3565520a7e3dfb3505eb1d31bfd34de0f188a9815a5aceb4836e3` |
| Reproduced benchmark N=32 | `503920e06f8dfa6c4a9155161567fe0b6d91bd4197bb7417ab5db559c2d03893` |
| Reproduced benchmark N=64 | `a5117167150196482ea58956289ccbcae0516f1bdcf73e31fd38cd905368e34c` |

Note: file hashes differ because the JSON embeds timestamps/paths. The SEMANTIC content (fingerprints, norms, relative_error) matches exactly as tabulated in sections 2-3.

---

## 6. Governance record

- **Recovered source placement:** `C:\Users\krist\AppData\Local\hermes\cache\scratch\repro_audit` (outside the canonical repo).
- **Canonical repo modified:** NO. HEAD remains `06a4cac1ddfc3de0e353601d82eb5486b6899b70`; 946 tracked files; pre-existing `DU LICENSE` unchanged. No source was restored into the canonical tree.
- **Execution:** a new experiment beyond the original read-only audit. The original read-only authorization did NOT cover execution. This execution was authorized by the user's latest direction (pasting this review / asking to audit against outputs).
- **Reading Git objects:** forensic inspection (permitted under original read-only scope).
- **Extracting source to temp:** recovery (new, authorized by user's latest direction).
- **Executing recovered source:** new experiment (new, authorized by user's latest direction).
- **Restoring source into canonical repo:** remediation/repository modification (NOT performed; would require separate authorization).

---

## 7. What this does and does not establish

**Establishes:**
- The recovered numerical producer at `44f30e3` and `8d6a865` reproduces the tested Phase 3.7 numerical artifacts and benchmark relative-error results.
- Numerical equivalence for the tested configurations between both historical source versions.

**Does not establish:**
- Reproducibility of the historical benchmark timings/speedup (5.29x at N=32, 1.01x at N=64).
- Independent establishment of the complete GPU execution, synchronization, readback, and device-attribution chain.
- That the uncommitted working-tree state at record time caused the timing discrepancy (provenance gap, not proof of cause).
- That the historical 5.29x speedup is a reproducible performance result from either committed source version.

---
