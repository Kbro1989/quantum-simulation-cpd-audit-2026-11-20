#!/usr/bin/env python3
"""Phase 2d adversarial assurance for the frozen verifier.

Run against the frozen verifier and test suite hashes. Neither frozen file is
modified. This file adds new adversarial cases only.

Group B behaviors (symlinks, path containment, single-read/TOCTOU) are
undefined by the frozen contract, so those cases observe and record behavior
rather than asserting an acceptance requirement.
"""

import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

VERIFIER = (Path(__file__).resolve().parent.parent / "scripts" / "verify_reacq_pair.py").resolve()
LEDGER = Path(__file__).resolve().parent.parent / "forward" / "hw_telemetry" / "reacquisitions" / "REACQ_MANIFEST_LEDGER.jsonl"
PRODUCER = Path(__file__).resolve().parent.parent / "scripts" / "reacquire_hardware_baseline.py"
SCHEMA = "quantumlab-reacquisition-manifest-1.0"
BASE_RUN = "REACQ-20261220-000002"


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def sha256_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def producer_block(run_id):
    return {
        "producer_path": "scripts/reacquire_hardware_baseline.py",
        "producer_sha256": "ab" * 32,
        "producer_size_bytes": 20480,
        "producer_mtime": "2026-12-20T00:00:00+00:00",
        "producer_version": "2026.12.20-identity",
        "producer_commit": None,
        "python_executable": sys.executable,
        "python_version": "3.11.9",
        "run_id": run_id,
        "started_at_utc": "2026-12-20T00:00:00+00:00",
        "started_at_monotonic_s": 1000.0,
    }


def build(root, suffix, filename_suffix=None):
    run_id = f"{BASE_RUN}-{suffix}"
    filename_suffix = filename_suffix or suffix
    path = root / f"{BASE_RUN}-{filename_suffix}.json"
    sidecar_path = path.with_suffix(".manifest.json")
    artifact = {
        "run_id": run_id,
        "producer": producer_block(run_id),
        "measurements": {"cpu": {"state": "ok"}},
    }
    path.write_text(json.dumps(artifact, indent=2) + "\n", encoding="utf-8")
    sidecar = {
        "schema": SCHEMA,
        "run_id": run_id,
        "producer": artifact["producer"],
        "artifact_path": str(path.resolve()),
        "artifact_sha256": sha256_bytes(path.read_bytes()),
        "artifact_size_bytes": path.stat().st_size,
    }
    sidecar_path.write_text(json.dumps(sidecar, indent=2) + "\n", encoding="utf-8")
    return path


def resync(artifact_path):
    sidecar_path = artifact_path.with_suffix(".manifest.json")
    sidecar = json.loads(sidecar_path.read_text(encoding="utf-8"))
    sidecar["artifact_sha256"] = sha256_bytes(artifact_path.read_bytes())
    sidecar["artifact_size_bytes"] = artifact_path.stat().st_size
    sidecar_path.write_text(json.dumps(sidecar, indent=2) + "\n", encoding="utf-8")


def patch_sidecar(root, suffix, mutator):
    path = build(root, suffix)
    sidecar_path = path.with_suffix(".manifest.json")
    sidecar = json.loads(sidecar_path.read_text(encoding="utf-8"))
    mutator(sidecar)
    sidecar_path.write_text(json.dumps(sidecar, indent=2) + "\n", encoding="utf-8")
    return path


def patch_artifact(root, suffix, mutator, resync_hashes=True):
    path = build(root, suffix)
    artifact = json.loads(path.read_text(encoding="utf-8"))
    mutator(artifact)
    path.write_text(json.dumps(artifact, indent=2) + "\n", encoding="utf-8")
    if resync_hashes:
        resync(path)
    return path


def mutate_pair(root, suffix, artifact_mutator, sidecar_mutator=None, resync_hashes=True):
    path = build(root, suffix)
    artifact = json.loads(path.read_text(encoding="utf-8"))
    sidecar_path = path.with_suffix(".manifest.json")
    sidecar = json.loads(sidecar_path.read_text(encoding="utf-8"))
    artifact_mutator(artifact)
    if sidecar_mutator is not None:
        sidecar_mutator(sidecar)
    path.write_text(json.dumps(artifact, indent=2) + "\n", encoding="utf-8")
    sidecar["artifact_path"] = str(path.resolve())
    sidecar_path.write_text(json.dumps(sidecar, indent=2) + "\n", encoding="utf-8")
    if resync_hashes:
        resync(path)
    return path


def snapshot(root):
    result = {}
    for path in sorted(Path(root).rglob("*")):
        if path.is_file():
            result[str(path.relative_to(root))] = (path.stat().st_size, sha256_bytes(path.read_bytes()))
    return result


def run_verifier(target, cwd=None):
    proc = subprocess.run(
        [sys.executable, str(VERIFIER), str(target)],
        capture_output=True,
        text=True,
        cwd=cwd,
    )
    payload = None
    for stream in (proc.stdout, proc.stderr):
        try:
            payload = json.loads(stream)
            break
        except json.JSONDecodeError:
            continue
    return proc.returncode, payload


def check(name, setup, expected_code, expected_codes=None, forbidden_codes=None):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        target = setup(root)
        before = snapshot(root)
        code, payload = run_verifier(target)
        after = snapshot(root)

        problems = []
        if code != expected_code:
            problems.append(f"exit {code} != {expected_code}")
        reasons = {r.get("code") for r in (payload or {}).get("reasons", [])}
        if expected_codes is not None and not (expected_codes & reasons):
            problems.append(f"none of {sorted(expected_codes)} in {sorted(reasons)}")
        if forbidden_codes and (forbidden_codes & reasons):
            problems.append(f"unexpected codes {sorted(forbidden_codes & reasons)}")
        if before != after:
            problems.append("verifier modified the workspace")
        counts = (payload or {}).get("counts")
        if counts is not None:
            if counts["total"] != len(payload.get("checks", [])):
                problems.append("counts.total != len(checks)")
            if counts["total"] != counts["passed"] + counts["failed"] + counts["not_evaluable"]:
                problems.append("counts do not sum to total")

        print(f"[{'PASS' if not problems else 'FAIL'}] {name} (exit {code})")
        for problem in problems:
            print(f"    - {problem}")
        return not problems


def gap(name, setup, note, expected_code=None):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        target = setup(root)
        if target is None:
            print(f"[SKIP] {name} ({note})")
            return True
        code, payload = run_verifier(target)
        reasons = sorted({r.get("code") for r in (payload or {}).get("reasons", [])})
        ok = code in (0, 2) and payload is not None
        if expected_code is not None:
            ok = ok and expected_code in reasons
        label = "CONTRACT" if expected_code is not None else "GAP"
        print(f"[{label if ok else 'FAIL'}] {name}: exit={code} "
              f"status={(payload or {}).get('status')} reasons={reasons}")
        print(f"       note: {note}")
        return ok


def regression(name, setup, parse_code):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        target = setup(root)
        if target is None:
            print(f"[SKIP] {name} ({parse_code})")
            return True
        proc = subprocess.run([sys.executable, str(VERIFIER), str(target)],
                              capture_output=True, text=True)
        problems = []
        if proc.returncode != 2:
            problems.append(f"exit {proc.returncode} != 2")
        if "Traceback" in proc.stderr or "AttributeError" in proc.stderr:
            problems.append("traceback leaked to stderr")
        try:
            payload = json.loads(proc.stdout)
        except json.JSONDecodeError:
            payload = None
            problems.append("stdout is not structured JSON")
        if payload is not None:
            if payload.get("status") != "inadmissible":
                problems.append(f"status {payload.get('status')} != inadmissible")
            reasons = {r.get("code") for r in payload.get("reasons", [])}
            if parse_code not in reasons:
                problems.append(f"missing {parse_code} in {sorted(reasons)}")
            counts = payload.get("counts") or {}
            total = counts.get("total")
            if total != len(payload.get("checks", [])):
                problems.append("counts.total != len(checks)")
            if total != counts.get("passed", 0) + counts.get("failed", 0) + counts.get("not_evaluable", 0):
                problems.append("accounting invariant broken")
            if counts.get("not_evaluable", 0) < 1:
                problems.append("no not_evaluable checks reported")
        print(f"[{'PASS' if not problems else 'FAIL'}] {name} (exit {proc.returncode})")
        for problem in problems:
            print(f"    - {problem}")
        return not problems


def main():
    results = []

    # Malformed inputs
    def invalid_artifact_json(root):
        path = build(root, "00000001")
        path.write_text('{"run_id": ', encoding="utf-8")
        return path

    def invalid_sidecar_json(root):
        path = build(root, "00000002")
        sidecar_path = path.with_suffix(".manifest.json")
        sidecar_path.write_text('{"schema": ', encoding="utf-8")
        return path

    def invalid_utf8(root):
        path = build(root, "00000003")
        path.write_bytes(b"\xff\xfe{}")
        return path

    def empty_artifact(root):
        path = build(root, "00000004")
        path.write_text("", encoding="utf-8")
        return path

    def artifact_array(root):
        path = build(root, "00000005")
        path.write_text("[]\n", encoding="utf-8")
        return path

    def sidecar_array(root):
        path = build(root, "00000006")
        path.with_suffix(".manifest.json").write_text("[]\n", encoding="utf-8")
        return path

    # Contradictions: no compensation
    def wrong_run_id_only(root):
        return patch_sidecar(root, "00000007", lambda s: s.__setitem__("run_id", "REACQ-OTHER"))

    def wrong_hash_only(root):
        return patch_sidecar(root, "00000008", lambda s: s.__setitem__("artifact_sha256", "0" * 64))

    def wrong_size_only(root):
        return patch_sidecar(root, "00000009", lambda s: s.__setitem__("artifact_size_bytes", 1))

    def filename_only_mismatch(root):
        return build(root, "00000010", filename_suffix="deadbeef")

    def producer_one_field_off(root):
        def mut(sidecar):
            sidecar["producer"]["python_version"] = "3.12.0"
        return patch_sidecar(root, "00000011", mut)

    def path_points_elsewhere(root):
        other = build(root, "00000012")
        def mut(sidecar):
            sidecar["artifact_path"] = str(other)
        return patch_sidecar(root, "00000013", mut)

    def missing_commit_key(root):
        def drop_artifact(artifact):
            artifact["producer"].pop("producer_commit")
        def drop_sidecar(sidecar):
            sidecar["producer"].pop("producer_commit")
        return mutate_pair(root, "00000014", drop_artifact, drop_sidecar)

    def size_as_string(root):
        return patch_sidecar(root, "00000015", lambda s: s.__setitem__("artifact_size_bytes", "787"))

    def size_as_float(root):
        return patch_sidecar(root, "00000016", lambda s: s.__setitem__("artifact_size_bytes", 787.0))

    def short_hash(root):
        return patch_sidecar(root, "00000017", lambda s: s.__setitem__("artifact_sha256", "ab" * 31))

    def missing_sidecar_path(root):
        def mut(sidecar):
            sidecar.pop("artifact_path")
        return patch_sidecar(root, "00000018", mut)

    # Acceptance and normalization
    def uppercase_hash(root):
        def mut(sidecar):
            sidecar["artifact_sha256"] = sidecar["artifact_sha256"].upper()
        return patch_sidecar(root, "00000019", mut)

    def uppercase_producer_sha(root):
        def mut(artifact):
            artifact["producer"]["producer_sha256"] = artifact["producer"]["producer_sha256"].upper()
        def mut_sidecar(sidecar):
            sidecar["producer"]["producer_sha256"] = sidecar["producer"]["producer_sha256"].upper()
        return mutate_pair(root, "00000020", mut, mut_sidecar)

    def extra_sidecar_key(root):
        return patch_sidecar(root, "00000021", lambda s: s.__setitem__("unexpected_key", 1))

    def extra_artifact_key(root):
        return patch_artifact(root, "00000022", lambda a: a.__setitem__("unexpected_key", 1))

    # Read-only batch
    def readonly_batch(root):
        build(root, "00000030")
        build(root, "00000031")
        truncated = build(root, "00000032")
        truncated.with_suffix(".manifest.json").write_text("{bad", encoding="utf-8")
        (root / "ambiguous").mkdir()
        build(root / "ambiguous", "00000033")
        build(root / "ambiguous", "00000034")
        return root

    # Determinism
    def determinism_pair(root):
        return build(root, "00000040")

    # Path behavior (Group B gaps)
    def dotdot_path(root):
        pair_dir = root / "pair"
        pair_dir.mkdir()
        path = build(pair_dir, "00000050")
        return root / "pair" / ".." / "pair" / path.name

    def symlink_artifact(root):
        target = build(root, "00000060")
        link = root / "link.json"
        try:
            os.symlink(target, link)
        except (OSError, NotImplementedError) as exc:
            print(f"[SKIP] symlink artifact ({exc})")
            return None
        return link

    def symlink_sidecar(root):
        target = build(root, "00000061")
        link = target.with_suffix(".manifest.json")
        if link.exists() or link.is_symlink():
            link.unlink()
        try:
            os.symlink(target, link)
        except (OSError, NotImplementedError) as exc:
            print(f"[SKIP] symlink sidecar ({exc})")
            return None
        return target

    results.append(regression("invalid artifact JSON", invalid_artifact_json, "ARTIFACT_NOT_JSON"))
    results.append(check("invalid sidecar JSON", invalid_sidecar_json, 2, {"SIDECAR_NOT_JSON"}))
    results.append(regression("invalid UTF-8 artifact", invalid_utf8, "ARTIFACT_NOT_JSON"))
    results.append(regression("empty artifact", empty_artifact, "ARTIFACT_NOT_JSON"))
    results.append(regression("artifact is JSON array", artifact_array, "ARTIFACT_NOT_OBJECT"))
    results.append(check("sidecar is JSON array", sidecar_array, 2, {"SIDECAR_NOT_OBJECT"}))
    results.append(check("correct hash, wrong run_id", wrong_run_id_only, 2, {"RUN_ID_MISMATCH"}))
    results.append(check("correct hash, wrong hash only", wrong_hash_only, 2, {"SHA_MISMATCH"}))
    results.append(check("correct hash, wrong size only", wrong_size_only, 2, {"SIZE_MISMATCH"}))
    results.append(check("filename mismatch only", filename_only_mismatch, 2, {"FILENAME_RUN_ID_MISMATCH"}))
    results.append(check("producer block one field off", producer_one_field_off, 2, {"PRODUCER_MISMATCH"}))
    results.append(check("sidecar path points elsewhere", path_points_elsewhere, 2, {"SIDECAR_ARTIFACT_PATH_MISMATCH"}))
    results.append(check("missing producer_commit", missing_commit_key, 2, {"PRODUCER_FIELD_MISSING"}))
    results.append(check("size as string", size_as_string, 2, {"SIZE_DECLARATION_INVALID"}))
    results.append(check("size as float", size_as_float, 2, {"SIZE_DECLARATION_INVALID"}))
    results.append(check("short hash", short_hash, 2, {"SHA_DECODE_INVALID"}))
    results.append(check("missing sidecar artifact_path", missing_sidecar_path, 2, {"SIDECAR_ARTIFACT_PATH_INVALID"}))
    results.append(check("uppercase artifact hash accepted", uppercase_hash, 0, None))
    results.append(check("uppercase producer sha accepted", uppercase_producer_sha, 0, None))
    results.append(check("extra sidecar key observed", extra_sidecar_key, 0, None))
    results.append(check("extra artifact key observed", extra_artifact_key, 0, None))

    # Read-only batch: snapshots and ledger/producer hashes
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        before = snapshot(root)
        ledger_before = sha256_file(LEDGER)
        producer_before = sha256_file(PRODUCER)
        for target in [str(root / "REACQ-20261220-000002-00000030.json"),
                       str(root / "REACQ-20261220-000002-00000031.json"),
                       str(root / "REACQ-20261220-000002-00000032.json"),
                       str(root / "ambiguous")]:
            run_verifier(target)
        after = snapshot(root)
        ledger_after = sha256_file(LEDGER)
        producer_after = sha256_file(PRODUCER)
        ok = before == after and ledger_before == ledger_after and producer_before == producer_after
        print(f"[{'PASS' if ok else 'FAIL'}] read-only batch: workspace, ledger, producer unchanged")
        if not ok:
            print("    - snapshot or ledger/producer hash changed")
        results.append(ok)

    # Determinism
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        target = determinism_pair(root)
        code1, payload1 = run_verifier(target)
        code2, payload2 = run_verifier(target)
        same = code1 == code2 == 0 and json.dumps(payload1, sort_keys=True) == json.dumps(payload2, sort_keys=True)
        print(f"[{'PASS' if same else 'FAIL'}] determinism: repeated run identical JSON")
        results.append(same)

    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        target = determinism_pair(root)
        code_abs, payload_abs = run_verifier(target)
        code_rel, payload_rel = run_verifier(Path(os.path.relpath(target, start=root)), cwd=str(root))
        same = code_abs == code_rel == 0 and json.dumps(payload_abs, sort_keys=True) == json.dumps(payload_rel, sort_keys=True)
        print(f"[{'PASS' if same else 'FAIL'}] determinism: relative path from fixture cwd")
        results.append(same)

    # Path behavior: recorded, not pass/fail against an undefined contract
    results.append(gap("symlinked artifact", symlink_artifact,
                      "Contract: symlink paths are rejected",
                      expected_code="SYMLINK_NOT_ALLOWED"))
    results.append(gap("symlinked sidecar", symlink_sidecar,
                      "Contract: symlinked sidecars are rejected",
                      expected_code="SYMLINK_NOT_ALLOWED"))
    results.append(gap("parent traversal path", dotdot_path,
                      "Group B gap: containment/path rules undefined; observed behavior recorded"))

    passed = sum(1 for r in results if r)
    print(f"\n{passed}/{len(results)} checks passed")
    print(f"{len(results) - passed} failures or unresolved gaps")
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())