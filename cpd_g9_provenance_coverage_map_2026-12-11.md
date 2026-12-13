# G9 Benchmark Family — Provenance Coverage Map

**Date:** 2026-12-11
**Status:** Read-only sweep of G9-I/K/L/M/N (G9-O is the audit report that hashed them). No performance runs, no retrospective repairs, no population merging.
**Purpose:** Which historical experiments have recoverable execution identities, and which have permanent evidence gaps — across the whole G9 family, not just G9-L.

---

> ## FROZEN HISTORICAL BOUNDARY (2026-12-11)
> This coverage map is the frozen historical boundary for the G9 family. It is a record of what was examined and what survives — not a repair. Historical results remain historical. No unsupported historical claim is to be rehabilitated by retroactive editing of this map; any correction is appended and linked, never substituted. Forward work proceeds on the clean-execution baseline (§6.5) without rehabilitating G9.

---

## 1. Classification scheme (adopted — the three-way rule)

Every claim is labeled with exactly one of three independent statuses. **No classification implies another.**

| Status | Meaning | What it does NOT establish |
|--------|---------|---------------------------|
| **Historically executed** | There is evidence an execution occurred (mtime, transcript, log, commit-time artifact) | Not that the artifact is the one produced, nor that it was reproduced |
| **Artifact verified** | The artifact's content is internally consistent and/or its hash matches a recorded hash | Not that the producing execution is identified, nor that anyone reproduced it |
| **Independently reproduced** | A separate party/run recomputed the result from raw observations and matched | Not that the original execution identity is known |

A dataset can be artifact-verified and numerically consistent while the execution identity is absent (G9-L R2). A report can be historically present while its numbers are not backed by raw data (G9-L R1). Reproduction is the strongest status and is currently absent across the family.

---

## 2. Current audit-repo hashes (the revision actually examined)

| Artifact | SHA-256[:16] | Size |
|----------|--------------|-----:|
| `results_g9i_32_64_96.json` | `24cd51411d6440af` | 2,438 B |
| `results_g9k_reconciliation.md` | `88e8c38750f427cd` | 4,069 B |
| `results_g9l_report.md` | `8a28d7a22806b9a8` | 5,427 B |
| `results_g9m_audit_report.md` | `3071582613ead5d6` | 6,587 B |
| `results_g9n_audit_report.md` | `a3319134d0948385` | 9,697 B |
| `results_g9o_audit_report.md` | `a4f628293f82bf40` | 13,288 B |
| `g9l/g9l_raw_timing.jsonl` | `e6dc44359a9f041c` | 868 B |
| `g9l/g9l_results.json` | `2645d97ce5cf3607` | 3,452 B |
| `g9l_measurement.py` | `1b78819982251f9e` | 11,333 B |

---

## 3. Per-family sweep (six examinations each)

### G9-I — `results_g9i_32_64_96.json`

| Examination | Result |
|-------------|--------|
| Commit ancestry | Added in the remediation benchmark commit line (`44f30e3` per G9-K's git-provenance note); no separating commit for the measurement itself |
| Cross-repo SHA | **MATCHES G9-O exactly** (`24cd5141…`, 2,438 B). Only G9 artifact byte-identical to the production hash G9-O recorded |
| Raw observation structure | It is itself the results artifact (N=64 `gpu_time_mean` 5.665 s, std 5.5787, CV 98.5%, 2 samples). No separate per-sample raw located |
| Script execution form | No committed measurement script in the audit repo; referenced as "artifact + live measurement" (G9-K). Measurement itself not attested |
| Historical timestamps | mtime recorded by G9-O: 2026-11-25T12:31:36Z |
| Execution identity recoverability | **Weak / permanent gap candidate** — cold-start value (2 samples, includes warm-up/first-call), no per-sample raw, no script, no environment fingerprint |

**Classification:** artifact verified (SHA matches G9-O); numerically it is a cold-start outlier, not steady-state (G9-O §2.2). Historically executed: not independently established. Independently reproduced: no.

**Role:** G9-I is the cold-start reference that G9-L's steady-state (warm-up, 20 samples) supersedes. Its N=64 5.665 s is not a steady-state measurement and must not be compared as one.

### G9-K — `results_g9k_reconciliation.md`

| Examination | Result |
|-------------|--------|
| Commit ancestry | Reconciliation, not a primary measurement; git provenance cited as `44f30e30654c064b75f760833741ab55b392ff20` (remediation/2026-11-20), dirty state (22 uncommitted files) |
| Cross-repo SHA | Differs (audit `88e8c387…`/4,069 B vs G9-O `8f5e2256…`/3,971 B) — different revision |
| Raw observation structure | A reconciliation report; evidence source = G9-I artifact + a live re-measurement (20 samples at N=64). The live re-measurement has no committed script or hash |
| Script execution form | "Live measurement" — no script artifact for the re-measurement |
| Historical timestamps | No timestamps in the document itself; parent G9-O context 2026-11-25 |
| Execution identity recoverability | **Gap** — the re-measurement is unattested (no script, no hash, no environment record) |

**Classification:** reconciliation/report; the live re-measurement is historically present but not artifact-verified as to execution, and not reproduced. Its "speedups verified against raw means ✅" refers to the G9-I artifact plus its own re-measurement, both unattested at execution level.

### G9-L — `results_g9l_report.md` + `g9l/g9l_results.json` + `g9l/g9l_raw_timing.jsonl`

| Examination | Result |
|-------------|--------|
| Commit ancestry | All four files in `6a243ad` (parent `8d6a865`); report values first appear in `9530709`. No commit separates R1 (report) from R2 (artifacts) |
| Cross-repo SHA | **Differs for all three.** Report: audit `8a28d7a2…` vs G9-O/M/N `d6469c32…`. JSONL: audit `e6dc4435…` vs G9-O `b238eebc…` vs G9-M/N `85dc9dcffd…`. JSON: audit `2645d97c…` vs G9-O `21b589ca…` vs G9-M/N `d8fd6528…` |
| Raw observation structure | R2 JSONL: `{N, samples[20], mean, stdev, cv, median}`, anonymous (no timestamp/exec id/env/input fingerprint). R1: no raw |
| Script execution form | `g9l_measurement.py` "executed inline" per G9-O; committed copy (`1b788199…`/11,333 B) not provably identical to the executed version (G9-O recorded 11,055 B) |
| Historical timestamps | Only G9-O mtimes (2026-11-25T20:48:30Z for artifacts, 20:49:31Z for report); no timestamps inside the data |
| Execution identity recoverability | **Permanent gap for R1** (no raw, unattested); **identity absent for R2** (internally consistent but anonymous) |

**Classification:** R2 artifact verified (stats recompute exactly) but execution identity absent; R1 historically present (report + G9-O citation) with no raw. Independently reproduced: no.

**Hash-identity tangle (G9-L):** the JSONL and results JSON each circulate three different SHA-256 values across G9-O / G9-M+N / current audit, and the report hash `d6469c32…` is consistent across G9-O/M/N but the audit copy is `8a28d7a2…`. No single revision is anchored across all reports and the audit tree.

### G9-M — `results_g9m_audit_report.md`

| Examination | Result |
|-------------|--------|
| Commit ancestry | Audit report; content cites G9-L hashes but on a revision (`85dc9dcffd…`/`d8fd6528…`) that is neither the audit current (`e6dc4435…`/`2645d97c…`) nor G9-O's (`b238eebc…`/`21b589ca…`) |
| Cross-repo SHA | Differs (audit `30715826…`/6,587 B vs G9-O `cad67e65…`/6,458 B) — the report itself is a different revision |
| Raw observation structure | It recomputed G9-L stats from a JSONL revision and found them consistent — but that revision is not the audit current file |
| Script execution form | Notes `g9l_measurement.py` "executed inline, not present on disk" |
| Historical timestamps | No timestamps in the document |
| Execution identity recoverability | **Gap** — the report is a revision-different audit whose hash basis is a third revision of the data |

**Classification:** audit/report; numerically consistent against a third revision, but that revision is not the current artifact and the execution is unattested.

### G9-N — `results_g9n_audit_report.md`

| Examination | Result |
|-------------|--------|
| Commit ancestry | Audit report; same hash basis as G9-M (`85dc9dcffd…`/`d8fd6528…`/`d6469c32…`) |
| Cross-repo SHA | Differs (audit `a3319134…`/9,697 B vs G9-O `781a604d…`/9,515 B) |
| Raw observation structure | No new raw measurements; it records idle `nvidia-smi` telemetry and defers kernel profiling (N2 NOT AVAILABLE). It cites the G9-L raw JSONL as preserved/hashed (on the 85dc9dcffd revision) |
| Script execution form | No new script; profiling deferred (no profiler tools installed) |
| Historical timestamps | No timestamps in the document |
| Execution identity recoverability | **Gap** for its own claims; its telemetry is idle-state, not runtime, and its hash basis is the third revision |

**Classification:** audit/report; N1 PARTIAL (idle telemetry only), N2 NOT AVAILABLE. "Benchmark provenance VERIFIED" in its status table refers to the G9-L chain as it saw it (third revision), not to execution identity of the measurements.

### G9-O — `results_g9o_audit_report.md` (the auditor)

| Examination | Result |
|-------------|--------|
| Commit ancestry | The report that hashed G9-I…G9-N (production-repo paths) |
| Cross-repo SHA | Its hashes are the production reference; the audit repo matches only G9-I (`24cd5141…`). G9-K/L/M/N differ |
| Raw observation structure | None for itself; it documents G9-L's structure and the G9-I/G9-L cold-vs-steady difference |
| Script execution form | Records `g9l_measurement.py` as inline-executed, 11,055 B, "not part of the git commit history for the G9-L artifacts" |
| Historical timestamps | Its own mtimes: G9-I 12:31:36Z, G9-K 20:49:05Z, G9-L report 20:49:31Z, G9-M 20:55:27Z, G9-N 21:06:51Z, G9-L raw/results 20:48:30Z |
| Execution identity recoverability | **Not established** — it hashed production artifacts but did not detect the R1/R2 split or the audit-repo revisions; it reconciled G9-I vs "G9-L" using R1 report values (0.012658, 0.1595, 5.58/9.16/7.50), not the R2 JSONL values |

**Additional finding — G9-O report/artifact conflation:** G9-O §2.1–2.2 describes "G9-L (20 samples)" N=64 as 0.012658 s (CV 7.28%) — the R1 report value — while the committed R2 JSONL has N=64 mean 0.173909 (CV 19.39%). G9-O reconciled against the report, not the raw. Its O2 "timing-scope reconciliation ✅ PASS" therefore did not compare the report to the JSONL it had hashed.

---

## 4. Hash-identity tangle (G9-L artifacts)

| Artifact | G9-O (production) | G9-M / G9-N | Current audit |
|----------|-------------------|-------------|--------------|
| `g9l_raw_timing.jsonl` | `b238eebc…` | `85dc9dcffd…` | `e6dc4435…` |
| `g9l_results.json` | `21b589ca…` | `d8fd6528…` | `2645d97c…` |
| `results_g9l_report.md` | `d6469c32…` | `d6469c32…` | `8a28d7a2…` |

Three revisions of the JSON/JSONL; the report hash is stable across the three audit reports but the audit copy is a fourth. **No revision is common to all consumers.** Only `results_g9i_32_64_96.json` (`24cd5141…`) is byte-identical across the audit repo and G9-O's hashes.

---

## 5. Coverage summary — recoverable execution identity vs permanent evidence gap

**Recoverable execution identity (partially):**
- G9-I: artifact anchored (SHA matches G9-O); mtime known. Execution itself unattested (cold-start, 2 samples, no script).

**Permanent evidence gaps (execution identity not recoverable from identified artifacts):**
- G9-L R1: no raw observations; report-only.
- G9-L R2: internally consistent but anonymous (no timestamp/exec id/env/input fingerprint in the data).
- G9-L script: inline-executed; committed copy not provably identical.
- G9-K re-measurement: live but unattested (no script/hash/environment).
- G9-M / G9-N: their hash basis (third revision) is not the current artifact; execution unattested.
- Cross-repo: 6 of 7 G9 artifacts differ in size/SHA from G9-O's production hashes; only G9-I matches.

**Independently reproduced:** none across the family. Every status above is "historically executed" or "artifact verified" at best, with execution identity absent for the timing claims.

---

## 6. Permanent findings (preserved)

1. **G9-L has an unrecoverable historical execution gap.** R1 = reported measurements, no surviving raw; R2 = surviving raw, internally consistent, execution identity absent; G9-O = historical hashes, but of different revisions from the audit copies. Neither population can silently substitute for the other.

2. **Provenance and numerical consistency are independent.** R2's statistics reproduce exactly from its raw samples, yet that does not establish which script produced them, which source revision ran, which environment was active, or when. A mathematically consistent dataset can have incomplete experimental provenance.

3. **The next sweep tests the entire family.** The G9-I/K/M/N sweep (this document) applies the six audit dimensions: commit ancestry, cross-repository SHA comparison, raw observation structure, script execution form, historical timestamps, execution-identity recoverability. Historical execution, artifact verification, and independent reproduction are distinct and never let one imply another.

4. **G9-O itself exhibits the report/artifact conflation** it was meant to audit: it reconciled G9-I vs "G9-L" using R1 report values, not the R2 JSONL it had hashed.

---

## 6. Permanent findings (preserved — five working conclusions)

1. **The G9 family cannot support a unified performance claim.** Per family: G9-I SHA-anchored artifact but execution identity unproven; G9-K reported remeasurement but measurement provenance unproven; G9-L multiple artifact revisions but R1/R2 execution identity unproven; G9-M third-revision hash basis but source lineage unproven; G9-N third-revision hash basis but source lineage and telemetry completeness unproven; G9-O audit artifacts and hashes but correct report-to-raw reconciliation unproven.

2. **G9-O is itself part of the discrepancy.** The audit meant to establish G9-I/G9-L consistency used R1 report values while hashing R2 artifacts; its O2 PASS cannot establish report-to-raw agreement. This must remain visible in any publication or external presentation.

3. **Three evidence states must remain separate — passing one does not establish the others:**
   - **Artifact integrity:** does the surviving file match its recorded hash?
   - **Execution integrity:** can we establish which code, environment and inputs produced it?
   - **Measurement validity:** do the raw observations actually support the reported conclusion?

4. **The next research milestone is forward-looking:** establish a clean execution baseline under the new evidence contract rather than reconstruct executions whose identity was never captured. The contract: unique execution IDs; source commit and script hashes; environment and hardware fingerprints; input fingerprints; raw observations preserved at acquisition; separate kernel/transfer/end-to-end populations; reproducible aggregation; independent reproduction recorded separately. Historical results remain historical; new measurements become independently identifiable.

5. **Larger significance:** the Research Atlas audits both the computational discoveries and the machinery used to establish them. A mathematical result can survive while its benchmark evidence fails; a visualization can be bit-identical while its physical interpretation remains unvalidated; a test suite can pass while its acceptance evaluator has a coverage regression. These are reasons to classify correctly, not to discard. The G9 coverage map is the frozen historical boundary; the next research family proceeds without rehabilitating unsupported historical claims. The objective is not to make the research look complete but to make the surviving work increasingly difficult to misrepresent, misunderstand, or independently disprove.

### 6.5 Clean-execution baseline contract (forward-looking)

Required fields for any new timing measurement, so execution identity is captured at acquisition:

```
execution_id
  ├── source_commit
  ├── script_sha256
  ├── environment_fingerprint   (device, runtime, versions, clocks)
  ├── hardware_fingerprint      (device identity, compute capability, memory)
  ├── input_fingerprint         (workload/code inputs timed)
  ├── execution_status
  └── measurement_populations[]
        ├── population_id
        ├── measurement_scope   (kernel / transfer / end-to-end / single / distribution)
        ├── raw_observations    (preserved at acquisition, not derived later)
        ├── aggregation_method  (reproducible; unit stated)
        └── independent_reproduction (recorded separately, if performed)
```

Historical artifacts are not retrofitted with this schema; the contract governs new measurements only.

---

## 7. Next action

When authorized: apply the same six examinations to any further benchmark families, and use the §1 scheme to label each. The coverage map is the deliverable; no performance runs, no retrospective repairs, no population merging.
