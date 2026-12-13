# RSMV vs manifest-principles — read-only comparison (2026-12-11)

**Status:** READ-ONLY audit. RSMV was not modified; no scripts were run that write into RSMV. Findings are from the working tree of `rsmv-upstream` (not verified against a commit). Scope: `opcode_reader.ts` (full), `src/tools/auditors/extract_npc_relations.ts`, `scripts/extract_cache_logic.ts`, `scripts/extract-unified.js`. The main extraction pipeline may live elsewhere (`extract/`, `extracted_items/`); this audit covers what was read.

**Comparison basis (the recovered manifest principles):** observation before interpretation; resolution ≠ verification; unknown is legitimate (unknown opcode ≠ invalid, no consumer ≠ dead); integrity ≠ completeness; execution ≠ qualification; preserve multiplicity/ordering (don't normalize away differences).

## 1. Decoder behavior & error handling (`opcode_reader.ts`, 1691 lines)

| Principle | RSMV evidence | Assessment |
|---|---|---|
| Observation before interpretation | Raw opcode preserved as hidden `$opcode` (lines 132, 146, 207) and in `debugdata.opcodes` (unknown ops recorded as `_0xXX_`, lines 149–151); structs keep field order | **Strong** — the opcode stream and order are not discarded |
| Unknown is legitimate (surfaced, not invented) | Unknown opcode **throws** `"unknown chunk 0x…"` (line 152) rather than skipping; but the `debugdata` trace records it | **Strong for surfacing**, but the read **aborts** (no partial result with the unknown opcode retained as data) |
| Resolution ≠ verification | `buildnr`/version gating (1200–1211, 1464–1467); legacy string terminator 0xA vs modern 0 gated by `lastLegacyBuildnr` (1004/1028); intentional legacy-bug replication ("replicate explicit 16bit overflow bug since that's what the game does", 1164) | **Strong** — versioned/legacy behavior handled deliberately |
| Error handling (typed, fail-fast) | Bounds (`trying to read outside buffer bounds`, 672); string header/null-termination (1008/1015); `no opcode matched` (1223); `unknown accumolator mode` (956/974); `unknown op`/`unknown condition` (1098/1131); missing typedef (84); unresolved reference (98/293) | **Strong** — typed errors, not silent defaults |
| Truncation visibility | End-of-buffer without 0x00: only `console.log` (141–142); the throw is commented out | **Partial** — logged, not fatal, but no structured truncation marker |

Net: the decoder is **fail-fast with diagnostics and version gating**; it does not silently skip or invent semantics, and it preserves the opcode sequence/order. But an unknown opcode aborts the chunk (no "partial decode with unknown retained"), and truncation is only logged.

## 2. Unknown-field preservation & extraction provenance

| Principle | RSMV evidence | Assessment |
|---|---|---|
| Unknown is legitimate / don't invent | `extract_npc_relations.ts`: comment "Cannot reliably skip unknown opcodes in RS3 without Full Definitions… So we just break and take what we got up to this point" — **breaks rather than skips** on unknown; builds `models`/`anims`/`name` in read order (order/multiplicity preserved by array construction) | **Strong for not inventing**, but the partial result is **not tagged** as truncated at an unknown opcode (no provenance note) |
| Preserve raw vs resolved | Extractors build new arrays/objects; the original bytes are not retained alongside the parse (no raw+resolved pair in the output) | **Partial** — the parse is produced, but the raw source is not kept beside it in these scripts |
| Preserve multiplicity/order | `extract_npc_relations.ts` pushes models/anims in opcode order (arrays); decoder struct fields are ordered | **Strong by construction**, not explicitly documented as a preservation rule |
| Integrity ≠ completeness | **No SHA-256 evidence hashes** (`sha256`: 0 files in decoder/scripts; `hash` hits are crc32/webpack/cacheindex, not evidence hashes); no count/truncation metadata in outputs | **Gap** |
| Negative findings survive | `extract-unified.js`: `catch { /* skip failed object defs */ }` — **silently skips** failed objects; no reason/scope recorded | **Gap** (failures not preserved with scope) |
| Resolution ≠ verification | `extract_cache_logic.ts`: "Sovereign Varbit Preservation" (preserves varbits) but no counts/hashes/source; `extract-unified.js` produces a consolidated view without per-object provenance | **Partial** |

## 3. What this shows

- **Operational strength:** the decoder is a mature, typed, fail-fast, version-gated parser with a debug opcode trace; it preserves order/multiplicity by construction and deliberately replicates legacy behavior. That is real working-software reverse engineering, not just documented principle.
- **Provenance weakness:** the extraction path has **no SHA-256 evidence hashing, no count/truncation metadata, no raw+resolved pairing, and some silent skipping** (`extract-unified.js` catch-all). So "manifest principles" are only partly embodied: surfacing and order are strong; integrity/completeness and negative-finding preservation are weak.
- This matches the analysis's point: RSMV is a **mature operational foundation** whose **provenance bookkeeping** is a different (weaker) dimension — a project can be highly functional while its provenance is incomplete. RSMV is a good **reference for reverse-engineering practice**, not proof that every other project's claims are established.

## 4. Honesty / scope

Read-only; no RSMV changes. Findings describe the working-tree files read; the full extraction pipeline (`extract/`, `extracted_items/`, other tooling) was not exhaustively read, so the provenance assessment is limited to the scripts above. No generation/verification run that writes into RSMV.
