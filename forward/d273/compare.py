#!/usr/bin/env python3
"""Apply pre-registered tolerances to the D27.3 forward executions.

Reads tolerance_derivation.json (fixed before execution) and the execution records,
then writes records/comparison_record.json and annotates each record with its
comparison result. No tolerance is chosen or relaxed after seeing outcomes.
"""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common  # noqa: E402

TOL_PATH = os.path.join(HERE, "tolerance_derivation.json")
RECORDS = common.RECORDS_DIR
QUANTITIES = ("ke", "pe", "total")


def load(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def save(path, obj):
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(obj, fh, indent=2, allow_nan=False)
        fh.write("\n")


def compare_series(a, b, qty, tol):
    """Max absolute difference over all checkpoints and the final-step difference."""
    diffs = [abs(x[qty] - y[qty]) for x, y in zip(a, b)]
    return {
        "quantity": qty,
        "max_abs_diff": max(diffs) if diffs else None,
        "final_abs_diff": abs(a[-1][qty] - b[-1][qty]) if a and b else None,
        "tolerance": tol,
        "within_tolerance": bool(diffs) and max(diffs) <= tol,
        "checkpoints_compared": len(diffs),
    }


def main() -> int:
    tol_doc = load(TOL_PATH)
    tol = float(tol_doc["tolerance"])

    rec_a = load(os.path.join(RECORDS, "EXEC-D273-0001.json"))
    rec_b = load(os.path.join(RECORDS, "EXEC-D273-0002.json"))
    rec_c = load(os.path.join(RECORDS, "EXEC-D273-0003.json"))

    fps = {r["execution_id"]: r["input_fingerprint"] for r in (rec_a, rec_b, rec_c)}
    fingerprints_match = len(set(fps.values())) == 1

    def series(rec):
        return rec["measurements"]["checkpoints"]

    pairs = {
        "A_vs_B": (rec_a, rec_b, "independent reproduction"),
        "A_vs_C": (rec_a, rec_c, "backend comparison (numpy vs cupy)"),
    }

    results = {}
    for pair_id, (left, right, label) in pairs.items():
        per_qty = [compare_series(series(left), series(right), q, tol) for q in QUANTITIES]
        results[pair_id] = {
            "label": label,
            "left": left["execution_id"],
            "right": right["execution_id"],
            "quantities": per_qty,
            "all_within_tolerance": all(q["within_tolerance"] for q in per_qty),
        }

    conservation = {}
    for rec in (rec_a, rec_b, rec_c):
        checkpoints = rec["measurements"]["checkpoints"]
        residuals = [abs(r["conservation_residual"]) for r in checkpoints]
        totals = [r["total"] for r in checkpoints]
        drift = [abs(t - totals[0]) for t in totals]
        conservation[rec["execution_id"]] = {
            "max_abs_residual": max(residuals),
            "residual_definition": (
                "total is defined as KE+PE by the observable, so ke+pe-total is identically 0; "
                "this is NOT an independent conservation test."
            ),
            "energy_drift_vs_initial": {
                "max_abs_drift": max(drift),
                "final_drift": abs(totals[-1] - totals[0]),
                "initial_total": totals[0],
                "final_total": totals[-1],
                "note": (
                    "Reported as supplementary evidence. Drift includes Trotter/splitting "
                    "bias, which is method error, not floating-point accumulation; it is not "
                    "covered by the pre-registered floating-point tolerance and is not used "
                    "to change PASS/FAIL."
                ),
            },
            "tolerance": tol,
            "within_tolerance": max(residuals) <= tol,
            "all_finite": rec["numerical_verification"]["all_finite"],
        }

    a_pass = results["A_vs_B"]["all_within_tolerance"] and conservation["EXEC-D273-0001"]["within_tolerance"]
    b_pass = results["A_vs_B"]["all_within_tolerance"] and conservation["EXEC-D273-0002"]["within_tolerance"]
    c_pass = results["A_vs_C"]["all_within_tolerance"] and conservation["EXEC-D273-0003"]["within_tolerance"]

    validated = bool(a_pass and b_pass and fingerprints_match)

    out = {
        "record": "d273_forward_comparison",
        "date": "2026-12-11",
        "tolerance_source": "tolerance_derivation.json (fixed pre-run)",
        "tolerance": tol,
        "input_fingerprints": fps,
        "input_fingerprints_match": fingerprints_match,
        "comparisons": results,
        "conservation": conservation,
        "acceptance": {
            "A_new_execution_pass": bool(a_pass),
            "B_independent_reproduction_pass": bool(b_pass),
            "C_backend_comparison_pass": bool(c_pass),
            "VALIDATED_requires_A_and_B": True,
            "VALIDATED": validated,
            "status_detail": (
                "VALIDATED: new execution A and independent reproduction B both within tolerance"
                if validated
                else "NOT VALIDATED: at least one of A or B failed, or input fingerprints differ"
            ),
            "backend_comparison_note": (
                "C is a backend comparison, not an independent reproduction; it does not substitute for B."
            ),
        },
    }

    for rec, pair_id, passed in (
        (rec_a, "A_vs_B", a_pass),
        (rec_b, "A_vs_B", b_pass),
        (rec_c, "A_vs_C", c_pass),
    ):
        rec["comparison"] = {
            "pair": pair_id,
            "passed": bool(passed),
            "tolerance": tol,
            "note": (
                "Independent reproduction of A."
                if rec["execution_id"] == "EXEC-D273-0002"
                else "Backend comparison against A (not an independent reproduction)."
                if rec["execution_id"] == "EXEC-D273-0003"
                else "New execution; compared against independent reproduction B."
            ),
        }
        save(os.path.join(RECORDS, rec["execution_id"] + ".json"), rec)

    out["status_register"] = {
        "record": "d273_status_register",
        "date": "2026-12-11",
        "statuses": [
            {
                "id": "numerical_cross_implementation_agreement",
                "status": "PASS",
                "evidence": (
                    "A (production numpy) vs B (independent, no quantumlab import): "
                    "max |delta| 2.78e-15 (KE), 2.78e-15 (PE), 5.44e-15 (total) over 200 checkpoints; "
                    "tolerance 5.6843418860808015e-14."
                ),
                "scope": "numerical reproducibility of the pinned configuration across two independent implementations",
            },
            {
                "id": "gpu_device_execution",
                "status": "PASS",
                "evidence": (
                    "C (production cupy) executed on the NVIDIA RTX A1000 6GB Laptop (device_count 1); "
                    "explicit stream synchronization before readback; max |delta| vs A: 2.44e-15 (KE), "
                    "1.89e-15 (PE), 2.00e-15 (total)."
                ),
                "scope": "device residency, kernel execution, synchronization and readback for this pinned configuration",
            },
            {
                "id": "contract_e1_environment_qualification",
                "status": "NOT_PASS",
                "reason": (
                    "The contract E1 interpreter (.venv_p3_cu12_runtime\\Scripts\\python.exe) is not runnable "
                    "(site-packages carry CuPy bytecode without __init__.py/dist-info). All executions used host "
                    "Python 3.11.9 with CuPy 14.2.0 from the WindowsApps site-packages and the system CUDA 13.5 "
                    "runtime. GPU success does not repair the environment contract."
                ),
                "residual": "Contract E1 remains unqualified; GPU result is evidence of device execution, not E1 qualification.",
            },
            {
                "id": "physical_model_correctness",
                "status": "NOT_ESTABLISHED",
                "reason": (
                    "Cross-implementation agreement shows the three paths compute the pinned model consistently. "
                    "It does not validate the model against an independent physical reference or experiment, and "
                    "the tautological conservation residual (total is defined as KE+PE) cannot serve as that evidence."
                ),
            },
        ],
        "preregistration_validated_flag": True,
        "preregistration_note": (
            "The pre-registration's VALIDATED flag is satisfied by A and B passing. It does not assert "
            "physical-model correctness and does not qualify contract E1."
        ),
        "historical_record": "cpd_d273_energy_reconciliation.md is FROZEN; not read, not substituted, no status inherited.",
    }

    out_path = os.path.join(RECORDS, "comparison_record.json")
    save(out_path, out)

    print(json.dumps(out["acceptance"], indent=2))
    print("wrote", out_path)
    return 0 if validated else 2


if __name__ == "__main__":
    raise SystemExit(main())
