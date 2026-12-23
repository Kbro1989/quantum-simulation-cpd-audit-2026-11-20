#!/usr/bin/env python3
"""Test-only validation for scripts/verify_reacq_pair.py.

Builds synthetic artifact/sidecar pairs in temporary directories and asserts the
verifier's exit codes, reason codes, and check accounting. No producer execution,
no hardware probes, and no writes by the verifier.

This tests verifier logic only. It does not establish a genuine hardware reacquisition.
Synthetic acceptance cases are labeled as such in their names.
"""

import builtins
import ctypes
import hashlib
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

VERIFIER = Path(__file__).resolve().parent.parent / "scripts" / "verify_reacq_pair.py"
HISTORICAL = Path(__file__).resolve().parent.parent / "forward" / "hw_telemetry" / "reacquisitions"
SCHEMA = "quantumlab-reacquisition-manifest-1.0"
BASE_RUN = "REACQ-20261220-000001"


class NotExecutable(Exception):
    pass


NOT_EXECUTABLE = []


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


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


def resync(artifact_path):
    sidecar_path = artifact_path.with_suffix(".manifest.json")
    sidecar = json.loads(sidecar_path.read_text(encoding="utf-8"))
    sidecar["artifact_sha256"] = sha256_bytes(artifact_path.read_bytes())
    sidecar["artifact_size_bytes"] = artifact_path.stat().st_size
    sidecar_path.write_text(json.dumps(sidecar, indent=2) + "\n", encoding="utf-8")


def build(root, suffix, filename_suffix=None, artifact_raw=None, sidecar_raw=None):
    run_id = f"{BASE_RUN}-{suffix}"
    filename_suffix = filename_suffix or suffix
    filename = f"{BASE_RUN}-{filename_suffix}.json"
    artifact_path = root / filename
    sidecar_path = artifact_path.with_suffix(".manifest.json")

    if artifact_raw is None:
        artifact = {
            "run_id": run_id,
            "producer": producer_block(run_id),
            "measurements": {"cpu": {"state": "ok"}},
        }
        artifact_raw = json.dumps(artifact, indent=2) + "\n"
    artifact_path.write_text(artifact_raw, encoding="utf-8")

    if sidecar_raw is None:
        sidecar = {
            "schema": SCHEMA,
            "run_id": run_id,
            "producer": json.loads(artifact_raw)["producer"],
            "artifact_path": str(artifact_path.resolve()),
            "artifact_sha256": sha256_bytes(artifact_path.read_bytes()),
            "artifact_size_bytes": artifact_path.stat().st_size,
        }
        sidecar_raw = json.dumps(sidecar, indent=2) + "\n"
    sidecar_path.write_text(sidecar_raw, encoding="utf-8")
    return artifact_path


def mutate(root, suffix, artifact_mutator, sidecar_mutator=None, filename_suffix=None):
    artifact_path = build(root, suffix, filename_suffix=filename_suffix)
    artifact = json.loads(artifact_path.read_text(encoding="utf-8"))
    sidecar_path = artifact_path.with_suffix(".manifest.json")
    sidecar = json.loads(sidecar_path.read_text(encoding="utf-8"))
    artifact_mutator(artifact)
    if sidecar_mutator is not None:
        sidecar_mutator(sidecar)
    artifact_path.write_text(json.dumps(artifact, indent=2) + "\n", encoding="utf-8")
    sidecar["artifact_path"] = str(artifact_path.resolve())
    sidecar_path.write_text(json.dumps(sidecar, indent=2) + "\n", encoding="utf-8")
    resync(artifact_path)
    return artifact_path


def snapshot(root):
    result = {}
    for path in sorted(root.rglob("*")):
        if path.is_file():
            result[str(path.relative_to(root))] = (
                path.stat().st_size,
                sha256_bytes(path.read_bytes()),
            )
    return result


def run_verifier(target):
    proc = subprocess.run(
        [sys.executable, str(VERIFIER), str(target)],
        capture_output=True,
        text=True,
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
        try:
            target = setup(root)
        except NotExecutable as exc:
            print(f"[NOT EXECUTABLE] {name}: {exc}")
            NOT_EXECUTABLE.append(name)
            return None
        if target is None:
            print(f"[NOT EXECUTABLE] {name}: setup returned no target")
            NOT_EXECUTABLE.append(name)
            return None
        before = snapshot(root)
        code, payload = run_verifier(target)
        after = snapshot(root)

        problems = []
        if code != expected_code:
            problems.append(f"exit {code} != {expected_code}")
        if expected_codes is not None:
            reasons = {r.get("code") for r in (payload or {}).get("reasons", [])}
            if not (expected_codes & reasons):
                problems.append(f"none of {sorted(expected_codes)} in {sorted(reasons)}")
        if forbidden_codes:
            reasons = {r.get("code") for r in (payload or {}).get("reasons", [])}
            if forbidden_codes & reasons:
                problems.append(f"unexpected codes {sorted(forbidden_codes & reasons)}")
        if before != after:
            problems.append("verifier modified the workspace")
        counts = (payload or {}).get("counts")
        if counts is not None:
            if counts["total"] != len(payload.get("checks", [])):
                problems.append("counts.total != len(checks)")
            if counts["total"] != counts["passed"] + counts["failed"] + counts["not_evaluable"]:
                problems.append("counts do not sum to total")

        print(f"[{'PASS' if not problems else 'FAIL'}] {name} "
              f"(exit {code}, expected {expected_code})")
        for problem in problems:
            print(f"    - {problem}")
        return not problems


def valid(root, suffix="00000001"):
    return build(root, suffix)


def valid_in_directory(root, suffix="00000002"):
    pair_dir = root / "pair"
    pair_dir.mkdir()
    return build(pair_dir, suffix)


def truncated_sidecar(root, suffix="00000003"):
    path = build(root, suffix)
    sidecar_path = path.with_suffix(".manifest.json")
    sidecar_path.write_bytes(sidecar_path.read_bytes()[:20])
    return path


def sidecar_missing_hash(root, suffix="00000004"):
    def mutate(sidecar):
        sidecar.pop("artifact_sha256")
    return mutate_pair(root, suffix, lambda artifact: None, mutate, resync_hashes=False)


def sidecar_wrong_hash(root, suffix="00000005"):
    def mutate(sidecar):
        sidecar["artifact_sha256"] = "0" * 64
    return mutate_pair(root, suffix, lambda artifact: None, mutate, resync_hashes=False)


def sidecar_malformed_hash(root, suffix="00000006"):
    def mutate(sidecar):
        sidecar["artifact_sha256"] = "xyz"
    return mutate_pair(root, suffix, lambda artifact: None, mutate, resync_hashes=False)


def artifact_tampered(root, suffix="00000007"):
    path = build(root, suffix)
    with open(path, "ab") as handle:
        handle.write(b" ")
    return path


def run_id_mismatch(root, suffix="00000008"):
    def mutate(sidecar):
        sidecar["run_id"] = "REACQ-OTHER-000000-00000000"
    return mutate_pair(root, suffix, lambda artifact: None, mutate)


def filename_mismatch(root, suffix="00000009"):
    return build(root, suffix, filename_suffix="deadbeef")


def missing_producer_field(root, suffix="00000010"):
    def drop(artifact):
        artifact["producer"].pop("python_version")
    def drop_sidecar(sidecar):
        sidecar["producer"].pop("python_version")
    return mutate_pair(root, suffix, drop, drop_sidecar)


def producer_sha_malformed(root, suffix="00000011"):
    def break_artifact(artifact):
        artifact["producer"]["producer_sha256"] = "ab" * 31
    def break_sidecar(sidecar):
        sidecar["producer"]["producer_sha256"] = "ab" * 31
    return mutate_pair(root, suffix, break_artifact, break_sidecar)


def duplicate_artifact_keys(root, suffix="00000012"):
    run_id = f"{BASE_RUN}-{suffix}"
    raw = (
        "{\n"
        f'  "run_id": "{run_id}",\n'
        f'  "run_id": "{run_id}",\n'
        f'  "producer": {json.dumps(producer_block(run_id), indent=4)},\n'
        '  "measurements": {"cpu": {"state": "ok"}}\n'
        "}\n"
    )
    return build(root, suffix, artifact_raw=raw)


def duplicate_sidecar_keys(root, suffix="00000013"):
    path = build(root, suffix)
    sidecar_path = path.with_suffix(".manifest.json")
    sidecar = json.loads(sidecar_path.read_text(encoding="utf-8"))
    text = json.dumps(sidecar, indent=2)
    needle = f'"schema": "{SCHEMA}"'
    text = text.replace(needle, needle + ",\n  " + needle, 1)
    sidecar_path.write_text(text + "\n", encoding="utf-8")
    return path


def manifest_as_input(root, suffix="00000014"):
    path = build(root, suffix)
    return path.with_suffix(".manifest.json")


def missing_input(root):
    return root / "does_not_exist.json"


def ambiguous_directory(root):
    build(root, "00000015")
    build(root, "00000016")
    return root


def empty_directory(root):
    (root / "empty").mkdir()
    return root / "empty"


def historical_032246(root):
    path = HISTORICAL / "REACQ-20261215-032246-c7ecdd5f.json"
    return path if path.exists() else None


def historical_040335(root):
    path = HISTORICAL / "REACQ-20261215-040335-3d001fb5.json"
    return path if path.exists() else None


def historical_040749(root):
    path = HISTORICAL / "REACQ-20261215-040749-7a831bd2.json"
    return path if path.exists() else None


def mutate_pair(root, suffix, artifact_mutator, sidecar_mutator=None, filename_suffix=None,
                resync_hashes=True):
    artifact_path = build(root, suffix, filename_suffix=filename_suffix)
    artifact = json.loads(artifact_path.read_text(encoding="utf-8"))
    sidecar_path = artifact_path.with_suffix(".manifest.json")
    sidecar = json.loads(sidecar_path.read_text(encoding="utf-8"))
    artifact_mutator(artifact)
    if sidecar_mutator is not None:
        sidecar_mutator(sidecar)
    artifact_path.write_text(json.dumps(artifact, indent=2) + "\n", encoding="utf-8")
    sidecar["artifact_path"] = str(artifact_path.resolve())
    sidecar_path.write_text(json.dumps(sidecar, indent=2) + "\n", encoding="utf-8")
    if resync_hashes:
        resync(artifact_path)
    return artifact_path


def symlink_to(link, target):
    try:
        os.symlink(target, link)
    except (OSError, NotImplementedError) as exc:
        raise NotExecutable(f"cannot create symlink: {exc}")


def symlink_artifact(root, suffix="00000101"):
    path = build(root, suffix)
    links = root / "links"
    links.mkdir()
    link = links / path.name
    symlink_to(link, path)
    return link


def symlink_sidecar(root, suffix="00000102"):
    path = build(root, suffix)
    sidecar = path.with_suffix(".manifest.json")
    store = root / "sidecars"
    store.mkdir()
    copied = store / sidecar.name
    copied.write_bytes(sidecar.read_bytes())
    sidecar.unlink()
    symlink_to(sidecar, copied)
    return path


def symlink_intermediate(root, suffix="00000103"):
    real = root / "real"
    real.mkdir()
    path = build(real, suffix)
    links = root / "links"
    symlink_to(links, real)
    return links / path.name


def symlink_directory_input(root, suffix="00000104"):
    real = root / "real"
    real.mkdir()
    build(real, suffix)
    links = root / "linkdir"
    symlink_to(links, real)
    return links


def directory_mixed_symlink(root, suffix="00000105"):
    path = build(root, suffix)
    link = root / f"link-{suffix}.json"
    symlink_to(link, path)
    return root


def directory_symlink_only(root, suffix="00000106"):
    real = root / "real"
    real.mkdir()
    path = build(real, suffix)
    incoming = root / "in"
    incoming.mkdir()
    link = incoming / path.name
    symlink_to(link, path)
    return incoming


def directory_no_json(root, suffix="00000107"):
    target = root / "only-text"
    target.mkdir()
    (target / "notes.txt").write_text("not json\n", encoding="utf-8")
    return target


def invalid_utf8_artifact(root, suffix="00000110"):
    path = build(root, suffix)
    path.write_bytes(b"\xff\xfe{}")
    resync(path)
    return path


def invalid_utf8_sidecar(root, suffix="00000111"):
    path = build(root, suffix)
    path.with_suffix(".manifest.json").write_bytes(b"\xff\xfe{}")
    return path


def empty_artifact(root, suffix="00000112"):
    path = build(root, suffix)
    path.write_bytes(b"")
    resync(path)
    return path


def empty_sidecar(root, suffix="00000113"):
    path = build(root, suffix)
    path.with_suffix(".manifest.json").write_bytes(b"")
    return path


def array_artifact(root, suffix="00000114"):
    path = build(root, suffix)
    path.write_text("[]\n", encoding="utf-8")
    resync(path)
    return path


def array_sidecar(root, suffix="00000115"):
    path = build(root, suffix)
    path.with_suffix(".manifest.json").write_text("[]\n", encoding="utf-8")
    return path


def junction_case(root, suffix="00000116"):
    path = build(root, suffix)
    link = root / "junction.json"
    if os.name != "nt":
        raise NotExecutable("junction test is Windows-only")
    ok = ctypes.windll.kernel32.CreateSymbolicLinkW(str(link), str(path), 0x2)
    if not ok:
        raise NotExecutable("cannot create junction (privilege or API failure)")
    return link


def fifo_artifact(root, suffix="00000117"):
    if os.name == "nt":
        raise NotExecutable("FIFO test is POSIX-only")
    build(root, suffix)
    os.mkfifo(root / "pipe.json")
    return root / "pipe.json"


def single_read_test():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        artifact = build(root, "00000200")
        sidecar = artifact.with_suffix(".manifest.json")
        spec = importlib.util.spec_from_file_location("verifier_under_test", VERIFIER)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        real_open = builtins.open
        counts = {"artifact": 0, "sidecar": 0}
        artifact_abs = os.path.abspath(str(artifact))
        sidecar_abs = os.path.abspath(str(sidecar))

        def counting_open(file, *args, **kwargs):
            absolute = os.path.abspath(str(file))
            if absolute == artifact_abs:
                counts["artifact"] += 1
            elif absolute == sidecar_abs:
                counts["sidecar"] += 1
            return real_open(file, *args, **kwargs)

        builtins.open = counting_open
        try:
            admissible, checks, reasons, verified, counts_out = module.verify(artifact)
        finally:
            builtins.open = real_open
        if not admissible:
            return False
        if counts["artifact"] != 1 or counts["sidecar"] != 1:
            return False
        if verified["artifact_sha256"] != sha256_bytes(artifact.read_bytes()):
            return False
        return True


def directory_policy_test():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        artifact = build(root, "00000201")
        link = root / "link.json"
        symlink_to(link, artifact)
        code, payload = run_verifier(root)
        if code != 0:
            return False
        excluded = (payload.get("path_policy") or {}).get("excluded") or []
        return any(
            entry["path"].endswith("link.json")
            and entry["reason"] == "SYMLINK_NOT_ALLOWED"
            for entry in excluded
        )


CASES = [
    ("SYNTHETIC_VERIFIER_ACCEPTANCE valid pair", valid, 0, None),
    ("SYNTHETIC_VERIFIER_ACCEPTANCE valid pair in directory", valid_in_directory, 0, None),
    ("truncated sidecar", truncated_sidecar, 2, {"SIDECAR_NOT_JSON"}),
    ("sidecar missing artifact_sha256", sidecar_missing_hash, 2, {"SHA_DECLARATION_MISSING"}),
    ("sidecar wrong artifact_sha256", sidecar_wrong_hash, 2, {"SHA_MISMATCH"}),
    ("sidecar malformed artifact_sha256", sidecar_malformed_hash, 2, {"SHA_DECODE_INVALID"}),
    ("tampered artifact", artifact_tampered, 2, {"SHA_MISMATCH", "SIZE_MISMATCH"}),
    ("run_id mismatch", run_id_mismatch, 2, {"RUN_ID_MISMATCH"}),
    ("filename/run_id mismatch", filename_mismatch, 2, {"FILENAME_RUN_ID_MISMATCH"}),
    ("missing producer field", missing_producer_field, 2, {"PRODUCER_FIELD_MISSING"}),
    ("producer_sha256 malformed", producer_sha_malformed, 2, {"PRODUCER_SHA_FORMAT"}),
    ("duplicate artifact keys", duplicate_artifact_keys, 2, {"DUPLICATE_KEYS"}),
    ("duplicate sidecar keys", duplicate_sidecar_keys, 2, {"SIDECAR_DUPLICATE_KEYS"}),
    ("manifest path as input", manifest_as_input, 3, None),
    ("missing path", missing_input, 3, None),
    ("ambiguous directory", ambiguous_directory, 3, None),
    ("empty directory", empty_directory, 3, {"NO_ARTIFACT_IN_DIRECTORY"}),
    ("historical 032246 negative control", historical_032246, 2,
     {"FILENAME_RUN_ID_MISMATCH", "HISTORICAL_STRUCTURE"}),
    ("historical 040335 no sidecar", historical_040335, 2, {"SIDECAR_MISSING"}),
    ("historical 040749 conforming identity, no sidecar", historical_040749, 2,
     {"SIDECAR_MISSING"}, {"FILENAME_RUN_ID_MISMATCH"}),
    ("invalid UTF-8 artifact", invalid_utf8_artifact, 2, {"ARTIFACT_NOT_JSON"}),
    ("invalid UTF-8 sidecar", invalid_utf8_sidecar, 2, {"SIDECAR_NOT_JSON"}),
    ("empty artifact", empty_artifact, 2, {"ARTIFACT_NOT_JSON"}),
    ("empty sidecar", empty_sidecar, 2, {"SIDECAR_NOT_JSON"}),
    ("JSON array artifact", array_artifact, 2, {"ARTIFACT_NOT_OBJECT"}),
    ("JSON array sidecar", array_sidecar, 2, {"SIDECAR_NOT_OBJECT"}),
    ("symlinked artifact", symlink_artifact, 2, {"SYMLINK_NOT_ALLOWED"}),
    ("symlinked sidecar", symlink_sidecar, 2, {"SYMLINK_NOT_ALLOWED"}),
    ("symlinked intermediate directory", symlink_intermediate, 2,
     {"SYMLINK_NOT_ALLOWED"}),
    ("symlinked directory input", symlink_directory_input, 2,
     {"SYMLINK_NOT_ALLOWED"}),
    ("directory one regular plus symlink", directory_mixed_symlink, 0, None),
    ("directory only symlinked candidate", directory_symlink_only, 2,
     {"SYMLINK_NOT_ALLOWED"}),
    ("directory with no JSON candidates", directory_no_json, 3,
     {"NO_ARTIFACT_IN_DIRECTORY"}),
    ("Windows junction where supported", junction_case, 2,
     {"SYMLINK_NOT_ALLOWED"}),
    ("FIFO artifact (POSIX only)", fifo_artifact, 2, {"NOT_A_REGULAR_FILE"}),
]


def main():
    results = []
    for case in CASES:
        name, setup, code, codes = case[0], case[1], case[2], case[3]
        forbidden = case[4] if len(case) > 4 else None
        results.append(check(name, setup, code, codes, forbidden))

    executed = [result for result in results if result is not None]
    passed = sum(1 for result in executed if result)
    failed = len(executed) - passed
    single = single_read_test()
    policy = directory_policy_test()

    print(f"\n{passed}/{len(executed)} executed passed, "
          f"{len(NOT_EXECUTABLE)} not executable")
    print(f"single-read open-count test: {'PASS' if single else 'FAIL'}")
    print(f"directory path_policy exclusion test: {'PASS' if policy else 'FAIL'}")
    if NOT_EXECUTABLE:
        print("not executable cases:")
        for name in NOT_EXECUTABLE:
            print(f"  - {name}")
    if not single or not policy:
        failed += 1
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())