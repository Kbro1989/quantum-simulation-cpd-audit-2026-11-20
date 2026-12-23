# REACQ Phase 2c.2 — Design Record (amended specification)

Status: Implemented and frozen 2026-12-20.
This record preserves the original 2c.2 design as the original specification and appends the six
adopted amendments, the frozen directory precedence, and the version history. The unamended text
is superseded for implementation but is preserved here as the original.

## 1. Scope

Verifier-only change class: filesystem identity, regular-file enforcement, single-read byte
identity, directory candidate precedence, and the Phase 2c / 2d test updates.

Excluded by design: producer modification, producer execution or hardware probes, ledger writer
or ledger modification/append, atomic publication, producer self-test seam, Group B
path-containment expansion beyond the explicit symlink policy, commit/push/staging, and unrelated
refactoring or dependency installation.

## 2. Six adopted amendments

| Amendment | Acceptance requirement | Implementation |
| --- | --- | --- |
| Windows reparse detection | Query reparse attributes and tags; fail closed when the tag cannot be inspected | `scripts/verify_reacq_pair.py` `_windows_reparse`; any reparse attribute yields `SYMLINK_NOT_ALLOWED`; tag unavailable still rejects; only unreadable attributes yield `REPARSE_NOT_EVALUABLE` |
| Snapshot limitation | Document read-time mutation and non-joint artifact/sidecar snapshots | Design record plus verifier output; no claim of file stability or joint snapshot |
| Regular-file enforcement | Same-handle `fstat()`; reject non-regular inputs with exit 2 | `read_document` opens once, `os.fstat(handle.fileno())`, rejects non-regular before read |
| Directory precedence | Explicit candidate-count rules and visible `path_policy` exclusions | `_directory_policy` four rules; exclusions carry path and reason |
| Test inventory | Case-level suite, policy, expected reason, exit-code inventory | 35 cases in Phase 2c, each with expected exit/reason; Phase 2d 27 checks; not-executable recorded separately |
| Ledger hardening | Preserve supplied path, advisory locking limits, local-disk assumption, narrow durability claim | Not implemented in 2c.2; recorded for 2e |

## 3. Directory candidate precedence (frozen)

1. No JSON candidates: `NO_ARTIFACT_IN_DIRECTORY`, exit 3.
2. JSON candidates exist but all are symlinks: `SYMLINK_NOT_ALLOWED`, exit 2.
3. Multiple regular candidates: ambiguous invocation, exit 3.
4. One regular candidate plus symlinks: select the regular candidate, report exclusions and
   reasons in `path_policy`, exit 0 (or the regular candidate's contract result).

Symlinked candidates are excluded from ordinary enumeration. A directory containing one regular
and one symlinked candidate is not ambiguous.

## 4. Filesystem identity

- Reject an artifact or sidecar path if any component is a symlink or an in-scope reparse point.
- Check covers intermediate components, not only the final filename.
- Windows junctions and directory reparse points are rejected; file and directory symlinks are
  rejected.
- Reparse tag query is attempted for detail. If the tag cannot be read, the path is still rejected
  as a reparse point; it is not silently treated as ordinary.
- `REPARSE_NOT_EVALUABLE` is reserved for the case where the reparse status cannot be determined
  at all (attribute read failure). It is not used when the attribute proves a reparse.
- `os.path.islink()` alone is not sufficient; the reparse query is the authority on Windows.

## 5. Regular-file enforcement

- The document is opened once, then `os.fstat(handle.fileno())` establishes the object type on the
  same handle that is read.
- A non-regular object is rejected with `NOT_A_REGULAR_FILE`, exit 2, before any read.
- The pre-open `lstat` is used for the reparse walk only; it is not the regular-file authority.

## 6. Single-read document handling

For each document: one open, one `fstat`, one read, then parse/hash/size from the same byte buffer.

- Parse failures retain structured error reporting and existing exit-code semantics.
- Duplicate-key detection remains active.
- Byte identity is not file stability. A concurrent writer can still produce a torn snapshot that
  is internally consistent.
- Artifact and sidecar are read singly, not as a joint snapshot; simultaneous consistency is not
  established.
- `path_policy` records exclusions with reasons; input paths are resolved so relative and absolute
  invocations produce identical output.

## 7. Output and exit contract

- 0 admissible, 2 inadmissible, 3 usage error. Any exit 1 is a contract violation.
- Reason codes: `SYMLINK_NOT_ALLOWED`, `REPARSE_NOT_EVALUABLE`, `NOT_A_REGULAR_FILE`,
  `NO_ARTIFACT_IN_DIRECTORY`, `ARTIFACT_NOT_JSON`, `SIDECAR_NOT_JSON`,
  `ARTIFACT_NOT_OBJECT`, `SIDECAR_NOT_OBJECT`, `SHA_DECLARATION_MISSING`,
  `SIZE_DECLARATION_MISSING`, `SHA_MISMATCH`, `SIZE_MISMATCH`, `RUN_ID_MISMATCH`,
  `FILENAME_RUN_ID_MISMATCH`, `PRODUCER_FIELD_MISSING`, `PRODUCER_SHA_FORMAT`,
  `DUPLICATE_KEYS`, `SIDECAR_DUPLICATE_KEYS`, `HISTORICAL_STRUCTURE`, and their historical
  combinations.

## 8. Revised completion claim

Phase 2c.2 demonstrates verifier-level byte identity within a single read and explicit
symlink/reparse rejection under the tested filesystem conditions. It does not prove file stability
during reading or simultaneous consistency of the artifact and sidecar. The residual read-time
mutation window remains until a separately authorized publication-integrity phase.

## 9. Version history

| Version | Content |
| --- | --- |
| v0 | Original 2c.2 design, conversation only, unamended |
| v1 | Six amendments adopted, four-rule precedence frozen, conversation only |
| v2 | 2c.1 baseline: verifier `e9dc1954351d7fca22e6cc49070af66a1c8ea8e797e34aed7f752e6884502fe6`; 2c tests `cc72581cc9f68332d6ec1e527944afdb9c0789c90d48caede11f8c8909cb5d35`; 2d tests `70e854bc726e3f8884136a0ea1828f5b9dd9caef3da40c248ad8078a694c408f` |
| v3 | 2c.2 implementation and freeze: verifier `e4140a5697fb0612b382d635d340d6a8cc4a41a2f21afa4f037f3d94b5a4f82d`; 2c tests `649a72166d1002888797122b801f5e775fa83d40aa2c103b30bb7d66c7766842`; 2d tests `19d4b519361c247e088d75741020ce6b179db12c9d98ab9a69686a83a613ed2b` |

## 10. Later phases

2e (frozen-verifier-gated ledger writer) and producer remediation remain separately authorized.
They are not part of this record's implementation.