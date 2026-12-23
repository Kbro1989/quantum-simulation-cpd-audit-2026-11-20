# REACQ Regular-File Acquisition and Test-Portability Follow-On — Proposed Design

Status: PROPOSED. Not authorized for implementation. The 2c.2 freeze is preserved unchanged.
This document is a design record only; it does not modify the frozen verifier, test files, design
record, or hashes.

## 1. Relationship to 2c.2

2c.2 established verifier-level byte identity within a single read and explicit symlink/reparse
rejection under tested conditions. It did not establish that acquiring every nonregular object is
nonblocking. The freeze hashes remain:

- Verifier: e4140a5697fb0612b382d635d340d6a8cc4a41a2f21afa4f037f3d94b5a4f82d
- Phase 2c tests: 649a72166d1002888797122b801f5e775fa83d40aa2c103b30bb7d66c7766842
- Phase 2d tests: 19d4b519361c247e088d75741020ce6b179db12c9d98ab9a69686a83a613ed2b

This follow-on is a separate work item with its own design record, acceptance tests, hashes, and
freeze record. It must not edit the frozen 2c.2 files or treat them as HEAD content. If the
hardened verifier is a new version, it is a new artifact with new hashes; the 2c.2 verifier remains
the historical baseline.

## 2. Two separate problems

1. Test portability: symlink-dependent tests must report NOT_EXECUTABLE when symlink creation is
   genuinely unsupported, rather than crashing. This is a test-harness problem.
2. Acquisition safety: opening a nonregular object, especially a FIFO or Windows named pipe,
   must not block the verifier. This is an acquisition-policy problem.

They share a test matrix but have separate acceptance criteria and separate failure modes. They
should not be merged into one vague "robustness" change.

## 3. Scope and non-goals

In scope for the follow-on:

- Capability-gated symlink test setup with NOT_EXECUTABLE reporting.
- POSIX nonblocking regular-file acquisition with same-descriptor fstat and read.
- Windows native handle acquisition with GetFileType and fail-closed unknown/error handling.
- Bounded subprocess execution for acquisition probes.
- New design record, case inventory, before/after hashes, regression comparison, and separate
  freeze record.

Out of scope:

- Editing or re-freezing the 2c.2 verifier, tests, or design.
- Producer modification, producer execution, or hardware probes.
- Ledger writer, ledger append, or ledger modification.
- Atomic publication.
- Group B path-containment expansion beyond the existing symlink policy.
- Commit, push, staging, or unrelated refactoring.
- Dependency installation.

## 4. Threat model

- Blocking acquisition: a FIFO with no writer, or a named pipe with no available instance, can
  make a blocking open wait indefinitely.
- Path swap: an object inspected as regular can be replaced by a nonregular object before or
  during acquisition; the decision must use the opened object, not stale path metadata.
- Windows handle acquisition: GetFileType is post-handle; it cannot prevent a blocking handle
  acquisition. FILE_FLAG_OVERLAPPED is asynchronous I/O, not a general acquisition timeout.
- Test portability: symlink creation may fail for privilege/platform reasons; converting every
  OSError to NOT_EXECUTABLE would hide test bugs, while crashing would hide environment limits.
- False confidence: a pass from a test that skipped or crashed would misrepresent coverage.
- Resource leaks: descriptors and handles must close on success and failure.

## 5. Platform requirements

### 5.1 POSIX

1. Open the candidate with O_RDONLY | O_NONBLOCK (and O_NOFOLLOW where supported, as an additional
   final-component hardening, not a substitute for component-wide reparse policy).
2. fstat the same descriptor.
3. Require S_ISREG; reject anything else as NOT_A_REGULAR_FILE, exit 2.
4. Read from that descriptor, not by reopening the path.
5. Close the descriptor in a finally block.
6. A FIFO with no writer and a FIFO with a writer must both reject promptly without reading data.
7. A regular file must preserve existing parse/hash/size behavior.
8. A symlink to a regular file or FIFO must be rejected according to the symlink policy.
9. A path swapped between inspection and open must be judged by the opened descriptor.

### 5.2 Windows

1. Use a controlled native CreateFileW acquisition path for the candidate, not an ordinary Python
   open that may block on pipe connection.
2. Obtain the handle and call GetFileType immediately.
3. Accept only FILE_TYPE_DISK.
4. Treat FILE_TYPE_PIPE, FILE_TYPE_CHAR, FILE_TYPE_UNKNOWN, and API errors as rejection or
   non-evaluable outcomes with explicit reasons.
5. Perform the regular-file check against the same opened handle using the appropriate
   Windows/Python descriptor mechanism.
6. Ensure handle ownership and cleanup are explicit; do not leak handles on rejection.
7. Do not call WaitNamedPipe as part of ordinary artifact reading.
8. For a hard timeout guarantee around acquisition, run the probe in a disposable subprocess with
   a parent-enforced timeout. A thread timeout is not sufficient for a thread blocked in a
   synchronous native call.
9. Test a listening named-pipe server and a no-available-instance case with a bounded timeout and
   deterministic cleanup. A listening server may accept the client connection before rejection;
   that is different from waiting indefinitely for data, but the acquisition guarantee must be
   tested, not assumed.

### 5.3 Test portability

1. Probe symlink capability in a disposable temporary directory before running symlink cases.
2. If creation fails for a recognized platform/privilege limitation, record NOT_EXECUTABLE with
   the exception, errno, and Windows error code where available.
3. If creation fails for an unexpected reason (bad path, collision, permissions on the temporary
   directory, test bug), fail the test. Do not turn every OSError into a skip.
4. If the probe succeeds, run the actual symlink cases normally.
5. Keep file symlinks, directory symlinks, junctions, and other reparse-point tests distinct. A
   successful file-symlink probe does not prove junction creation is supported.
6. Preserve the existing NOT_EXECUTABLE result format. Do not silently convert an unexecuted case
   into a pass.

## 6. Acceptance criteria and test matrix

| Test | Platform | Expected result |
| --- | --- | --- |
| Regular artifact | POSIX + Windows | Accept; unchanged hash and parse |
| FIFO, no writer | POSIX | NOT_A_REGULAR_FILE, exit 2, bounded |
| FIFO, writer present | POSIX | NOT_A_REGULAR_FILE, exit 2, bounded |
| Symlink to regular file | POSIX + Windows where supported | SYMLINK_NOT_ALLOWED |
| Symlink to FIFO | POSIX | SYMLINK_NOT_ALLOWED |
| Symlink creation unavailable | Applicable hosts | NOT_EXECUTABLE, with reason |
| Named pipe, server listening | Windows | NOT_A_REGULAR_FILE, exit 2, bounded |
| Named pipe, no available instance | Windows | Bounded acquisition failure; no indefinite wait |
| Character device | Windows | Rejected |
| GetFileType returns unknown | Windows | Fail closed |
| Handle-type API failure | Windows | Fail closed with diagnostic |
| Path swapped between inspection and open | Both where reproducible | Validate opened object, not stale path metadata |

Additional acceptance criteria:

- Every descriptor and handle closes on success and failure.
- No test blocks indefinitely; all potentially blocking tests run under a parent-enforced timeout.
- Regular-file behavior and existing 2c.2 contract cases remain unchanged in the follow-on suite.
- NOT_EXECUTABLE is never counted as PASSED.

## 7. Deliverables and evidence

A. Test capability handling:
- Symlink cases report NOT_EXECUTABLE rather than crashing when creation is genuinely unsupported.
- Unexpected setup failures still fail the test.
- Evidence: case inventory with expected result, observed result, exception/errno/Windows error.

B. POSIX acquisition:
- Nonblocking FIFO rejection and same-descriptor regular-file validation.
- Evidence: FIFO no-writer and writer-present cases, regular-file regression, path-swap case where
  reproducible, descriptor-close checks.

C. Windows acquisition:
- Native handle-type validation, named-pipe integration test, unknown/error fail-closed tests,
  bounded execution.
- Evidence: actual Windows execution output, not a code-reading claim.

The follow-on also needs a new design record, a test-case inventory with expected reason and exit
code, before/after hashes for the verifier and affected tests, a regression comparison against the
existing 2c.2 suite, and a separate freeze record that identifies anything not executable on the
tested host.

## 8. Verification gates

Gate 0 — Baseline capture:
- Record the 2c.2 hashes above, git status, and the protected producer/artifact/manifest/ledger
  hashes before any follow-on change.
- Confirm no frozen 2c.2 file is modified.

Gate 1 — Implementation:
- Implement only the follow-on verifier/test artifacts as new files or a new version.
- Preserve the 2c.2 files byte-for-byte.

Gate 2 — Tests:
- Run the follow-on suite and the existing 2c.2 suite. Assert exact reason codes and exit codes.
- Record NOT_EXECUTABLE cases separately; never as passes.

Gate 3 — Regression:
- Compare the follow-on results against the 2c.2 results for all shared cases.
- Any changed expected result requires a recorded reason and a review decision.

Gate 4 — Independent freeze:
- Recalculate hashes, verify the 2c.2 files and protected components remain unchanged, record the
  case inventory, and document all failures, deviations, and not-executable cases.

Stop conditions:
- Any unexpected modification to a 2c.2 frozen file or protected component.
- Unexplained reclassification of NOT_EXECUTABLE or a gap.
- Any blocking test that exceeds its bounded timeout without a recorded failure.
- Any unhandled filesystem condition.

## 9. Recommended sequencing

1. Symlink capability handling: small, straightforward, test-only.
2. POSIX nonblocking open: well-understood FIFO fix.
3. Windows native acquisition: most important unresolved platform-specific work; requires actual
   Windows execution before claiming success.

The key distinction is rejecting a nonregular object after opening it versus guaranteeing that
acquiring it cannot block. 2c.2 established the former under its tested conditions, not the latter.

## 10. References

- Python os documentation, symbolic links and platform behavior.
- Microsoft GetFileType.
- Microsoft Named Pipe Client.
- Microsoft WaitNamedPipeW.
- pytest Skip and xfail.