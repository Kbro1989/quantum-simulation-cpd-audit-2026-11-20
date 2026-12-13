# Recovery manifest — 26 audit-only paths

HEAD `06a4cac1ddfc`, MERGE_HEAD `df55185ce2c6`, base `124e5e6cda29`.

26 paths. 25 byte-identical across both recovery sources; 1 differ.

| # | Path | Bytes | origin/main | backup/pre-rebase | Same? | Production mentions |
|---|---|---|---|---|---|---|
| 1 | `README_MAIN_REPO_backup.md` | 35343 | `fe73e782e8c94b6d` | `fe73e782e8c94b6d` | yes | 0 |
| 2 | `docs/def002_baseline.json` | 3200 | `3ae8b8f93335df9f` | `3ae8b8f93335df9f` | yes | 0 |
| 3 | `docs/def002_baseline.md` | 2735 | `1f948ca6247df085` | `1f948ca6247df085` | yes | 0 |
| 4 | `docs/def002_test_pattern.md` | 4297 | `3088fbb260aa8a02` | `3088fbb260aa8a02` | yes | 0 |
| 5 | `docs/def002_verification_status.md` | 4158 | `ec910edb38522eb4` | `ec910edb38522eb4` | yes | 0 |
| 6 | `docs/environment_matrix_2026-11-30.json` | 2730 | `b6c8825f3ff169c1` | `b6c8825f3ff169c1` | yes | 0 |
| 7 | `docs/execution_reality_audit_2026-11-30.json` | 4453 | `5eaa83414feed723` | `5eaa83414feed723` | yes | 0 |
| 8 | `docs/existing_test_coverage_map.md` | 18755 | `b29b5df94ab0d997` | `b29b5df94ab0d997` | yes | 0 |
| 9 | `docs/manifest_reconciliation/combined_asset_integrity_report.json` | 5664 | `f397a96d73ea58c8` | `f397a96d73ea58c8` | yes | 0 |
| 10 | `docs/manifest_reconciliation/manifest_reconciliation_report.json` | 5513 | `0df5dcd4c9805fc6` | `0df5dcd4c9805fc6` | yes | 0 |
| 11 | `docs/manifest_reconciliation/manifest_reconciliation_report.md` | 2957 | `3795a61579e2ca1a` | `3795a61579e2ca1a` | yes | 0 |
| 12 | `docs/manifest_reconciliation/qc_manifest_candidate_corrected.json` | 8849 | `7ba541eb69f6a57e` | `7ba541eb69f6a57e` | yes | 0 |
| 13 | `docs/phase33_1_lineage_evidence_closure.json` | 9903 | `d717e070e67ca794` | `d717e070e67ca794` | yes | 0 |
| 14 | `docs/phase34_live_numerical_lineage.md` | 3498 | `0a5ad57a8c39b464` | `0a5ad57a8c39b464` | yes | 0 |
| 15 | `docs/qualification_gap_matrix.json` | 10317 | `33a08cf21a8988fc` | `33a08cf21a8988fc` | yes | 0 |
| 16 | `docs/recommended_verification_suite.md` | 11574 | `829d670a184d3c98` | `829d670a184d3c98` | yes | 0 |
| 17 | `docs/repository_environment_and_artifact_contract.md` | 10567 | `09f79a00ac02b457` | `09f79a00ac02b457` | yes | 0 |
| 18 | `docs/scientific_qualification_inventory.md` | 11786 | `e57a022f5c050cc7` | `e57a022f5c050cc7` | yes | 0 |
| 19 | `docs/scientific_software_comparison.md` | 8540 | `12034d72ec181902` | `12034d72ec181902` | yes | 0 |
| 20 | `docs/topology_validation/mesh_topology_validation_report.json` | 2587 | `215419a0d7f72a00` | `215419a0d7f72a00` | yes | 0 |
| 21 | `docs/topology_validation/mesh_topology_validation_report.md` | 1795 | `40543a193d2f4e98` | `40543a193d2f4e98` | yes | 0 |
| 22 | `quantumlab/solvers/environment.py` | 24297 | `992a4e27d15e140e` | `992a4e27d15e140e` | yes | 0 |
| 23 | `tests/test_backends.py.bak` | 2729 | `9fe9957e4ae20498` | `9fe9957e4ae20498` | yes | 0 |
| 24 | `tests/test_def002_regression.py` | 4773 | `578405a195e7eabf` | `578405a195e7eabf` | yes | 0 |
| 25 | `tests/test_usage_acceptance.py` | 2740 | `f57c37196b9ca2c7` | `74534851a1564591` | **NO** | 0 |
| 26 | `tests/test_usage_parser.py` | 2694 | `2c83d8c37d85080b` | `2c83d8c37d85080b` | yes | 0 |

## Divergence note

These four exist in both refs but are not the same content. Restoring one silently discards the other.

### `tests/test_usage_acceptance.py`

- origin/main `2740B` `f57c37196b9ca2c7`
- backup    `1964B` `74534851a1564591`

```diff
--- backup
+++ origin/main
@@ -8,6 +8,13 @@
 Each returns (passed, detail, data).  Read-only: no solver/program behavior changed.
+
+Environment gating: tests 1, 2 and 8 (the regression aggregate) execute the two
+audit virtualenvs by launcher path.  Those launchers are local-only artifacts and
+are absent on CI runners and whenever a venv has no Scripts/python.exe.  The gate
+is skipped with an explicit reason in that case — it is never silently weakened:
+when the launchers exist, the tests run and assert exactly as before.
 """
 import os
-import subprocess
 import sys
+
+import pytest
 
@@ -18,12 +25,8 @@
 
-from usage_parser.checks import (  # noqa: E402
-    test_evidence_maturity,
-    test_gpu_capability_separation,
-    test_environment_specificity,
-    test_pillow_isolation,
-    test_provenance,
-    test_no_silent_fallback,
-    test_registry_integrity,
-    test_regression,
-)
+import usage_parser.checks as checks  # noqa: E402
+
+
+def _venv(*launchers):
+    """True only when every required venv launcher exists as a real file."""
+    return all(os.path.isfile(p) for p in launchers)
 
@@ -31,3 +34,5 @@
 def test_01_pillow_isolation():
-    passed, detail, data = test_pillow_isolation()
+    if not _venv(AUD_PY):
+        pytest.skip(f"audit venv launcher absent: {AUD_PY}")
+    passed, detail, data = checks.test_pillow_isolation()
     assert passed, detail
@@ -36,3 +41,5 @@
 def test_02_gpu_capability_separation():
-    passed, detail, data = test_gpu_capability_separation()
+    if not _venv(AUD_PY, AUD_CUDA):
+        pytest.skip(f"both venv launchers required (audit + cu12_runtime); audit={os.path.isfile(AUD_PY)} cu12={os.path.isfile(AUD_CUDA)}")
+    passed, detail, data = checks.test_gpu_capability_separation()
     assert passed, detail
@@ -41,3 +48,3 @@
 def test_03_environment_specificity():
-    passed, detail, data = test_environment_specificity()
+    passed, detail, data = checks.test_environment_specificity()
     assert passed, detail
@@ -46,3 +53,3 @@
 def test_04_evidence_maturity():
-    passed, detail, data = test_evidence_maturity()
+    passed, detail, data = checks.test_evidence_maturity()
     assert passed, detail
```

## Not done

No file was restored, checked out, or staged. `git add` / commit / push were not run.
A restore would be `git checkout origin/main -- <path>` or `git show origin/main:<path> > <path>`,
both of which modify the working tree and need your decision first.