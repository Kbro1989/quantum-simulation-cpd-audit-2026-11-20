# Reproduction Amendment Addendum

**Document:** reproduction_amendment_addendum.md
**Date:** 2026-12-09
**Status:** ADDITIVE (records classification changes; does not rewrite Deliverables A–H)

---

## 1. Purpose

This addendum records classification changes resulting from the independent reproduction
experiment (see `recovered_producer_reproduction_report.md`). It does NOT modify or rewrite
Deliverables A–H. It is additive: the original classifications stand as originally recorded,
and this document states the revised classification for each affected domain with its basis.

---

## 2. Classification changes (additive)

| Evidence domain | Original classification | Revised classification | Basis |
|----------------|------------------------|------------------------|------|
| Phase 3.7 single-step | DOCUMENTED | **REPRODUCED** | 7/7 stage SHA-256 fingerprints match on re-execution from 44f30e3 source |
| Phase 3.7 multi-step | DOCUMENTED | **REPRODUCED** | 11 norms_per_step values + max_norm_deviation + conservation string match |
| Benchmark numerical correctness, N=32 | REPORTED | **REPRODUCED** | relative_error 1.091234904559117e-14 exact match (15 sig digits) |
| Benchmark numerical correctness, N=64 | REPORTED | **REPRODUCED** | relative_error 1.179340399657869e-14 exact match (15 sig digits) |
| Producer identity, 44f30e3 | Uncertain | **REPRODUCED for tested outputs** | Both 44f30e3 and 8d6a865 reproduce tested numerical outputs |
| Producer identity, 8d6a865 | Uncertain | **REPRODUCED for tested outputs** | Same; both numerically identical for tested configs |
| Benchmark CPU/GPU timing | REPORTED | **NOT REPRODUCED** | Speedup 5.29->0.78/0.46 (N=32), 1.01->6.89/8.69 (N=64); N=32/N=64 inverted |
| Historical 5.29x speedup | REPORTED | **NOT INDEPENDENTLY REPRODUCIBLE** | No committed source version reproduces the timing |
| Complete GPU execution provenance | PARTIAL | **Still not established** | Numerical reproduction does not establish sync/readback/device-attribution chain |

---

## 3. Corrections to interpretation (do NOT promote to findings)

- **git_dirty causal hypothesis is NOT established.** The benchmark metadata records
  `git_dirty=True`, which establishes only that the recorded working tree contained uncommitted
  modifications. It does NOT establish which files were modified, whether the solver implementation
  changed, whether benchmark methodology changed, whether GPU synchronization/warmup behavior
  changed, or whether those modifications caused the timing discrepancy. This is a provenance gap,
  not proof of cause. The hypothesis must not be promoted to a finding.

- **Numerical equivalence does not establish hardware execution provenance.** Reproducing
  relative_error and fingerprints confirms numerical agreement. It does not independently establish
  GPU kernel completion, synchronization, readback, or device attribution.

---

## 4. Relationship to Deliverables A–H

Deliverables A–H (produced in-session, chat-only, never committed to the repo) are preserved as
originally produced. This addendum does not modify them. The ninth deliverable
(`recovered_producer_reproduction_report.md`) is additive and supersedes nothing.

---

## 5. Governance record

- Recovered source placed in temp scratch outside the canonical repo:
  `C:\Users\krist\AppData\Local\hermes\cache\scratch\repro_audit`
- Canonical repo: HEAD `06a4cac1ddfc3de0e353601d82eb5486b6899b70`, 946 tracked files,
  pre-existing `DU LICENSE` unchanged. No source restored into canonical tree.
- Execution was a new experiment beyond the original read-only audit, authorized by the user's
  latest direction. The original read-only scope did NOT cover execution.
- Reading Git objects = forensic inspection (permitted). Extracting to temp = recovery (new,
  authorized). Executing = new experiment (new, authorized). Restoring into canonical repo =
  remediation (NOT performed; requires separate authorization).
