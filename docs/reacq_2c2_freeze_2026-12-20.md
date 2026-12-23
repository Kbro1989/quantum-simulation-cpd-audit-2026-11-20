# REACQ Phase 2c.2 — Independent Freeze

Freeze date: 2026-12-20.
Scope: verifier filesystem/byte identity only. No producer execution, no ledger writes, no
staging, commit, or push.

## 1. Gate 0 baseline (before implementation)

- HEAD: `ef28ed40bdef5252a8de5f21bb909d26eed664a8`
- Modified: `scripts/reacquire_hardware_baseline.py` (uncommitted; producer outside frozen baseline)
- Untracked at Gate 0: six files, including the verifier, both suites, the identity spec, the
  ledger, and the frozen manifest
- Protected hashes (unchanged after implementation):

| Component | SHA-256 |
| --- | --- |
| Producer | `4d5c9da776c71d610afadd659e337128401a3dcd5f8424782be74a36564cc33e` |
| Artifact | `ff6e582e3a085872c47522a9649557e7b9ab09cccb621b14105e7ff3e607c756` |
| Manifest | `8b339848cf555d52f4fa4adf03b4a43743d42bbffcac6fa0534d459d47f76072` |
| Ledger | `2bff0d37133a562e87c0a9e28cc3808b01ec1276324e474b4fedbc07505c60db` |

Baseline suite hashes: verifier `e9dc1954351d7fca22e6cc49070af66a1c8ea8e797e34aed7f752e6884502fe6`,
2c tests `cc72581cc9f68332d6ec1e527944afdb9c0789c90d48caede11f8c8909cb5d35`,
2d tests `70e854bc726e3f8884136a0ea1828f5b9dd9caef3da40c248ad8078a694c408f`.

## 2. After implementation (independent hash capture)

| Component | SHA-256 |
| --- | --- |
| `scripts/verify_reacq_pair.py` | `e4140a5697fb0612b382d635d340d6a8cc4a41a2f21afa4f037f3d94b5a4f82d` |
| `tests/test_verify_reacq_pair.py` | `649a72166d1002888797122b801f5e775fa83d40aa2c103b30bb7d66c7766842` |
| `tests/test_verify_reacq_pair_adversarial.py` | `19d4b519361c247e088d75741020ce6b179db12c9d98ab9a69686a83a613ed2b` |
| Producer | `4d5c9da776c71d610afadd659e337128401a3dcd5f8424782be74a36564cc33e` |
| Artifact | `ff6e582e3a085872c47522a9649557e7b9ab09cccb621b14105e7ff3e607c756` |
| Manifest | `8b339848cf555d52f4fa4adf03b4a43743d42bbffcac6fa0534d459d47f76072` |
| Ledger | `2bff0d37133a562e87c0a9e28cc3808b01ec1276324e474b4fedbc07505c60db` |

All four protected hashes are unchanged. The producer remains modified and uncommitted and is not
treated as HEAD content.

## 3. Test results

### Phase 2c — `tests/test_verify_reacq_pair.py`

- 34/34 executed cases passed, exit 0.
- 1 case not executable: `FIFO artifact (POSIX only)` — FIFO creation is POSIX-only; recorded as
  not executable, never passed.
- Additional harness checks: `single-read open-count test: PASS` (one open per document, hash
  from the same buffer) and `directory path_policy exclusion test: PASS`.
- The junction case executed and passed with `SYMLINK_NOT_ALLOWED`.

### Phase 2d — `tests/test_verify_reacq_pair_adversarial.py`

- 27/27 checks passed, exit 0.
- Two symlink cases are now contract assertions requiring `SYMLINK_NOT_ALLOWED` (were gap
  observations before this phase).
- One recorded gap remains: parent traversal path — exit 0 admissible; containment/path rules
  remain out of scope (Group B expansion not authorized). It is recorded, not counted as a failure.
- Determinism (absolute and relative invocation) passes; read-only batch reports workspace, ledger,
  and producer unchanged.

## 4. Case-level inventory — Phase 2c

1. valid pair — exit 0
2. valid pair in directory — exit 0
3. truncated sidecar — exit 2, `SIDECAR_NOT_JSON`
4. sidecar missing artifact_sha256 — exit 2, `SHA_DECLARATION_MISSING`
5. sidecar wrong artifact_sha256 — exit 2, `SHA_MISMATCH`
6. sidecar malformed artifact_sha256 — exit 2, `SHA_DECODE_INVALID`
7. tampered artifact — exit 2, `SIZE_MISMATCH`, `SHA_MISMATCH`
8. run_id mismatch — exit 2, `RUN_ID_MISMATCH`
9. filename/run_id mismatch — exit 2, `FILENAME_RUN_ID_MISMATCH`
10. missing producer field — exit 2, `PRODUCER_FIELD_MISSING`
11. producer_sha256 malformed — exit 2, `PRODUCER_SHA_FORMAT`
12. duplicate artifact keys — exit 2, `DUPLICATE_KEYS`
13. duplicate sidecar keys — exit 2, `SIDECAR_DUPLICATE_KEYS`
14. manifest path as input — exit 3
15. missing path — exit 3
16. ambiguous directory — exit 3
17. empty directory — exit 3, `NO_ARTIFACT_IN_DIRECTORY`
18. historical 032246 negative control — exit 2, `HISTORICAL_STRUCTURE`,
    `FILENAME_RUN_ID_MISMATCH`
19. historical 040335 no sidecar — exit 2, `SIDECAR_MISSING`
20. historical 040749 conforming identity, no sidecar — exit 2, `SIDECAR_MISSING`
21. invalid UTF-8 artifact — exit 2, `ARTIFACT_NOT_JSON`
22. invalid UTF-8 sidecar — exit 2, `SIDECAR_NOT_JSON`
23. empty artifact — exit 2, `ARTIFACT_NOT_JSON`
24. empty sidecar — exit 2, `SIDECAR_NOT_JSON`
25. JSON array artifact — exit 2, `ARTIFACT_NOT_OBJECT`
26. JSON array sidecar — exit 2, `SIDECAR_NOT_OBJECT`
27. symlinked artifact — exit 2, `SYMLINK_NOT_ALLOWED`
28. symlinked sidecar — exit 2, `SYMLINK_NOT_ALLOWED`
29. symlinked intermediate directory — exit 2, `SYMLINK_NOT_ALLOWED`
30. symlinked directory input — exit 2, `SYMLINK_NOT_ALLOWED`
31. directory one regular plus symlink — exit 0
32. directory only symlinked candidate — exit 2, `SYMLINK_NOT_ALLOWED`
33. directory with no JSON candidates — exit 3, `NO_ARTIFACT_IN_DIRECTORY`
34. Windows junction where supported — exit 2, `SYMLINK_NOT_ALLOWED`
35. FIFO artifact (POSIX only) — exit 2, `NOT_A_REGULAR_FILE` (not executable on Windows)

## 5. Case-level inventory — Phase 2d

27 checks. Contract assertions cover identity, manifest shape, duplicate keys, hashes, sizes,
producer fields, run_id/filename consistency, historical structures, read-only batch behavior, and
determinism. Two are explicit symlink rejections (`SYMLINK_NOT_ALLOWED`). One is the recorded parent
traversal gap, which remains out of scope. The suite prints each check, its exit/status/reasons,
and distinguishes contract, gap, and fail labels.

## 6. Deviations and corrections made during the phase

- 2c.1 crash: `ctypes.DWORD` replaced with `ctypes.c_ulong`/`c_long` and `argtypes` added; suite
  returned exit 2 instead of an empty stdout with exit 1.
- Reparse fallback: a reparse attribute whose tag query cannot be read still rejects as a reparse
  point (`SYMLINK_NOT_ALLOWED`) rather than returning `REPARSE_NOT_EVALUABLE`; only unreadable
  attributes produce `REPARSE_NOT_EVALUABLE`.
- Determinism: `path_policy.input` now resolves the path, so relative and absolute invocations
  produce identical JSON.
- Test setup fixes: symlink intermediate/only cases now create the real directory before linking;
  an accidental directory creation in the intermediate case was removed.
- Inventory additions: junction (Windows) and FIFO (POSIX) cases added; FIFO is not executable on
  Windows and is reported as such.
- 2d symlink cases: gap observations converted to contract assertions with expected
  `SYMLINK_NOT_ALLOWED`.

No protected component was modified. No test was reclassified without a recorded reason. No
unhandled filesystem condition occurred. No ledger write, producer execution, staging, commit, or
push occurred.

## 7. Stop-condition status

Not triggered. The phase stopped only at the authorized completion point, with partial evidence
preserved rather than repaired.

## 8. Not established by this freeze

- File stability during reading (residual read-time mutation window).
- Simultaneous consistency of artifact and sidecar (non-joint single reads).
- Hardware validity or producer runtime behavior.
- End-to-end evidence production or ledger integrity.
- Group B path-containment expansion and the parent traversal gap.

## 9. Reproduction

```
python3 -m py_compile scripts/verify_reacq_pair.py \
  tests/test_verify_reacq_pair.py \
  tests/test_verify_reacq_pair_adversarial.py
python3 tests/test_verify_reacq_pair.py
python3 tests/test_verify_reacq_pair_adversarial.py
sha256sum scripts/verify_reacq_pair.py \
  tests/test_verify_reacq_pair.py \
  tests/test_verify_reacq_pair_adversarial.py
```

## 10. Static-analysis and portability supplement (2026-12-20)

This section is additive. It does not change the frozen verifier, test files, implementation, or
their hashes. The 2c.2 freeze remains intact.

| Area | Result | Interpretation |
| --- | --- | --- |
| py_compile / compileall | PASS | Python syntax and compilation |
| Pyflakes | 0 findings | No undefined names or unresolved references |
| Ruff F rules | PASS | No Pyflakes-class issues |
| Ruff full | 7 style findings | No reported behavioral defects |
| 2c behavioral suite | 34/34 executed; 1 not executable | FIFO case remains unexecuted |
| 2d behavioral suite | 27/27 | PASS |
| Frozen hashes | Match | No content change reported |

The seven Ruff findings are recorded, not silently fixed:
- 3x PLW1510 `subprocess.run` without `check=False` — intentional where `run_verifier` explicitly
  inspects return codes.
- 3x RUF059 unused unpacks in `single_read_test` (`checks`, `reasons`, `counts_out`) — the
  open-count and hash assertions still run; the unused names do not invalidate them.
- 1x SIM103 negated-condition return — style-equivalent simplification.

Two portability limitations to preserve:
1. Symlink test capability: the two tests assume symlink creation is available. On filesystems or
   Windows configurations where it is unavailable, they can crash rather than report
   NOT_EXECUTABLE. This is a test-harness portability gap, not evidence that the verifier's
   symlink policy failed on the tested host.
2. Nonregular-file acquisition: FIFO safety still depends on pre-open lstat rejection. The
   post-open fstat is not a universal nonblocking acquisition guarantee. POSIX O_NONBLOCK and
   Windows GetFileType hardening remain outside this freeze.

Status distinctions:
- Established: compilation, static checks, reported behavioral results, and unchanged hashes.
- Not established: symlink-test portability on unsupported filesystems; universal nonblocking
  acquisition of nonregular objects.
- Deferred follow-on: acquisition-safety hardening and graceful handling of unavailable symlink
  creation.

The 2c.2 freeze remains intact. No implementation, test, or repository action beyond this additive
supplement is implied.