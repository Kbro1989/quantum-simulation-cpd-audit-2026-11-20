# RSMV positive-capability inventory (2026-12-11)

**Status:** Positive-capability inventory (systems archaeology), read-only. RSMV unmodified. This deliberately comes **before** any gap analysis. Method: read the actual decoder/extractor code; document what it accomplishes, why it works, the design decisions responsible, its boundaries, and what transfers. Scope: `opcode_reader.ts` (full), `src/tools/auditors/extract_npc_relations.ts`, `scripts/extract_cache_logic.ts`, `scripts/extract-unified.js`. The full extraction pipeline (`extract/`, `extracted_items/`, other tooling) was not exhaustively read. Findings on the working tree, not commit-verified.

**Methodological note:** the earlier RSMV review led with missing forensic metadata (hashes, truncation tags, raw+resolved pairing, silent catches, unknown-aborts). That was a gap analysis and it was the wrong first move. A missing SHA-256 is a provenance gap, not evidence of unreliability; a thrown exception can be a sound engineering decision, not a weakness; a partial extraction can be more valuable than a complete-looking one that invents information. This inventory documents capability first; a gap analysis, if warranted, comes later and separately.

## 1. What the software actually accomplishes

### 1.1 Fail-fast on unknown opcode (with diagnostic evidence)
`opcode_reader.ts`: an unmapped opcode **throws** `"unknown chunk 0x…"` (line 152) instead of skipping or guessing. Before that, the decoder records every opcode in `debugdata.opcodes` (lines 149–151), including unknown ops as `_0xXX_`, and keeps the raw opcode in a hidden `$opcode` (lines 132/146/207) that is not emitted into the result object but remains on the stack.

- **Why it works:** the decoder refuses to pretend it understands a construct it lacks a definition for — protecting against false decoding. The throw is the enforcement; the debug trace is the forensic residue.
- **Responsible design decisions:** (a) a strict opcode→parser map with a hard error on miss; (b) a parallel hidden stack for control/opcode state; (c) an optional debug mode that logs the opcode sequence, offsets, stack depths, and jumps.
- **Boundary:** the core read **aborts** on an unknown opcode (no "partial result with the unknown retained as data" mode in this path). That is a deliberate fail-fast choice, not a deficiency.

### 1.2 Diagnostic evidence preserved even when execution stops
`getDebug`/debugdata (lines 37–51, 149–151) captures the opcode trace (op, index, stacksize, optional jump). Even a throw leaves the trace available for investigation.

- **Why it works:** the failure is legible — you can see what was decoded and where it stopped — rather than an opaque crash.
- **Transferable:** emit a structured trace on failure so the failure itself is evidence.

### 1.3 Build-number-specific parsing (semantics are version-dependent)
`buildnr` is a hardcoded parser primitive returning `getClientVersion(args)` (1200–1211, 1464–1467); the legacy string terminator is 0xA vs modern 0, gated by `lastLegacyBuildnr` (1004/1028); several parsers branch on client version.

- **Why it works:** cache/opcode semantics changed across builds; the parser selects behavior by build number instead of applying one interpretation to all versions.
- **Transferable:** version-gate semantics explicitly; do not assume one schema across formats.

### 1.4 Reproducing historical defects for fidelity
`playeritem` hardcode (1150–1171) explicitly replicates the original's 16-bit overflow: it writes the low 16 bits and "replicate[s] explicit 16bit overflow bug since that's what the game does" (1164). `playeritem` read also maps the sentinel (0 → 0; 0xffff/0xffff → −1).

- **Why it works:** a faithful reconstruction of the observed system sometimes requires reproducing an incorrect operation, because that operation is part of the system. "Correcting" it would change the observed behavior.
- **Transferable:** distinguish "correct for the original" from "correct in the abstract"; fidelity to the artifact may require reproducing its defects.

### 1.5 Conservative stop at unknown structures (partial over fabricated)
`extract_npc_relations.ts`: on encountering opcodes it cannot reliably handle, it comments "Cannot reliably skip unknown opcodes in RS3 without Full Definitions… So we just break and take what we got up to this point" and breaks, returning the decoded `models`/`anims`/`name` so far. It builds those arrays in read order (order/multiplicity preserved by construction). It also skips known-but-unmodeled fields (e.g., color opcodes 40/41 via `reader.skip(4)` for original/new color) rather than inventing values.

- **Why it works:** partial recovery is safer than fabricated completeness; it does not invent semantics for unknown structures, and it stops rather than guessing.
- **Boundary:** the partial result is not explicitly tagged as "truncated at an unhandled opcode," and the raw bytes are not retained beside the parse in this script (see boundaries).

### 1.6 Read-order / multiplicity preservation
`structParser` reads fields in declared order into a keyed object (323–333) and keeps hidden fields separately (327–332); `arrayParser`/`chunkedArrayParser` build arrays in order; the extractor pushes models/anims as encountered. Ordering and multiplicity are preserved by construction.

- **Why it works:** for many cache structures, order and repetition carry meaning (e.g., multiple models in a list, repeated color entries); collapsing them would lose information.
- **Transferable:** preserve order/multiplicity by construction; do not normalize to sets/unique values unless the semantics say to.

## 2. The architecture pipeline (branches, not a line)

Raw source/observation → preserved representation → version and context → interpretation/decoding → resolved structures → unknown/unresolved → validation/reproduction → further investigation → verified result.

Each branch is kept distinct and never silently collapsed. "Resolved" does not imply "verified"; "unknown" is a terminal-but-valid state; a partial decode is a legitimate artifact.

## 3. Boundaries (stated as boundaries, not deficiencies)

- The core decoder aborts on an unknown opcode; it does not currently emit a "decoded-prefix + boundary marker" result. (A design option — preserve prefix, label the boundary, continue investigation without claiming completeness — is not implemented here, but the fail-fast choice is sound.)
- EOF-without-terminator is logged, not structured.
- The small extractor scripts build parsed outputs without retaining the original bytes alongside them, and `extract-unified.js` consolidates with a catch-all skip (a convenience tradeoff, not evidence the underlying parse is unreliable).
- These are scope/boundary observations about the specific scripts read, not a claim that the whole extraction pipeline is deficient.

## 4. What transfers to other projects

1. Fail-fast + structured diagnostic trace on failure (the failure is evidence).
2. Version-gated semantics for version-dependent formats.
3. Deliberate defect replication when fidelity to the observed system is the goal.
4. Conservative stop rather than invented completeness; label partial results.
5. Preserve order/multiplicity by construction; don't normalize away meaning.
6. Keep "resolved" separate from "verified"; keep "unknown" legitimate.

## 5. Honesty / scope

Read-only; no RSMV changes. Positive-capability inventory based on the files listed; the full extraction pipeline and other tooling were not exhaustively read, so capabilities not evidenced here are not claimed absent. Findings describe the working tree (not verified against a commit). A gap analysis, if desired, should be done separately after this inventory and scoped to the same files.
