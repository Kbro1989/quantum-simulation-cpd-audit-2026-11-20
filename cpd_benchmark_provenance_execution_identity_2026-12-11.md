# Benchmark Provenance and Execution Identity — G9-L Investigation

**Date:** 2026-12-11
**Status:** Read-only investigation. No classifications of R1/R2 as authoritative. R2 is not promoted because its artifacts are internally consistent; that is necessary, not sufficient.
**Scope:** What historical evidence survives for the G9-L benchmark populations (R1 = report `results_g9l_report.md`; R2 = `g9l/g9l_results.json` + `g9l/g9l_raw_timing.jsonl`), and what execution-identity structure should govern future benchmark records.

---

## 1. Adopted identifier structure (permanent, forward-looking)

The proposed structure is adopted as the record schema for benchmark provenance:

```
experiment_id
  ├── execution_id
  │     ├── source_commit
  │     ├── environment_fingerprint
  │     ├── input_fingerprint
  │     └── execution_status
  │
  └── measurement_populations
        ├── population_id
        ├── measurement_scope
        ├── raw_observations
        ├── aggregation_method
        └── report_references
```

Field requirements for a future benchmark record:

| Field | Meaning | Required? |
|-------|---------|-----------|
| `experiment_id` | Stable identifier for the experiment (not the run) | Yes |
| `execution_id` | Identifier for one execution of that experiment | Yes |
| `source_commit` | Commit (or explicit "uncommitted/inline") that produced the execution | Yes |
| `environment_fingerprint` | Device, runtime, versions, clocks relevant to timing | Yes for timing claims |
| `input_fingerprint` | Hash of the workload/code inputs that were timed | Yes for timing claims |
| `execution_status` | completed / partial / failed / unavailable | Yes |
| `population_id` | Identifier for one measurement population within an execution | Yes |
| `measurement_scope` | kernel-only / transfer-only / end-to-end / single / distribution | Yes |
| `raw_observations` | Per-sample or per-block data, not just aggregates | Yes for independent recalculation |
| `aggregation_method` | How aggregates (mean/median/CV/CI) were computed, and over what unit | Yes |
| `report_references` | Which report(s) cite this population | Yes (traceability) |

**Rule:** a report is never the identity of a measurement. A report references a population; the population references raw observations and an execution. Missing fields are recorded as absent, not inferred.

---

## 2. What survives for G9-L (evidence inventory)

### 2.1 Commit ancestry

- `6a243ad` — "Add benchmark suite and testbench for remediation test targets" — parent `8d6a865` ("Add upstream QuantumLab codebase as reference"). The g9l script, results JSON, raw JSONL, and the report were all added in this one commit. There is no commit that separates R1 (report) from R2 (artifacts).
- Pickaxe (`git log -S`) shows the R1 signature values (5.58, 0.1595, 0.001977, 89.12) first appear in `9530709` ("Day 9: Final audit artifacts - benchmark reports…") and are present in `6a243ad`. So the report content predates the benchmark-suite commit that also carries the R2 artifacts.
- Working tree is clean for `benchmarks/g9l_measurement.py`, `benchmarks/g9l/`, and `benchmarks/results_g9l_report.md` — no post-commit edits.

### 2.2 The G9-O audit record (2026-11-25) — the surviving execution metadata

`benchmarks/results_g9o_audit_report.md` documents the G9-L session with hashes and mtimes (of the production-repo paths):

| Artifact | Size (g9o) | SHA-256[:16] (g9o) | mtime (g9o) |
|----------|-----------:|--------------------|-------------|
| `g9l_raw_timing.jsonl` | 872 B | `b238eebc36699a4c` | 2026-11-25T20:48:30Z |
| `g9l_results.json` | 3,424 B | `21b589ca9194f3e7` | 2026-11-25T20:48:30Z |
| `results_g9l_report.md` | 5,287 B | `d6469c320a019eb2` | 2026-11-25T20:49:31Z |

It also records: `g9l_measurement.py` (11,055 B) **"was executed inline during the G9-L session"** and a copy existed on disk but **"was not part of the git commit history for the G9-L artifacts"** at that time. The results artifacts were "preserved and hash-verified."

### 2.3 Audit-repo copies do not match the g9o hashes

The audit-repo copies differ in size and SHA-256 from the g9o-reported (production-repo) hashes:

| Artifact | Audit size | Audit SHA[:16] | g9o size | g9o SHA[:16] | Match |
|----------|-----------:|----------------|---------:|--------------|:-----:|
| `g9l_raw_timing.jsonl` | 868 B | `e6dc44359a9f041c` | 872 B | `b238eebc36699a4c` | No |
| `g9l_results.json` | 3,452 B | `2645d97ce5cf3607` | 3,424 B | `21b589ca9194f3e7` | No |
| `results_g9l_report.md` | 5,427 B | `8a28d7a22806b9a8` | 5,287 B | `d6469c320a019eb2` | No |

So the audit-repo G9-L files are **different revisions** from the ones the G9-O audit hashed. The audit cannot claim they are the same artifacts; any audit claim must state which revision it examined.

### 2.4 The raw JSONL is anonymous

`g9l_raw_timing.jsonl` records: `{N, samples[20], mean, stdev, cv, median}` per line. It contains **no timestamp, no execution_id, no script hash, no environment fingerprint, no input fingerprint**. The embedded mean/stdev/cv/median are recomputed from `samples` (verified exact). The data is internally consistent but carries no execution identity of its own.

### 2.5 R1 exists only as reported values

- R1's L2 means (0.001977/0.012658/0.047686) and L7 speedups (5.58/9.16/7.50) appear in `results_g9l_report.md` and are cited by the later `results_g9o_audit_report.md` ("GPU speedup at N=32: 5.58× (CPU 0.0534s vs GPU 0.0096s)"). 
- No raw artifact for R1 exists: the JSONL contains kernel samples consistent with R2 (0.005019/0.173909/0.572924), not R1. The "0.1595" string inside the JSONL is a single N=64 kernel sample (0.159547), not the report's L3 E2E value — a numeric coincidence, not provenance.
- R1 is therefore **not recoverable from currently identified artifacts**. Per the investigation rule, this is recorded as an evidence gap, not reconstructed from reported averages.

### 2.6 Script execution form

The G9-O record states the script was executed inline and only later committed. The committed `g9l_measurement.py` (11,049 chars in the audit repo) cannot be assumed identical to the inline-executed version. Whether the committed script produced the committed artifacts is **not established**.

---

## 3. Evidence-gap register (remaining uncertainty, updated)

| Question | Disposition |
|----------|-------------|
| Which run produced the report? | R1 (report values match R1; no raw artifact) |
| Which run produced committed artifacts? | R2 (JSON+JSONL, internally consistent) |
| Which run reflects committed code? | **Not established** — script executed inline per G9-O; committed script copy may differ |
| Was warm-up performed? | No warm-up in the committed script (L2 = 20 back-to-back kernel calls; L7 = single E2E runs) |
| Can historical execution order be recovered? | **Not established** — no transcript, log, or timestamp in the data; only G9-O mtimes (2026-11-25T20:48–20:49Z) |
| Can R1 be independently reconstructed? | **No** — no raw R1 artifact; recorded as an evidence gap, not reconstructed from averages |
| Do audit-repo g9l files equal production-repo files hashed by G9-O? | **No** — sizes and SHA-256 differ; audit copies are different revisions |

---

## 4. What this establishes

1. **R1 and R2 are different executions**, not interpretations of the same raw data (R1: report only; R2: JSON+JSONL).
2. **L2 (kernel-only) and L7 (end-to-end) are different measurement instruments**, by construction in `g9l_measurement.py`.
3. **R2's JSON and JSONL agree exactly**, but the accompanying report describes R1 — the committed report is not a faithful interpretation of the committed measurement artifacts.
4. **The audit-repo copies are different revisions** from the production-repo artifacts hashed by G9-O; identity across repos is not established.
5. **R1 is not recoverable** from identified artifacts — an evidence gap, preserved rather than fabricated.

None of this establishes fabrication or solver error. It establishes that the G9-L provenance is insufficient to attribute either run to a committed execution, and that the report/artifact split is a real evidence-chain defect.

---

## 5. Forward requirement

Benchmark records must carry the §1 identifier structure before a timing claim is treated as established. Until then, the G9-L case stands as the worked example of why: internal consistency (R2) and report presence (R1) are each insufficient without execution identity, environment fingerprint, input fingerprint, and raw observations per population.

**Next action (when authorized):** a dedicated benchmark provenance & execution identity sweep across the other G9 families (G9-I/G9-K/G9-M/G9-N), applying the same inventory (commit ancestry, surviving hashes/mtimes, JSONL structure, script execution form, cross-repo SHA match) — not another performance run.

---

## Related Artifacts

- `cpd_priority2_reconstruction_2026-12-11.md` — the A/B/C reconstruction, F-002 deep, Population A recalculation.
- `benchmarks/results_g9o_audit_report.md` — surviving hashes/mtimes and the "executed inline" record.
- `benchmarks/g9l/g9l_results.json`, `benchmarks/g9l/g9l_raw_timing.jsonl` — R2 artifacts.
- `benchmarks/results_g9l_report.md` — R1 report.
- `6a243ad`, `9530709` — the commits carrying the values.
