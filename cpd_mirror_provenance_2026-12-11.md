# Mirror Provenance Report — evidence/ vs scripts/evidence/ (13 Differing Files)

**Date:** 2026-12-11
**Scope:** The 13 files that differ between `evidence/simulation_visualization/` and `scripts/evidence/simulation_visualization/` (the partial mirror identified in the naming audit).
**Method:** SHA-256, size, embedded `generated_at`, frame counts, and GIF hash cross-checks. No files modified.

---

## 1. Result

All 13 differing files are in `scripts/evidence/simulation_visualization/` across dimensions 1d, 2d, 3d. The pattern is uniform: **the scripts/ tree is an earlier generation (2026-11-24 ~15:45), superseded by the evidence/ tree (~16:05, 20 minutes later) with more frames.**

Per dimension, 4 file types differ:

| File | evidence/ | scripts/ | Ratio (ev/sc) |
|------|----------|---------|--------------|
| `manifest.json` | ~21.2–21.7 KB | ~10.1–10.6 KB | ~2.1× |
| `frame_metrics.csv` | 1,347–1,387 B | 717–737 B | ~1.9× |
| `simulation_Xd.gif` | 375,934–721,642 B | 123,254–213,373 B | ~3.0× |
| `numerical/numerical_Xd.npz` | 235,693–14,824,319 B | 117,574–7,254,246 B | ~2.0× |

Plus `combined_manifest.json` (both 650 B, same size, different hash — a single scalar differs).

## 2. Evidence of generation order (from embedded metadata, not mtime)

All on-disk mtimes are 2026-12-08 12:28 (the bulk timestamp rewrite), so mtimes do not show generation order. The manifests do:

| Dimension | evidence/ generated_at | scripts/ generated_at |
|-----------|----------------------|----------------------|
| 1d | 2026-11-24T16:05:18Z | 2026-11-24T15:45:11Z |
| 2d | 2026-11-24T16:05:25Z | 2026-11-24T15:45:15Z |
| 3d | 2026-11-24T16:05:32Z | 2026-11-24T15:45:21Z |
| combined | 2026-11-24T16:05:32Z | 2026-11-24T15:45:21Z |

The scripts/ generation precedes the evidence/ generation by ~20 minutes for every dimension.

## 3. Frame counts

| Dimension | evidence/ frame_files | scripts/ frame_files | evidence/ CSV data rows | scripts/ CSV data rows |
|-----------|----------------------|---------------------|------------------------|----------------------|
| 1d | 30 | 10 | 20 | 10 |
| 2d | 30 | 10 | 20 | 10 |
| 3d | 30 | 10 | 20 | 10 |

- The scripts/ tree contains exactly 10 frames per dimension; the evidence/ tree contains 30.
- `frame_metrics.csv` in evidence/ has 20 data rows while the manifest lists 30 `frame_files` — the CSV covers 20 of 30 frames (an internal coverage note in the evidence/ manifest, not a mirror discrepancy).
- `combined_manifest.json` records `frame_count: 30` (evidence) vs `10` (scripts), consistent with the per-dimension manifests.

## 4. GIF hash cross-check

Each manifest's `gif_sha256` matches the SHA-256 of its own directory's GIF:

- 1d: evidence gif `b17aa466fd78…` = manifest `b17aa466fd78…`; scripts gif `3e0c4d2db34d…` = manifest `3e0c4d2db34d…`
- 2d: evidence `b6f549f7acdd…` / scripts `dd381cce094f…` — both match
- 3d: evidence `67b68d4b7efc…` / scripts `15513afad854…` — both match

The combined manifests' per-dimension GIF hashes also match their respective trees (30-frame hashes in evidence, 10-frame hashes in scripts).

## 5. Content-level comparison (text files)

- `combined_manifest.json`: same structure (`generated_at`, `dimensions`, `env`); the only differing value is `dimensions.1d.frame_count` (30 vs 10). All GIF hashes differ between generations (consistent with different frame counts).
- `manifest.json` (per dimension): identical key sets (`dimension`, `generated_at`, `configuration`, `metadata`, `frame_metrics`, `frame_files`, `png_hashes`, `gif_path`, `gif_sha256`, `env`, `python`, `numpy`, `scipy`). Differences are generated_at, frame_files length (30 vs 10), and hashes.
- `frame_metrics.csv`: identical header and first rows (checkpoints 0–1 identical); evidence/ has 20 data rows, scripts/ 10. The scripts/ file is a prefix of the evidence/ data through checkpoint 9.

## 6. Conclusion

The 13 differing files are **not divergent or corrupted artifacts**. They are a superseded earlier generation of the same visualization pipeline:

- scripts/evidence/ = generation A (2026-11-24 15:45, 10 frames per dimension)
- evidence/ = generation B (2026-11-24 16:05, 30 frames per dimension)

The scripts/ copy was not refreshed after regeneration. This is a staleness/sync issue, not provenance divergence in the sense of conflicting claims. The evidence/ tree is the current generation; the scripts/ tree retains an older snapshot.

## 7. Suggested treatment (no action taken)

1. If `scripts/evidence/` is intended as a live mirror, refresh it from `evidence/` (regenerate manifests, or copy current generation).
2. If it is intended as a frozen earlier snapshot, label it as such (e.g. note in its README or manifest) so it is not mistaken for current output.
3. Either way, record the decision; do not silently delete the older generation (historical preservation).

No files were renamed, moved, or modified in producing this report.
