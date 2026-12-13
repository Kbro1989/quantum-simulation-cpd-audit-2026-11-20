# LICENSE conflict — three-way preservation

Repository: `C:\Users\krist\Desktop\quantum-simulation-cpd-audit-2026-11-20`

| Role | Ref | SHA-256 | Bytes |
|---|---|---|---|
| Merge base | `124e5e6cda29db5d096d949d009be1861ea6377f` | `64cd46673627aee7d32100be6f794fa855b1c63fecddec7c639eab0bcb58bd48` | 1069 |
| Ours (HEAD) | `06a4cac1ddfc3de0e353601d82eb5486b6899b70` | **absent** | — |
| Theirs (MERGE_HEAD) | `df55185ce2c67ae2e4a3d28a89441f8d4df1a52f` | `b623d3c99709c5d0fcb4e9508dfd6aeb9853f1a1273b42730be82488d2f07e84` | 1071 |
| Working tree | — | `f70f6ef9eaed071e835e83e815fe71309631a328a30492b1fe87e2c8f1698125` | 1092 |

Index stages for `LICENSE`:
```
100644 17456c868c2531cb4c559bd79fe0e831a71388d5 1	LICENSE
100644 85c9c8f17a1ed121ae9e5308a98048081e43583f 3	LICENSE
```

Stage 2 (ours) is absent, so git reports `DU` / "deleted by us". That is the only reason the conflict exists.

## Content relationship

- base ≠ theirs (copyright line differs)
- theirs ≠ worktree **byte-wise** (delta +21 bytes)
- theirs ≡ worktree **content-wise, ignoring line endings**: True
- theirs is LF (21 LF ends); worktree is CRLF (21 CRLF ends)

So the working tree is not an independent third variant. It is theirs with CRLF endings.
The real decision is which line-ending form to commit, and whether to take theirs or rewrite the copyright.

## base → theirs

```diff
--- base
+++ theirs
@@ -1,5 +1,5 @@
 MIT License
 
-Copyright (c) 2026 Ahmad Rasidi
+Copyright (c) 2026 Kevin Browder 
 
 Permission is hereby granted, free of charge, to any person obtaining a copy
```

## theirs → worktree (line endings normalised)

```diff

```

## base → worktree (line endings normalised)

```diff
--- base
+++ worktree(CRLF→LF)
@@ -1,5 +1,5 @@
 MIT License
 
-Copyright (c) 2026 Ahmad Rasidi
+Copyright (c) 2026 Kevin Browder 
 
 Permission is hereby granted, free of charge, to any person obtaining a copy
```