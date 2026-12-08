"""tests/test_usage_acceptance.py — Phase 3 acceptance gate tests.

Eight mandatory acceptance tests (per review `pasted_content_2026-11-28_06-29-17-672_5b18da.txt`):
  1 Pillow isolation          2 GPU capability distinction
  3 Environment specificity   4 Evidence maturity
  5 Provenance                  6 No silent fallback
  7 Registry integrity          8 Regression
Each returns (passed, detail, data).  Read-only: no solver/program behavior changed.

Environment gating: tests 1, 2 and 8 (the regression aggregate) execute the two
audit virtualenvs by launcher path.  Those launchers are local-only artifacts and
are absent on CI runners and whenever a venv has no Scripts/python.exe.  The gate
is skipped with an explicit reason in that case — it is never silently weakened:
when the launchers exist, the tests run and assert exactly as before.
"""
import os
import sys

import pytest

AUDIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUD_PY = os.path.join(AUDIT, ".venv_p3_audit", "Scripts", "python.exe")
AUD_CUDA = os.path.join(AUDIT, ".venv_p3_cu12_runtime", "Scripts", "python.exe")
sys.path.insert(0, os.path.join(AUDIT, "usage_parser"))

import usage_parser.checks as checks  # noqa: E402


def _venv(*launchers):
    """True only when every required venv launcher exists as a real file."""
    return all(os.path.isfile(p) for p in launchers)


def test_01_pillow_isolation():
    if not _venv(AUD_PY):
        pytest.skip(f"audit venv launcher absent: {AUD_PY}")
    passed, detail, data = checks.test_pillow_isolation()
    assert passed, detail


def test_02_gpu_capability_separation():
    if not _venv(AUD_PY, AUD_CUDA):
        pytest.skip(f"both venv launchers required (audit + cu12_runtime); audit={os.path.isfile(AUD_PY)} cu12={os.path.isfile(AUD_CUDA)}")
    passed, detail, data = checks.test_gpu_capability_separation()
    assert passed, detail


def test_03_environment_specificity():
    passed, detail, data = checks.test_environment_specificity()
    assert passed, detail


def test_04_evidence_maturity():
    passed, detail, data = checks.test_evidence_maturity()
    assert passed, detail


def test_05_provenance():
    passed, detail, data = checks.test_provenance()
    assert passed, detail


def test_06_no_silent_fallback():
    passed, detail, data = checks.test_no_silent_fallback()
    assert passed, detail


def test_07_registry_integrity():
    passed, detail, data = checks.test_registry_integrity()
    assert passed, detail


def test_08_regression():
    if not _venv(AUD_PY, AUD_CUDA):
        pytest.skip("regression aggregate requires both venv launchers (see test_01/test_02)")
    passed, detail, data = checks.test_regression()
    assert passed, detail
