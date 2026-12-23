#!/usr/bin/env python3
"""Independent admissibility verifier for a REACQ artifact and its sidecar.

The verifier reads each document's bytes once, parses those bytes, hashes those
bytes, and takes the size as the length of those bytes. It does not reopen a
document for hashing or use a separate stat result as the authoritative size.

Filesystem policy:
  - Any symlink or Windows reparse point in an artifact or sidecar path,
    including intermediate components, rejects the pair with SYMLINK_NOT_ALLOWED.
  - A path whose reparse state cannot be inspected rejects with
    REPARSE_NOT_EVALUABLE.
  - Inputs must be regular files, established with fstat on the opened handle.
    Non-regular inputs are rejected with NOT_A_REGULAR_FILE.

Directory handling:
  - No JSON candidates: NO_ARTIFACT_IN_DIRECTORY, exit 3.
  - JSON candidates exist but all are symlinks/reparse points: SYMLINK_NOT_ALLOWED,
    exit 2.
  - Multiple regular candidates: USAGE_AMBIGUOUS, exit 3.
  - One regular candidate plus symlinks or non-regular entries: select the regular
    candidate and report exclusions in path_policy.

Read-only: files are opened for reading only. No writes, renames, deletes, or
ledger access. No producer imports. No hardware imports or probing.

Exit codes: 0 admissible, 2 inadmissible, 3 usage error.
"""

import argparse
import ctypes
import hashlib
import json
import os
import re
import stat
import sys
from pathlib import Path

SUPPORTED_SCHEMA = "quantumlab-reacquisition-manifest-1.0"

CURRENT_CONTRACT_KEYS = (
    "schema",
    "run_id",
    "producer",
    "artifact_sha256",
    "artifact_size_bytes",
    "artifact_path",
)
HISTORICAL_MARKERS = ("artifact", "producer_identity")

REQUIRED_PRODUCER_FIELDS = (
    "producer_path",
    "producer_sha256",
    "producer_size_bytes",
    "producer_mtime",
    "producer_version",
    "python_executable",
    "python_version",
    "run_id",
    "started_at_utc",
    "started_at_monotonic_s",
)
KEYS_MUST_EXIST = REQUIRED_PRODUCER_FIELDS + ("producer_commit",)

FILENAME_RE = re.compile(r"^REACQ-\d{8}-\d{6}-([0-9a-fA-F]{8})\.json$")
HEX64_RE = re.compile(r"^[0-9a-fA-F]{64}$")

FILE_ATTRIBUTE_REPARSE_POINT = 0x00000400
FILE_FLAG_BACKUP_SEMANTICS = 0x02000000
FILE_READ_ATTRIBUTES = 0x00000080
OPEN_EXISTING = 3
FSCTL_GET_REPARSE_POINT = 0x000900A8
REPARSE_TAG_SYMLINK = 0xA000000C
REPARSE_TAG_MOUNT_POINT = 0xA0000003
INVALID_HANDLE_VALUE = ctypes.c_void_p(-1).value

if os.name == "nt":
    _kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    _kernel32.GetFileAttributesW.argtypes = [ctypes.c_wchar_p]
    _kernel32.GetFileAttributesW.restype = ctypes.c_ulong
    _kernel32.CreateFileW.argtypes = [
        ctypes.c_wchar_p,
        ctypes.c_ulong,
        ctypes.c_ulong,
        ctypes.c_void_p,
        ctypes.c_ulong,
        ctypes.c_ulong,
        ctypes.c_void_p,
    ]
    _kernel32.CreateFileW.restype = ctypes.c_void_p
    _kernel32.DeviceIoControl.argtypes = [
        ctypes.c_void_p,
        ctypes.c_ulong,
        ctypes.c_void_p,
        ctypes.c_ulong,
        ctypes.c_void_p,
        ctypes.c_ulong,
        ctypes.POINTER(ctypes.c_ulong),
        ctypes.c_void_p,
    ]
    _kernel32.DeviceIoControl.restype = ctypes.c_long
    _kernel32.CloseHandle.argtypes = [ctypes.c_void_p]
    _kernel32.CloseHandle.restype = ctypes.c_long
else:
    _kernel32 = None


def parse_json(raw):
    duplicates = []

    def hook(pairs):
        obj = {}
        for key, value in pairs:
            if key in obj:
                duplicates.append(key)
            obj[key] = value
        return obj

    return json.loads(raw, object_pairs_hook=hook), duplicates


def _windows_reparse(path):
    attrs = _kernel32.GetFileAttributesW(str(path))
    if attrs == 0xFFFFFFFF:
        error = ctypes.get_last_error()
        return "unknown", f"GetFileAttributesW failed: {error}"
    if not attrs & FILE_ATTRIBUTE_REPARSE_POINT:
        return None, None

    handle = _kernel32.CreateFileW(
        str(path),
        0,
        FILE_READ_ATTRIBUTES,
        None,
        OPEN_EXISTING,
        FILE_FLAG_BACKUP_SEMANTICS,
        None,
    )
    if handle == INVALID_HANDLE_VALUE:
        return "reparse", "reparse point (handle unavailable)"
    try:
        buffer = ctypes.create_string_buffer(16384)
        returned = ctypes.c_ulong(0)
        ok = _kernel32.DeviceIoControl(
            handle,
            FSCTL_GET_REPARSE_POINT,
            None,
            0,
            buffer,
            ctypes.sizeof(buffer),
            ctypes.byref(returned),
            None,
        )
        if not ok:
            return "reparse", "reparse point (tag unavailable)"
        tag = ctypes.cast(buffer, ctypes.POINTER(ctypes.c_ulong))[0]
        if tag == REPARSE_TAG_SYMLINK:
            return "reparse", "symlink"
        if tag == REPARSE_TAG_MOUNT_POINT:
            return "reparse", "junction"
        return "reparse", f"reparse tag {tag:#x}"
    finally:
        _kernel32.CloseHandle(handle)


def _path_reparse_status(path):
    absolute = os.path.abspath(path)
    drive, tail = os.path.splitdrive(absolute)
    current = drive + os.sep
    for part in tail.split(os.sep):
        if part in ("", "."):
            continue
        current = os.path.join(current, part)
        if os.name == "nt":
            kind, detail = _windows_reparse(current)
        else:
            kind = "reparse" if os.path.islink(current) else None
            detail = "symlink" if kind else None
        if kind == "unknown":
            return "unknown", detail
        if kind == "reparse":
            return "reparse", detail
    return None, None


def read_document(path):
    result = {
        "path": str(path),
        "ok": False,
        "obj": None,
        "duplicates": [],
        "error": None,
        "detail": None,
        "sha256": None,
        "size_bytes": None,
    }

    try:
        lst = os.lstat(path)
    except FileNotFoundError:
        result["error"] = "MISSING"
        return result
    except OSError as exc:
        result["error"] = "STAT_FAILED"
        result["detail"] = f"{type(exc).__name__}: {exc}"
        return result

    reparse, detail = _path_reparse_status(path)
    if reparse == "reparse":
        result["error"] = "SYMLINK_NOT_ALLOWED"
        result["detail"] = detail
        return result
    if reparse == "unknown":
        result["error"] = "REPARSE_NOT_EVALUABLE"
        result["detail"] = detail
        return result
    if not stat.S_ISREG(lst.st_mode):
        result["error"] = "NOT_A_REGULAR_FILE"
        return result

    try:
        with open(path, "rb") as handle:
            if not stat.S_ISREG(os.fstat(handle.fileno()).st_mode):
                result["error"] = "NOT_A_REGULAR_FILE"
                return result
            raw = handle.read()
    except OSError as exc:
        result["error"] = "READ_FAILED"
        result["detail"] = f"{type(exc).__name__}: {exc}"
        return result

    result["sha256"] = hashlib.sha256(raw).hexdigest()
    result["size_bytes"] = len(raw)

    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        result["error"] = "NOT_JSON"
        result["detail"] = f"UnicodeDecodeError: {exc}"
        return result

    try:
        obj, duplicates = parse_json(text)
    except json.JSONDecodeError as exc:
        result["error"] = "NOT_JSON"
        result["detail"] = f"JSONDecodeError: {exc}"
        return result

    result["duplicates"] = duplicates
    if not isinstance(obj, dict):
        result["error"] = "NOT_OBJECT"
        return result

    result["ok"] = True
    result["obj"] = obj
    return result


def sidecar_path_for(artifact_path):
    return artifact_path.with_suffix(".manifest.json")


def prepare_input(raw):
    path = Path(raw).expanduser()
    if not path.exists():
        return {"kind": "usage", "code": "ARTIFACT_MISSING",
                "detail": f"no such file or directory: {path}"}

    if path.is_dir():
        reparse, detail = _path_reparse_status(path)
        if reparse == "reparse":
            return {"kind": "policy", "code": "SYMLINK_NOT_ALLOWED",
                    "detail": detail, "input": str(path.resolve())}
        if reparse == "unknown":
            return {"kind": "policy", "code": "REPARSE_NOT_EVALUABLE",
                    "detail": detail, "input": str(path.resolve())}
        try:
            entries = list(path.iterdir())
        except OSError as exc:
            return {"kind": "usage", "code": "ARTIFACT_MISSING",
                    "detail": f"{type(exc).__name__}: {exc}"}
        candidates = [
            entry for entry in entries
            if entry.is_file()
            and entry.suffix == ".json"
            and not entry.name.endswith(".manifest.json")
        ]
        regular, symlinks, other = [], [], []
        for entry in candidates:
            try:
                st = os.lstat(entry)
            except OSError:
                other.append(entry)
                continue
            if stat.S_ISLNK(st.st_mode):
                symlinks.append(entry)
                continue
            reparse, detail = _path_reparse_status(entry)
            if reparse == "reparse":
                symlinks.append(entry)
                continue
            if reparse == "unknown":
                return {"kind": "policy", "code": "REPARSE_NOT_EVALUABLE",
                        "detail": detail, "input": str(entry)}
            if stat.S_ISREG(st.st_mode):
                regular.append(entry)
            else:
                other.append(entry)

        exclusions = (
            [{"path": str(entry), "reason": "SYMLINK_NOT_ALLOWED"} for entry in symlinks]
            + [{"path": str(entry), "reason": "NOT_A_REGULAR_FILE"} for entry in other]
        )
        if len(regular) == 1:
            policy = {
                "input": str(path.resolve()),
                "selected": str(regular[0].resolve()),
                "excluded": exclusions,
                "reparse": None,
            }
            return {"kind": "file", "path": regular[0], "path_policy": policy}
        if len(regular) == 0:
            if symlinks:
                return {
                    "kind": "policy",
                    "code": "SYMLINK_NOT_ALLOWED",
                    "detail": "all JSON candidates are symlinks or reparse points",
                    "input": str(path.resolve()),
                    "exclusions": exclusions,
                }
            return {"kind": "usage", "code": "NO_ARTIFACT_IN_DIRECTORY",
                    "detail": f"no artifact JSON in directory: {path}"}
        return {"kind": "usage", "code": "USAGE_AMBIGUOUS",
                "detail": f"expected one artifact JSON, found {len(regular)} in {path}"}

    if path.name.endswith(".manifest.json"):
        return {"kind": "usage", "code": "USAGE_IS_SIDECAR",
                "detail": f"pass the artifact, not its sidecar: {path}"}
    policy = {
        "input": str(path.resolve()),
        "selected": str(path.resolve()),
        "excluded": [],
        "reparse": None,
    }
    return {"kind": "file", "path": path, "path_policy": policy}


def verify(artifact_path, path_policy=None):
    checks = []
    reasons = []
    counter = {"n": 0}

    def add(name, state, code=None, detail=None):
        counter["n"] += 1
        entry = {"id": counter["n"], "check": name, "state": state}
        if code:
            entry["code"] = code
        if detail:
            entry["detail"] = detail
        checks.append(entry)
        if state == "failed":
            reasons.append({"check_id": counter["n"], "code": code, "detail": detail})

    artifact_info = read_document(artifact_path)
    sidecar_info = read_document(sidecar_path_for(artifact_path))
    artifact_ok = artifact_info["ok"]
    sidecar_ok = sidecar_info["ok"]

    if artifact_info["error"] == "MISSING":
        add("artifact exists and parses as JSON", "failed", "ARTIFACT_MISSING",
            artifact_info["detail"] or str(artifact_path))
    elif artifact_info["error"] in (
        "SYMLINK_NOT_ALLOWED",
        "REPARSE_NOT_EVALUABLE",
        "NOT_A_REGULAR_FILE",
    ):
        add("artifact exists and parses as JSON", "failed",
            artifact_info["error"], artifact_info["detail"])
    elif artifact_info["error"] == "NOT_OBJECT":
        add("artifact exists and parses as JSON", "failed", "ARTIFACT_NOT_OBJECT",
            artifact_info["detail"])
    elif artifact_info["error"]:
        add("artifact exists and parses as JSON", "failed", "ARTIFACT_NOT_JSON",
            artifact_info["detail"])
    else:
        add("artifact exists and parses as JSON", "passed")

    if sidecar_info["error"] == "MISSING":
        add("sidecar exists and parses as JSON", "failed", "SIDECAR_MISSING",
            sidecar_info["detail"] or str(sidecar_path_for(artifact_path)))
    elif sidecar_info["error"] in (
        "SYMLINK_NOT_ALLOWED",
        "REPARSE_NOT_EVALUABLE",
        "NOT_A_REGULAR_FILE",
    ):
        add("sidecar exists and parses as JSON", "failed",
            sidecar_info["error"], sidecar_info["detail"])
    elif sidecar_info["error"] == "NOT_OBJECT":
        add("sidecar exists and parses as JSON", "failed", "SIDECAR_NOT_OBJECT",
            sidecar_info["detail"])
    elif sidecar_info["error"]:
        add("sidecar exists and parses as JSON", "failed", "SIDECAR_NOT_JSON",
            sidecar_info["detail"])
    else:
        add("sidecar exists and parses as JSON", "passed")

    if artifact_info["error"] in (None, "NOT_OBJECT"):
        if artifact_info["duplicates"]:
            add("artifact has no duplicate JSON keys", "failed", "DUPLICATE_KEYS",
                f"duplicate keys: {sorted(set(artifact_info['duplicates']))}")
        else:
            add("artifact has no duplicate JSON keys", "passed")
    else:
        add("artifact has no duplicate JSON keys", "not_evaluable",
            detail="artifact not decoded")

    if sidecar_info["error"] in (None, "NOT_OBJECT"):
        if sidecar_info["duplicates"]:
            add("sidecar has no duplicate JSON keys", "failed",
                "SIDECAR_DUPLICATE_KEYS",
                f"duplicate keys: {sorted(set(sidecar_info['duplicates']))}")
        else:
            add("sidecar has no duplicate JSON keys", "passed")
    else:
        add("sidecar has no duplicate JSON keys", "not_evaluable",
            detail="sidecar not decoded")

    if not artifact_ok:
        add("artifact filename matches run_id", "not_evaluable",
            detail="artifact not decoded")
    else:
        match = FILENAME_RE.match(artifact_path.name)
        run_id = artifact_info["obj"].get("run_id")
        if not match:
            add("artifact filename matches run_id", "not_evaluable",
                "NON_REACQ_FILENAME", artifact_path.name)
        elif not isinstance(run_id, str):
            add("artifact filename matches run_id", "failed", "RUN_ID_MISSING",
                repr(run_id))
        else:
            suffix = match.group(1).lower()
            embedded = run_id.rsplit("-", 1)[-1].lower()
            if embedded == suffix:
                add("artifact filename matches run_id", "passed")
            else:
                add("artifact filename matches run_id", "failed",
                    "FILENAME_RUN_ID_MISMATCH",
                    f"filename={suffix} run_id={embedded}")

    if not (artifact_ok and sidecar_ok):
        add("artifact and sidecar run_id match", "not_evaluable",
            detail="pair not decoded")
    else:
        artifact_run_id = artifact_info["obj"].get("run_id")
        sidecar_run_id = sidecar_info["obj"].get("run_id")
        if (isinstance(artifact_run_id, str)
                and isinstance(sidecar_run_id, str)
                and artifact_run_id == sidecar_run_id):
            add("artifact and sidecar run_id match", "passed")
        else:
            add("artifact and sidecar run_id match", "failed", "RUN_ID_MISMATCH",
                f"artifact={artifact_run_id!r} sidecar={sidecar_run_id!r}")

    if not (artifact_ok and sidecar_ok):
        add("producer identity blocks match", "not_evaluable",
            detail="pair not decoded")
    else:
        artifact_producer = artifact_info["obj"].get("producer")
        sidecar_producer = sidecar_info["obj"].get("producer")
        if (isinstance(artifact_producer, dict)
                and isinstance(sidecar_producer, dict)
                and artifact_producer == sidecar_producer):
            add("producer identity blocks match", "passed")
        else:
            add("producer identity blocks match", "failed", "PRODUCER_MISMATCH",
                "producer blocks differ or are missing")

    artifact_sha = artifact_info["sha256"]
    artifact_size = artifact_info["size_bytes"]
    sidecar_obj = sidecar_info["obj"] if sidecar_ok else None
    sidecar_sha = sidecar_obj.get("artifact_sha256") if sidecar_obj else None
    sidecar_size = sidecar_obj.get("artifact_size_bytes") if sidecar_obj else None

    if artifact_sha is None or not sidecar_ok:
        add("artifact SHA-256 matches the sidecar", "not_evaluable",
            detail="artifact or sidecar bytes unavailable")
    elif "artifact_sha256" not in sidecar_obj:
        add("artifact SHA-256 matches the sidecar", "failed",
            "SHA_DECLARATION_MISSING")
    elif not isinstance(sidecar_sha, str) or not HEX64_RE.match(sidecar_sha):
        add("artifact SHA-256 matches the sidecar", "failed", "SHA_DECODE_INVALID",
            repr(sidecar_sha))
    elif sidecar_sha.lower() != artifact_sha:
        add("artifact SHA-256 matches the sidecar", "failed", "SHA_MISMATCH",
            f"computed={artifact_sha} sidecar={sidecar_sha!r}")
    else:
        add("artifact SHA-256 matches the sidecar", "passed")

    if artifact_size is None or not sidecar_ok:
        add("artifact size matches the sidecar", "not_evaluable",
            detail="artifact or sidecar bytes unavailable")
    elif "artifact_size_bytes" not in sidecar_obj:
        add("artifact size matches the sidecar", "failed",
            "SIZE_DECLARATION_MISSING")
    elif type(sidecar_size) is not int:
        add("artifact size matches the sidecar", "failed",
            "SIZE_DECLARATION_INVALID", repr(sidecar_size))
    elif sidecar_size != artifact_size:
        add("artifact size matches the sidecar", "failed", "SIZE_MISMATCH",
            f"computed={artifact_size} sidecar={sidecar_size!r}")
    else:
        add("artifact size matches the sidecar", "passed")

    artifact_producer = (artifact_info["obj"].get("producer")
                         if artifact_ok else None)
    if not isinstance(artifact_producer, dict):
        add("producer_sha256 is present and well-formed", "not_evaluable",
            detail="producer block missing")
    else:
        producer_sha = artifact_producer.get("producer_sha256")
        if isinstance(producer_sha, str) and HEX64_RE.match(producer_sha):
            add("producer_sha256 is present and well-formed", "passed")
        else:
            add("producer_sha256 is present and well-formed", "failed",
                "PRODUCER_SHA_FORMAT", repr(producer_sha))

    if not isinstance(artifact_producer, dict):
        add("required producer identity fields are present", "not_evaluable",
            detail="producer block missing")
    else:
        missing = [key for key in KEYS_MUST_EXIST if key not in artifact_producer]
        nulled = [key for key in REQUIRED_PRODUCER_FIELDS
                  if artifact_producer.get(key) is None]
        if missing or nulled:
            add("required producer identity fields are present", "failed",
                "PRODUCER_FIELD_MISSING",
                f"missing={missing} null_required={nulled}")
        else:
            add("required producer identity fields are present", "passed")

    if not sidecar_ok:
        add("sidecar schema is supported", "not_evaluable",
            detail="sidecar not decoded")
    else:
        schema = sidecar_obj.get("schema")
        if schema != SUPPORTED_SCHEMA:
            add("sidecar schema is supported", "failed", "UNSUPPORTED_SCHEMA",
                repr(schema))
        elif any(key not in sidecar_obj for key in CURRENT_CONTRACT_KEYS):
            if any(marker in sidecar_obj for marker in HISTORICAL_MARKERS):
                add("sidecar schema is supported", "failed",
                    "HISTORICAL_STRUCTURE",
                    "schema label matches but the document uses the historical layout")
            else:
                add("sidecar schema is supported", "failed",
                    "INCOMPLETE_CONTRACT",
                    "schema label matches but required current keys are missing")
        else:
            add("sidecar schema is supported", "passed")

    if not sidecar_ok:
        add("sidecar artifact_path identifies the artifact", "not_evaluable",
            detail="sidecar not decoded")
    else:
        declared = sidecar_obj.get("artifact_path")
        if not isinstance(declared, str):
            add("sidecar artifact_path identifies the artifact", "failed",
                "SIDECAR_ARTIFACT_PATH_INVALID", repr(declared))
        else:
            try:
                matches = Path(declared).resolve() == artifact_path.resolve()
                path_error = None
            except OSError as exc:
                matches = False
                path_error = f"{type(exc).__name__}: {exc}"
            if path_error:
                add("sidecar artifact_path identifies the artifact", "failed",
                    "SIDECAR_ARTIFACT_PATH_UNRESOLVABLE", path_error)
            elif matches:
                add("sidecar artifact_path identifies the artifact", "passed")
            else:
                add("sidecar artifact_path identifies the artifact", "failed",
                    "SIDECAR_ARTIFACT_PATH_MISMATCH", repr(declared))

    passed = sum(1 for check in checks if check["state"] == "passed")
    failed = sum(1 for check in checks if check["state"] == "failed")
    not_evaluable = sum(1 for check in checks if check["state"] == "not_evaluable")
    counts = {
        "total": len(checks),
        "passed": passed,
        "failed": failed,
        "not_evaluable": not_evaluable,
    }
    admissible = failed == 0 and not_evaluable == 0

    verified = {
        "artifact_sha256": artifact_sha,
        "artifact_size_bytes": artifact_size,
        "sidecar_artifact_sha256": sidecar_sha,
        "sidecar_artifact_size_bytes": sidecar_size,
        "producer_sha256": (artifact_producer.get("producer_sha256")
                            if isinstance(artifact_producer, dict) else None),
        "run_id": (artifact_info["obj"].get("run_id") if artifact_ok else None),
    }
    return admissible, checks, reasons, verified, counts


class _ArgumentParser(argparse.ArgumentParser):
    def error(self, message):
        self.print_usage(sys.stderr)
        print(json.dumps({
            "status": "usage_error",
            "reasons": [{"code": "USAGE_INVALID", "detail": message}],
        }, indent=2), file=sys.stderr)
        raise SystemExit(3)


def _policy_report(prepared):
    return {
        "status": "inadmissible",
        "artifact": prepared.get("path") or prepared.get("input"),
        "sidecar": None,
        "path_policy": {
            "input": prepared.get("input"),
            "selected": None,
            "excluded": prepared.get("exclusions", []),
            "reparse": prepared["code"],
        },
        "checks": [{
            "id": 1,
            "check": "input path is symlink-free and a regular file",
            "state": "failed",
            "code": prepared["code"],
            "detail": prepared["detail"],
        }],
        "counts": {"total": 1, "passed": 0, "failed": 1, "not_evaluable": 0},
        "reasons": [{"check_id": 1, "code": prepared["code"],
                     "detail": prepared["detail"]}],
        "verified": {},
    }


def main(argv=None):
    parser = _ArgumentParser(
        description="Verify a REACQ artifact/sidecar pair (read-only)."
    )
    parser.add_argument("path",
                        help="artifact JSON file, or a directory containing exactly one artifact JSON")
    args = parser.parse_args(argv)

    prepared = prepare_input(args.path)
    if prepared["kind"] == "policy":
        print(json.dumps(_policy_report(prepared), indent=2))
        return 2
    if prepared["kind"] == "usage":
        print(json.dumps({
            "status": "usage_error",
            "reasons": [{"code": prepared["code"], "detail": prepared["detail"]}],
        }, indent=2))
        return 3

    admissible, checks, reasons, verified, counts = verify(
        prepared["path"], prepared.get("path_policy")
    )
    print(json.dumps({
        "status": "admissible" if admissible else "inadmissible",
        "artifact": str(prepared["path"].resolve()),
        "sidecar": str(sidecar_path_for(prepared["path"]).resolve()),
        "path_policy": prepared.get("path_policy"),
        "checks": checks,
        "counts": counts,
        "reasons": reasons,
        "verified": verified,
    }, indent=2))
    return 0 if admissible else 2


if __name__ == "__main__":
    sys.exit(main())