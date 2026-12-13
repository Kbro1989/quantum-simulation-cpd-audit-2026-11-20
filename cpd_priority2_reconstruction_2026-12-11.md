# Priority 2 — Benchmark Claim Reconstruction (first pass, read-only)

**Date:** 2026-12-11
**Status:** Read-only reconstruction. No classifications changed. Original reported speedups preserved exactly as reported, even where recalculation differs.
**Scope:** The benchmark timing/speedup populations under `benchmarks/` (not the README, which contains none).

**Forensic assessment (three families, three evidence levels):**

| Family | Assessment | Evidence status |
|--------|-----------|-----------------|
| A — Crossover | Internally consistent | Raw-supported; recalculation demonstrated (E2E within 0.01–0.04; compute within 0.01–0.15 via per-block paired median) |
| B — CUDA Nov 20 | Incomplete | Summary-only; independent recalculation unavailable (no per-sample raw located) |
| C — G9-L | Contradictory | L2 report, raw JSONL and L7 use disagreeing measurements; report and artifacts are different runs committed together |

These establish different levels of evidentiary support. They do not establish fabrication or solver error.


---

## 1. Correction to the two-population framing

The two-speedup framing (3.2×/8.5×/9.4× vs 3.98×/7.51×/14.1×) understates the material. There are **three distinct measurement families**, and the third (g9l) is internally inconsistent across its own artifacts.

| Family | Reported headline | Where | Steps | Grids | Runs/blocks | Execution scope | Raw samples |
|--------|------------------|-------|-------|-------|-------------|-----------------|-------------|
| A — crossover (Experiment B) | 3.24× / 8.47× / 9.36× E2E (rounded 3.2/8.5/9.4) | `benchmarks/priority2/reports/crossover_report.md` | 10 | 32/64/96 | 30 paired blocks/grid (90 samples/backend) | CPU vs GPU compute vs GPU E2E (transfers+sync) | Yes — `raw_samples.jsonl` 270 lines (30×3 backends×3 grids) |
| B — cuda_2026-11-20 | 3.98× / 7.51× / 14.1× (plus 16.81/11.02/16.34 at N=128/160/192) | `benchmarks/results_2026-11-20_cuda.json` | 50 | 32…192 (6 grids) | 3 runs, 3 warmup steps | Single wall-clock CPU vs GPU (CuPy) | Summary-only in the JSON (mean/std); no per-sample file found for this family |
| C — g9l (2026-11-25) | L7: 2.24× / 0.96× / 1.71× | `benchmarks/results_g9l_report.md`, `benchmarks/g9l/g9l_results.json`, `benchmarks/g9l/g9l_raw_timing.jsonl` | 10 | 32/64/96 | 20 samples per N | L2 kernel-only; L3 E2E + transfer separated; L7 speedups | `g9l_raw_timing.jsonl` 3 lines × 20 samples |

---

## 2. Examination table, populated

| Examination | Population A (crossover) | Population B (cuda_2026-11-20) | Population C (g9l) |
|-------------|--------------------------|-------------------------------|---------------------|
| Original scripts | `run_experiment_b.py` (+ `p2_profiling_harness.py`) | script not located in this pass | `g9l_measurement.py` |
| Commits | not yet traced (read-only pass) | not yet traced | not yet traced |
| Raw observations | `raw_samples.jsonl` 270 lines | none in the JSON; summary only | `g9l_raw_timing.jsonl` 3×20 samples |
| Execution scope | CPU, GPU compute (CUDA events), GPU E2E | single CPU vs GPU wall clock | L2 kernel-only; L3 E2E + transfer-only; L7 speedups |
| Initialization | warm-up (per report) | 3 warmup steps, 3 runs | warm-up not found in `g9l_measurement.py` (open) |
| Hardware | RTX A1000 6GB, CuPy, CUDA events | RTX A1000 6GB, CUDA 13020 | RTX A1000 6GB, CC 8.6, 20 SMs (L5) |
| CPU baseline | independently measured, warm-up | cpu_time_mean/std (3 runs) | L6: same grid/potential/IC; numpy/scipy vs CuPy/FFT |
| Statistical method | 30 paired blocks, randomized order, bootstrap 95% CI (paired block unit) | mean ± std over 3 runs | mean/median/stdev/CV over 20 samples; L7 single cpu/gpu times |
| Recalculation | feasible from `raw_samples.jsonl` | only from reported means (no raw) | partially — raw exists, but report L2/L7 numbers do not match the raw file (see §3) |

---

## 3. Findings

### F-001 — Three families, not two

The 3.2/8.5/9.4 set (A) and 3.98/7.51/14.1 set (B) differ in steps (10 vs 50), grid count (3 vs 6), run structure (30 paired blocks vs 3 runs), and statistical method (paired bootstrap vs mean±std). The g9l family (C) is a third: kernel-only and E2E separated, 20 samples, 10 steps, with its own L7 speedup set (2.24/0.96/1.71). The families are not reconcilable by arithmetic alone; their protocols differ.

### F-002 — g9l internal inconsistency (the most significant P2 finding)

Within the g9l family, three different timing sets coexist:

- **Report L2 table** (`results_g9l_report.md` §2): N=32 mean 0.001977 (CV 1.45%), N=64 0.012658 (7.28%), N=96 0.047686 (2.11%) — 20 samples, described as stable.
- **`g9l_raw_timing.jsonl`**: N=32 mean 0.005019 (CV 48.37%), N=64 0.173909 (19.39%), N=96 0.572924 (8.41%) — same 20 samples per N, but means ~2.5–3× the report's L2 and much higher CV at N=32/64.
- **L7 speedups** (`g9l_results.json`): N=32 cpu 0.0471 / gpu 0.0210 (2.24×); N=64 cpu 0.1989 / gpu 0.2068 (0.96× — GPU slower); N=96 cpu 1.1885 / gpu 0.6962 (1.71×). These gpu times match neither the L2 table nor the raw_timing means.

The report also notes the earlier G9-K N=64 bimodal distribution (CV 73.8%) was attributed to a `num_runs=2` outlier. The current raw file shows N=32 CV 48.37% and N=64 CV 19.39% — high-variance, not the stable CV < 8% the L2 table claims.

**Interpretation:** the g9l report's "stable, CV < 8%" claim is not supported by its own raw timing file. The L2 table and the raw file appear to be different runs or different measurement scopes (kernel-only vs something else), and L7 uses yet another set. This must be resolved before any g9l speedup is treated as established.

### F-003 — Recalculation asymmetry

- **A:** recalculable — `raw_samples.jsonl` has per-block per-backend times; speedups and CIs can be independently recomputed.
- **B:** not independently recalculable from the JSON alone — it has mean/std but no per-sample records. Recalculation would require the original run's raw data, which was not located in this pass.
- **C:** raw exists (`g9l_raw_timing.jsonl`), but the report's L2/L7 numbers do not match it, so recalculation would reproduce the raw file, not the report.

### F-004 — Execution scope differs across families

A separates compute vs E2E; B is a single wall-clock; C separates kernel-only from E2E and transfer. Comparing raw speedup numbers across families without normalizing scope would be invalid. The A report itself notes compute vs E2E converge at larger sizes (3.43→3.24 at 32³); the g9l L3 shows transfer is small at N=96 but the L7 numbers suggest otherwise at N=32/64.

### F-005 — Hardware identity is consistent but not fully attested

All three families name the RTX A1000 6GB. g9l L5 records detailed specs (CC 8.6, 20 SMs, 6,441 MB, 1.57 MB L2). The cuda JSON records CUDA 13020 and the device name. Crossover records CuPy + CUDA events. Device identity is consistent; runtime/version attestation is partial (B has CUDA 13020; A/C not explicitly versioned in the artifacts read).

---

---

## 3b. Independent recalculation of Population A (demonstrated)

Recomputed from `benchmarks/priority2/cpu_gpu_crossover/raw_samples.jsonl` (270 samples, 30 blocks × 3 backends × 3 grids), using per-block paired ratios and the median, matching the report's paired-block method:

| Grid | Median compute (recomputed) | Reported compute | Median E2E (recomputed) | Reported E2E |
|------|----------------------------:|-----------------:|------------------------:|-------------:|
| 32³ | 3.420 | 3.43 | 3.223 | 3.24 |
| 64³ | 8.313 | 8.46 | 8.431 | 8.47 |
| 96³ | 9.359 | 9.38 | 9.327 | 9.36 |

The reported E2E speedups reproduce within 0.01–0.04; the reported compute speedups within 0.01–0.15 (largest at 64³ compute, 8.313 vs 8.46). So Population A is internally consistent and its headline speedups are supported by the raw samples to within aggregation/rounding detail. This is the one family where independent recalculation is possible and it largely reproduces the report.

---

## F-002 (deep) — G9-L measurement lineage

**Question:** is the N=32 discrepancy caused by mixing kernel-only and end-to-end measurements, or genuinely different execution populations?

**Answer from the evidence: both, in different places — and the report and artifacts are two different runs committed together.**

### The artifacts are one internally consistent run

`benchmarks/g9l/g9l_results.json` and `benchmarks/g9l/g9l_raw_timing.jsonl` were written by the same execution of `benchmarks/g9l_measurement.py` (lines 155-171, 257-263). The L2 entries in `g9l_results.json` match the stats recomputed from `g9l_raw_timing.jsonl` exactly (mean/stdev/cv/median, all N). Within this run:

- **L2** = `time_kernel_only`, 20 samples per N — kernel-only population.
- **L3** = single E2E run + transfer-only — a separate, single measurement population.
- **L7** = separate single E2E runs per N (`time_e2e`, cpu and gpu) — yet another population, and NOT derived from L2.

So L2 (kernel) and L7 (E2E) are different measurement populations by construction. They must not be compared directly.

### The report is a different run from the artifacts

Every stage in `benchmarks/results_g9l_report.md` disagrees with the committed artifacts:

| Stage | Report (R1) | Artifacts (R2, committed) |
|-------|-------------|--------------------------|
| L2 kernel means | 0.001977 / 0.012658 / 0.047686 (CV 1.45/7.28/2.11) | 0.005019 / 0.173909 / 0.572924 (CV 48.37/19.39/8.41) |
| L3 E2E (N=96) | cpu 1.466, gpu 0.1595, 89.12% faster | cpu 1.189464, gpu 0.729623, 38.66% faster |
| L7 speedups | 5.58 / 9.16 / 7.50 (cpu 0.0534/0.3032/1.3959) | 2.24 / 0.96 / 1.71 (cpu 0.0471/0.1989/1.1885) |

All four files (`g9l_measurement.py`, `g9l_results.json`, `g9l_raw_timing.jsonl`, `results_g9l_report.md`) were committed together in a single commit, `6a243ad` ("Add benchmark suite and testbench for remediation test targets"). There is no git history separating the report from the data. The report narrates R1 as "the corrected measurement from this run" showing "consistent GPU advantage," but the committed R2 artifacts show N=64 at 0.96× (GPU slower). The report's stability narrative (CV < 8%) matches neither run's committed L2 (R2 CV 48.37/19.39/8.41; R1 CV 1.45/7.28/2.11).

### The N=32 question, answered

- **Report L2 (N=32, 0.001977) vs artifact L2/raw (N=32, 0.005019):** both kernel-only — this is a **different execution run**, not scope mixing. The report and artifacts disagree because they are different measurements, not because one mixes kernel and E2E.
- **Report L7 (N=32, gpu 0.0096) vs artifact L7 (N=32, gpu 0.0210):** both E2E — again different runs.
- **L2 vs L7 within the artifacts:** genuinely different **scopes** (kernel-only vs E2E). Comparing them would be scope mixing, but the artifacts themselves do not compare them.

### Measurement lineage: many-to-many

One script run (`6a243ad`) produced at least these distinct measurement populations: R1 (report: L2/L3/L7) and R2 (artifacts: L2/L3/L7). Within R2, L2=kernel-only, L3=single E2E+transfer, L7=single E2E-per-N. The report combines L2/L3/L7 from R1; the artifacts combine L2/L3/L7 from R2. There is no single "the G9-L timing" — there are multiple populations, and the report and the data were never reconciled.

### Preserved

- R1 (report): L2 0.001977/0.012658/0.047686; L3 1.466/0.1595 (89.12%); L7 5.58/9.16/7.50.
- R2 (artifacts): L2 0.005019/0.173909/0.572924; L3 1.189464/0.729623 (38.66%); L7 2.24/0.96/1.71.
- All preserved exactly. No value reconciled or replaced.

### Open

- Which run (R1 or R2) reflects the code state at `6a243ad` — the committed artifacts and report cannot be distinguished by git (single commit).
- Whether a warm-up was used in either run — `g9l_measurement.py` has no explicit warm-up (L2 calls `time_kernel_only` 20× back-to-back; L7 single runs).

---

## 4. Preserved original numbers (not replaced)

- A: 3.24× / 8.47× / 9.36× E2E; compute 3.43× / 8.46× / 9.38× (from `crossover_report.md`).
- B: 3.98× / 7.51× / 14.1× / 16.81× / 11.02× / 16.34× (from `results_2026-11-20_cuda.json`).
- C: L2 0.001977 / 0.012658 / 0.047686 (report); raw 0.005019 / 0.173909 / 0.572924 (jsonl); L7 speedups 2.24 / 0.96 / 1.71 (g9l_results.json).

All are recorded as reported. No value has been overwritten or reconciled.

---

## 5. Open items (next pass)

1. Trace commits for `run_experiment_b.py` and the g9l scripts; identify which commit introduced each family.
2. Locate or establish the raw data for population B (summary-only).
3. Resolve the g9l L2 vs raw_timing vs L7 mismatch: which run produced which number, and whether the L2 table's "CV < 8%" is from a different (cleaner) run.
4. Determine g9l warm-up treatment (not found in `g9l_measurement.py`).
5. Attempt independent recalculation of population A from `raw_samples.jsonl` and record the recomputed vs reported speedups.
6. Only then assess whether any defensible relationship exists between the families — and keep them separate until then.

---

## 6. What this does not claim

- It does not claim any population is wrong. It records that the families use different protocols and that g9l's own artifacts are inconsistent.
- It does not reconcile the numbers. The populations remain separate.
- It does not assert the 3.2×/8.5×/9.4× or 3.98×/7.51×/14.1× values are validated — only that they are reported with the provenance described.
