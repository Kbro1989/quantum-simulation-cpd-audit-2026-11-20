# Provenance stages — merge, cleanup, current recovery

Captured 2026-12-09. Read-only investigation record.
This document is **not** a restoration plan and performs no restoration.

Evidence labels used below:
`VERIFIED` read from the git object store or the filesystem in this session;
`USER-ATTESTED` stated by you, not independently checked here;
`NOT ESTABLISHED` the record does not support a conclusion;
`INFERRED` a reading that would need separate confirmation.

---

## Stage 1 — Merge / ancestry operations

| Ref | Commit | Date ( -0600 ) | Subject | Git evidence |
|---|---|---|---|---|
| production-side merge | `7cb98a7` | 2026-11-20 12:12:42 | Merge branch 'main' of github.com:Kbro1989/quantum-simulation | exists in this repo; **not** an ancestor of HEAD |
| audit publication merge | `7d2e90f` | 2026-12-08 10:55:54 | Merge Nov 22 audit publication into main | 2 parents `f6223a3`, `ccb786a`; **not** an ancestor of HEAD |
| reset target | `7cb98a7` | 2026-11-20 12:12:42 | (same commit) | cited by `222e4cd` as "pre-audit state … for clean rebase" |

Checks run this session:

- `git merge-base --is-ancestor 7d2e90f HEAD` → false
- `git merge-base --is-ancestor 7cb98a7 HEAD` → false
- `git log --merges HEAD` → empty (no merge commits on the current main line)

What that means: the two merge operations above are **not on the current main line**. The current ancestry was produced without retaining them — consistent with the rebase referenced by `222e4cd` and `66923bf` ("… dropped in rebase").

`NOT ESTABLISHED`: that there was a single unified "main ↔ audit merge" event. The object store shows at least two distinct merge/reset operations plus a rebase, none of them retained on the current line. I am not collapsing them into one.

`USER-ATTESTED`: that the audit repository and `quantum-simulation-main` had a deliberate evidence-production / evidence-promotion relationship (evidence generated in the audit repo, promoted to production). I have not traced a promotion commit or promotion record, so the mechanism is `NOT ESTABLISHED` here. Corroborating facts only, not proof of a pipeline:

- `222e4cd` (2026-12-08 12:25:47) "Reset production code to pre-audit state (7cb98a7) for clean rebase"
- 3 of the 4 paths where `origin/main` and `backup-pre-rebase-20261208` differ are tracked in production (`.github/workflows/docs.yml`, `docs/index.md`, `tests/test_backends.py`)
- `554ff9d` subject names "Kbro1989/quantum-simulation production repo"

---

## Stage 2 — Cleanup commits

Commit-level record only. Commit subjects state intent; they are **not** proof of asset damage.

| Commit | Date | Subject | Measured change |
|---|---|---|---|
| `ef039f6` | 2026-11-29 19:28:38 | Remove copied images from audit/test repo — content was exported from main repo | 42 deletions |
| `834a6d2` | 2026-12-08 03:28:01 | Replace local Windows paths with GitHub repo links in 34 audit documents | path rewrites |
| `0480d2f` | 2026-12-08 03:29:23 | Add GitHub blob links to massive artifact references in phase38 report | path rewrites |
| `299c8ec` | 2026-12-08 03:26:15 | Add CUDA read-only resolution audit (6 artifacts) and provenance framework | 2 deletions + additions |
| `222e4cd` | 2026-12-08 12:25:47 | Reset production code to pre-audit state (7cb98a7) for clean rebase | history reset |
| `2e86f39` | 2026-12-08 12:29:19 | Apply merge 7d2e90f fixture files | fixture application |
| `da8c1ab` | 2026-12-08 13:09:19 | Fix CI: skip test_backends.py when cupy is unavailable (importorskip instead of hard import) | test change |
| `b8e736b` | 2026-12-08 14:38:34 | Fix docs CI: remove images/ copy step and image refs (audit repo has no production images/) | docs/CI change |
| `66923bf` | 2026-12-08 14:59:43 | fix(D-P2-2): restore absorbing-boundary argument validation dropped in rebase | restoration |
| `124e5e6` | 2026-12-08 15:12:14 | test(acceptance): gate venv-dependent checks on launcher presence | test change |
| `554ff9d` | 2026-12-08 21:53:54 | chore: scrub Rasidi ownership language from README; clarify audit targets Kbro1989/quantum-simulation production repo | 140 deletions + 1 modification |
| `121a8cd` | 2026-12-08 21:55:40 | chore: remove remediation branch references; attribute production … | cleanup |
| `fb8a3b0` | 2026-12-08 21:56:26 | chore: fix remaining files; attribute production …; remove remediation branch references | cleanup |
| `f4fc14f` | 2026-12-08 21:56:44 | chore: fix remaining files; attribute production to …; audit rasidi3112 upstream | cleanup |
| `8120ecc` | 2026-12-08 21:57:44 | chore: fix remaining documentation links; remove remediation branch references; attribute to Kbro1989/quantum-simulation main | cleanup |
| `06a4cac` | 2026-12-08 22:11:51 | **Implement feature X to enhance user experience and optimize performance** | ALL-FILES.md +950 lines (the 944-entry inventory) |

Four points recorded as observations, not conclusions:

1. `554ff9d` is the only commit with a large deletion batch: 140 deletions plus 1 modification. `ef039f6` 42, `1f75a65` 4, `299c8ec` 2. Total deletion events 188 across four commits.
2. `554ff9d` is followed by four commits within four minutes (21:55:40 → 21:57:44) whose subjects are all attribution/branch-reference cleanup. That clustering is visible; what each changed beyond the subject is not characterized here.
3. `06a4cac`, the current HEAD, carries a generic subject and adds 950 lines to `ALL-FILES.md`. The subject does not describe that change.
4. `66923bf` restores something a rebase had dropped. That is explicit evidence that a rebase removed content and a later commit put it back — one confirmed instance of the class of change you are describing.

`NOT ESTABLISHED`: the exact cleanup sequence, and any definitive list of scrambled assets. You stated you did not recover that record and I will not construct one. What exists is the commit list above plus one confirmed restore (`66923bf`).

`USER-ATTESTED / RISK CARRIED`: that the cleanup scrambled assets. Recorded as a risk for this investigation, not as a verified finding.

---

## Stage 3 — Current working tree and merge state (unchanged by this document)

- HEAD `06a4cac1ddfc3de0e353601d82eb5486b6899b70`
- MERGE_HEAD `df55185ce2c67ae2e4a3d28a89441f8d4df1a52f` ("Update LICENSE"), merge base `124e5e6cda29db5d096d949d009be1861ea6377f`
- Index: `M ALL-FILES.md`, `DU LICENSE`. LICENSE has stage 1 (`17456c86`) and stage 3 (`85c9c8f1`) only — no stage 2.
- Untracked at capture: `gpu_execution_path_trace_2026-12-09.md`, `phantom_artifact_warning_index_2026-12-09.md`, `recovered_producer_reproduction_report.md`, `reproduction_amendment_addendum.md`, `task_register_2026-12-09.md`, and this `merge_recovery_2026-12-09/` directory.
- No stash, no ORIG_HEAD rebase state, no `refs/original`, no `rebase-merge`/`rebase-apply`.

---

## Stage 4 — Recovery artifacts (evidence, not restoration)

| Artifact | Content | Status |
|---|---|---|
| `recovery_manifest_26.json` / `.md` | 26 paths: exist in `origin/main` and `backup-pre-rebase-20261208`, absent at HEAD, absent from production, zero production mentions | 25 sources identical; 1 divergent (`tests/test_usage_acceptance.py`, 2740 B vs 1964 B) |
| `LICENSE_three_way_comparison.md` + `LICENSE_versions/` | base 1069 B / theirs 1071 B / worktree 1092 B; worktree ≡ theirs modulo CRLF (+21 bytes = 21 CRs); ours absent | preserved only, nothing staged |

Both are recovery evidence. Neither asserts that restoring a path restores its former relationship to the assets it described.

---

## Consequence carried forward: the 26 are not an ordinary restoration

Recorded as constraints for any future restoration. Not performed:

1. Restoring a file to its former path does not restore its original relationship to the assets it described.
2. Asset paths, manifest references, hashes, and producer/consumer edges must be reconciled before any restoration.
3. `tests/test_usage_acceptance.py` has two different contents in the two sources — a restore is a choice between them, not a lookup.
4. The 42 `images/` paths were removed deliberately because they were exported from production; they are not missing data.
5. The 4 `.pyc` deletions have surviving sources; nothing there is lost content.

---

## Pre-restoration reconciliation — required, not done

- For each of the 26: confirm the intended source (origin vs backup) and record why.
- For each manifest or document referencing a restored path: check the reference still resolves and the hash still matches.
- For each producer/consumer edge touching a restored path: confirm the consumer still parses it.
- Decide and record the `tests/test_usage_acceptance.py` variant before any restore.
- Decide and record the LICENSE line-ending form and copyright line before any `git add`.

No file was restored, no reference was rewritten, no hash was recomputed against a restored file.

---

## LICENSE — independent

Kept separate from the 26. Decision pending: which version, and LF or CRLF. Nothing staged. The merge remains unresolved (`DU`).

---

## Non-actions performed this session

No `git add`, `git checkout`, `git restore`, `git merge`, `git commit`, `git push`, or file restoration. No ref, index, or worktree modification. Only reads plus new untracked documents under `merge_recovery_2026-12-09/`.

---

## What would update this document

- reflog or rebase artefacts that record the actual cleanup sequence
- a promotion record or production-side commit showing audit → production transfer
- reconciliation results for the 26 paths
- a LICENSE decision
