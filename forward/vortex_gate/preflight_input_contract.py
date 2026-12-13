#!/usr/bin/env python3
"""Read-only preflight for the vortex gate derivation input contract.

Performs checks 1-5 from the review, statically where execution would be
required, and writes a preflight report. It does not run the derivation and
does not modify any input.

Check 6 (freeze resulting parameters) is performed after execution, because it
depends on the output.
"""

import ast
import hashlib
import json
import os
import sys

BASE = r"C:/Users/krist/Desktop/quantum-simulation-cpd-audit-2026-11-20"
PIN_PATH = os.path.join(BASE, "forward", "vortex_gate", "INPUT_PIN_2026-12-11.json")
DERIV_PATH = os.path.join(BASE, "cpd_vortex_gate_derivation_2026-11-22.py")
EST_PATH = os.path.join(BASE, "cpd_vortex_d3_remediation_v4_2026-11-22.py")
OUT_PATH = os.path.join(BASE, "pks_research_index", "quantum_vortex_gate_derivation.json")
REPORT_PATH = os.path.join(BASE, "forward", "vortex_gate", "preflight_report_2026-12-11.json")

DEV_PROFILES = [(1.5, -1.0), (-2.0, 1.5), (0.0, 2.5), (2.25, 0.75),
                (-1.25, -2.25), (0.75, -2.75), (-2.75, -0.75)]
DERIV_HOLDOUT = [(2.0, 2.0), (-2.0, -2.0), (1.0, -2.0), (-2.0, 1.0), (2.5, 0.25), (-0.5, 2.5)]
RESERVED_HOLDOUT = [(1.75, 2.25), (-2.5, -1.75), (2.75, -2.25), (-1.75, 2.75), (0.5, 1.25)]
DOMAINS = (6.0, 8.0, 12.0)
DEGENERATE_CENTRE_STD = (4.693455336382251e+24, 8.104665339700253e+26)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def run_check(cid, title, fn):
    try:
        detail, passed = fn()
        return {"id": cid, "title": title, "status": "PASS" if passed else "FAIL", "detail": detail}
    except Exception as exc:
        return {"id": cid, "title": title, "status": "ERROR", "detail": f"{type(exc).__name__}: {exc}"}


def main():
    checks = []

    def c1():
        pin = json.load(open(PIN_PATH, encoding="utf-8"))
        rows = []
        ok = True
        for entry in pin["inputs"]:
            actual = sha256(entry["path"])
            match = actual == entry["sha256"]
            ok &= match
            rows.append({"id": entry["id"], "sha256_pinned": entry["sha256"], "sha256_actual": actual, "match": match})
        return f"{len(rows)} pinned inputs re-hashed; all match: {ok}", ok

    def c2():
        src = open(DERIV_PATH, encoding="utf-8").read()
        tree = ast.parse(src)
        reads, writes, pathish = [], [], []
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
                if node.func.attr in ("read_bytes", "read_text"):
                    reads.append((node.func.attr, node.lineno))
                if node.func.attr in ("write_text", "write_bytes"):
                    writes.append((node.func.attr, node.lineno))
            if isinstance(node, ast.Constant) and isinstance(node.value, str):
                v = node.value
                if v.startswith("C:/") or v.endswith(".json") or v.endswith(".py"):
                    pathish.append(v)
        other_reads = [r for r in reads if r[0] == "read_text"]
        detail = {
            "read_operations": reads,
            "write_operations": writes,
            "path_like_string_literals": sorted(set(pathish)),
            "text_reads_that_are_not_the_pinned_estimator_or_self": other_reads,
        }
        ok = (
            len(writes) == 1
            and not other_reads
            and len(reads) == 2  # __file__ and rev4.__file__
            and not any("HOLDOUT" in p for p in pathish)
        )
        detail["rule"] = "one write (the pinned output); reads limited to own source and the pinned estimator"
        return detail, ok

    def c3():
        src = open(DERIV_PATH, encoding="utf-8").read()
        static_ok = (
            "HOLDOUT_PROFILES" in src
            and "collect(HOLDOUT_PROFILES" in src
            and src.count("collect(HOLDOUT_PROFILES") == 1
        )
        prior = json.load(open(OUT_PATH, encoding="utf-8"))
        expected = {(p, L) for p in DERIV_HOLDOUT for L in DOMAINS}
        actual = {(tuple(f["displacement"]), float(f["L"])) for f in prior["holdout"]}
        ok = static_ok and actual == expected and len(prior["holdout"]) == 18
        return (
            f"static single holdout collection: {static_ok}; prior holdout entries={len(prior['holdout'])}; "
            f"exact 6-profile x 3-L set match: {actual == expected}",
            ok,
        )

    def c4():
        src = open(DERIV_PATH, encoding="utf-8").read()
        references_v4_reserved = "rev4.HOLDOUT_PROFILES" in src or "v4.HOLDOUT_PROFILES" in src
        prior = json.load(open(OUT_PATH, encoding="utf-8"))
        reserved_seen = []
        for bucket in ("development", "holdout"):
            for f in prior[bucket]:
                t = tuple(f["displacement"])
                if t in RESERVED_HOLDOUT:
                    reserved_seen.append({"bucket": bucket, "displacement": list(t), "L": f["L"]})
        ok = (not references_v4_reserved) and not reserved_seen
        return {
            "derivation_references_v4_reserved_holdout": references_v4_reserved,
            "reserved_profiles_present_in_prior_output": reserved_seen,
            "rule": "the 5 reserved profiles must not appear in any derivation observation",
        }, ok

    def c5():
        prior = json.load(open(OUT_PATH, encoding="utf-8"))
        found = {}
        for f in prior["development"]:
            cs = f.get("centre_std")
            if cs in DEGENERATE_CENTRE_STD:
                found[f"{(round(cs, 0)):g}"] = {
                    "L": f["L"], "displacement": f["displacement"],
                    "centre_std": cs, "gate_accept": f["gate_accept"],
                }
        ok = len(found) == 2 and all(v["gate_accept"] is False for v in found.values())
        return {"degenerate_records": found, "rule": "preserved verbatim, not corrected"}, ok

    checks.append(run_check("P1", "re-hash all three pinned inputs", c1))
    checks.append(run_check("P2", "derivation reads only pinned inputs; single write", c2))
    checks.append(run_check("P3", "six derivation profiles are the only holdout consumed", c3))
    checks.append(run_check("P4", "five reserved profiles cannot enter derivation", c4))
    checks.append(run_check("P5", "two covariance-degenerate records preserved", c5))

    report = {
        "record": "vortex_gate_preflight",
        "date": "2026-12-11",
        "read_only": True,
        "derivation_executed": False,
        "checks": checks,
        "overall": "PASS" if all(c["status"] == "PASS" for c in checks) else "FAIL",
        "required_procedure_before_run": [
            "Preserve the pinned output JSON to a new filename (additive copy) before executing the derivation, because the script writes to that same path.",
            "After execution, compare the new output byte-for-byte with the preserved copy.",
            "If byte-identical, the pin remains valid; if not, STOP and report — do not freeze.",
        ],
        "note": "Check 6 (freeze parameters) is post-execution and is not part of this read-only preflight.",
    }
    os.makedirs(os.path.dirname(REPORT_PATH), exist_ok=True)
    with open(REPORT_PATH, "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2)
        fh.write("\n")
    print(json.dumps({c["id"]: c["status"] for c in checks}, indent=2))
    print("overall:", report["overall"])
    return 0 if report["overall"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
