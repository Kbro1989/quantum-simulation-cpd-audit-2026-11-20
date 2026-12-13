# LICENSE preserved versions

Nothing here was staged, committed, or checked out. The merge is still unresolved.

| File | Role | SHA-256 | Bytes |
|---|---|---|---|
| base_LICENSE.bin | merge base `124e5e6cda29` | `64cd46673627aee7d32100be6f794fa855b1c63fecddec7c639eab0bcb58bd48` | 1069 |
| theirs_LICENSE.bin | MERGE_HEAD `df55185ce2c6` | `b623d3c99709c5d0fcb4e9508dfd6aeb9853f1a1273b42730be82488d2f07e84` | 1071 |
| worktree_LICENSE.bin | current working tree | `f70f6ef9eaed071e835e83e815fe71309631a328a30492b1fe87e2c8f1698125` | 1092 |

Ours (HEAD) has no LICENSE at all: `HEAD:LICENSE` does not exist and index stage 2 is absent.
So "ours" is a deletion, not a file.

Relationship:
- base ≠ theirs (copyright line)
- theirs ≡ worktree content, ignoring line endings (byte delta +21 = CRLF vs LF)
- theirs is LF (21 ends); worktree is CRLF (21 ends)

Restore any of these with:
```
git show df55185ce2c67ae2e4a3d28a89441f8d4df1a52f:LICENSE > LICENSE   # theirs, LF
git show 124e5e6cda29db5d096d949d009be1861ea6377f:LICENSE > LICENSE      # base
copy LICENSE_versions\worktree_LICENSE.bin LICENSE   # worktree, CRLF
```
Then `git add LICENSE` only after choosing. Not done here.