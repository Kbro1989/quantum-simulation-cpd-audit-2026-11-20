# RSMV behavioral capability characterization (2026-12-11)

**Status:** Read-only behavioral characterization. RSMV unmodified; no runtime execution, no edits/commits/checkout/reset, no canonical promotion (per restored rules). This is a **third** artifact — it does not replace `rsmv_capability_first_architecture_inventory_2026-12-11.md` (what exists / how organized / what the combined architecture makes possible) nor `rsmv_dependency_capability_trace_2026-12-11.md` (how components connect / imports / data transformations / attribution). It characterizes **what the systems actually do**, with an evidence trail and a stated verification level per capability. Scope: inspected files only (938 code files scanned for importers; `opcode_reader.ts` read in full; three extractor scripts read; RSMVCacheDB/storage keywords inspected). Working tree, not commit-verified.

**Restored rules applied:** read-only; repository integrity; capability-first not gap-first; attribution Inherited / Extended / Novel composition; evidence preserved (raw/order/multiplicity/unresolved/provenance); seven-tier verification; no generalization beyond inspected files and actual evidence; wired ≠ executed, zero importers ≠ dead code; limitations after capabilities, not as the organizing premise. Reasoning sequence: Discover → Understand → Demonstrate → Verify → Characterize → Document limitations.

**Governance:** absent measurement = `null` with a reason, never an invented zero; contradictory evidence remains separate until reconciled.

**Verification levels used:** Implemented · Operational · Experimentally demonstrated · Independently verified · Partially implemented · Investigative · Unverified. *Here, Independently verified = NOT PERFORMED (no runtime executed); Operational = plausible but not exercised here.*

## 1. Cache acquisition and data access
- **Behavior:** multiple cache backends — `legacycache` (12 importers), `memorycache` (2), `RSMVCacheDB` (SQLite: sqlite/prepare/insert present; 1 importer `extract_spatial_grounding`), `classicloader` (8 importers) as the 3D/map loader hub. Selection/routing across legacy/memory/SQLite paths.
- **Evidence trail:** `src/utils/RSMVCacheDB.ts` (sqlite/prepare/insert); `src/cache/{classicloader,index,autocache}.ts`; `src/legacycache.ts`; `src/memorycache.ts`; import counts from the dependency trace.
- **Verification level:** Implemented (backends/entry points present). Operational not exercised; Independently verified not performed.

## 2. Binary decoding and opcode interpretation
- **Behavior:** `opcode_reader.ts` (1,691 lines) — fail-fast typed errors (unknown chunk throws, line 152; bounds/string/no-match/unknown-op/accum errors), hidden `$opcode`/debug trace preserving the raw opcode (132/146/207, 149–151), EOF-without-0x00 logged (141–142), buildnr/version gating (1200–1211, 1464–1467, legacy terminator 0xA vs 0 via `lastLegacyBuildnr` 1004/1028), and deliberate legacy-defect replication (16-bit overflow, 1164). `opdecoder.ts` is the central primitive (143 importers).
- **Evidence trail:** `opcode_reader.ts` (full); `opdecoder.ts`; `src/opcodes/` (50 defs); `generated/` (80 schemas); importers (143/11).
- **Verification level:** Implemented + Experimentally demonstrated where captured artifacts exist (`generated/` 80, `opcodes/` 50, `test_extract/` 11, `model_scan/` 1, `verify_frames`/`verify_anim_transform` scripts). Independently verified not performed.

## 3. Client-script execution
- **Behavior:** cache clientscripts → `opcode_reader` (with `callibrator` deobf) → `clientscript/interpreter.ts` (30,612 B) → `scriptrunner` (37 importers: cli/cache/autocache/clientscript index/extractmodule) → `renderrsinterface` (the interpreter's only importer, a narrow bridge). Script execution/analysis via `scriptrunner`.
- **Evidence trail:** `src/clientscript/interpreter.ts`; `src/clientscript/callibration/callibrator.ts`; `src/scriptrunner.ts`; `src/scripts/renderrsinterface.ts`; importer counts (interpreter 2, scriptrunner 37, opcode_reader 11).
- **Verification level:** Implemented (pipeline wired). Operational not exercised; Investigative for the narrow interpreter→renderrsinterface bridge. Independently verified not performed.

## 4. Model, animation, and spatial reconstruction
- **Behavior:** 3D via `rt7model`/`modeltothree` (opdecoder-backed), `3d/classicmap`/`mapsquare`/`scene`, `src/map/` (20); spatial tooling standalone (`tools/spatial/` 4) + `src/map/`; animation verification via `verify_frames`/`verify_anim_transform`/`test_script_struct`; captured outputs `extracted_layers/` (115 .json).
- **Evidence trail:** `src/3d/` (42), `src/map/` (20), `src/tools/spatial/` (4), `rt7model.ts`, `verify_*` scripts, `extracted_layers/` (115).
- **Verification level:** Implemented (3D/map code + entry points) and Experimentally demonstrated where captured outputs exist (`extracted_layers/` 115, `verify_*`). Investigative for standalone spatial tooling. Independently verified not performed.

## 5. Interface reconstruction and relationships
- **Behavior:** `tools/auditors/` (8 incl. `extract_npc_relations.ts` — breaks on unknown opcodes rather than skipping, builds models/anims in read order) and `scripts/interface/` (4: `logic_joiner`, `analyze_interface_connections`, `direct_pog2_extract`, `copy-assets`) reconstruct interfaces/relationships; `extracted_layers/` (115) captures outputs. The clientscript interpreter→`renderrsinterface` bridge is narrow (2 importers).
- **Evidence trail:** `src/tools/auditors/` (8), `src/tools/auditors/extract_npc_relations.ts`, `scripts/interface/` (4), `extracted_layers/` (115), importer counts (auditors 0, interpreter 2).
- **Verification level:** Investigative (standalone auditors) + Experimentally demonstrated where captured outputs exist (`extracted_layers/` 115). Implemented for the narrow interpreter bridge. Independently verified not performed.

## 6. Viewer and presentation behavior
- **Behavior:** `src/viewer/` (40 incl. `SovereignWorldLoader.ts` 5,509 B ← `RSSpatialManager`), `3d/scene/index`, `model-viewer.ts`, CLI; presentation of reconstructed models/scenes/interfaces.
- **Evidence trail:** `src/viewer/` (40), `SovereignWorldLoader.ts`, `RSSpatialManager.ts` (1 importer of the loader), `src/model-viewer.ts`, `3d/scene/index`.
- **Verification level:** Implemented (entry points/paths present). Operational not exercised. Independently verified not performed.

## 7. Cross-system data transformations
- **Behavior:** the three traced paths — (a) 3D/map: `legacycache`←`classicloader`←(3d/map/cache/autocache/parser/scripts)←`opdecoder`(143)←`opcode_reader`(11)←callibrator/jsondecoders; (b) client-script: opcode_reader+callibrator→interpreter→scriptrunner(37)→renderrsinterface; (c) Sovereign/interface/spatial: standalone auditors/spatial/decode_kinematics + `RSMVCacheDB`(1) + `SovereignWorldLoader`(1) + `.pog2/sovereign` extractors + writers (convert-to-unified/extract-unified/extract_cache_logic/src/scripts/SovereignVarbitBridge/filetypes) → parsed JSON.
- **Evidence trail:** dependency trace (import counts per module); writers of extracted outputs; captured artifacts.
- **Verification level:** Implemented (wired paths exist) + Novel composition credited; Operational/executed not performed. Independently verified not performed.

## 8. Error handling, partial recovery, and retained diagnostic evidence
- **Behavior:** fail-fast typed errors in the decoder (unknown chunk throws; bounds/string/no-match/unknown-op/accum/typedef/unresolved-reference errors) with a hidden `$opcode`/debug trace and an EOF log (throw commented out); extractor `extract_npc_relations` breaks on unknown opcodes ("cannot reliably skip… break and take what we got") rather than inventing; `extract-unified.js` has a catch-all skip (a convenience tradeoff). Partial results are not tagged with a truncation boundary in the inspected extractor.
- **Evidence trail:** `opcode_reader.ts` (141–152, 672, 84, 98/293, 956/974, 1008/1015, 1098/1131, 1223); `extract_npc_relations.ts`; `extract-unified.js`.
- **Verification level:** Implemented (error/recovery paths present) + Experimentally demonstrated where captured outputs exist; the "partial-with-boundary" mode is a boundary (not implemented). Independently verified not performed.

## 9. Capabilities not evidenced here
- Runtime execution / independent verification: NOT PERFORMED for any subsystem.
- Raw-bytes retention alongside parsed JSON, and internal cache raw storage: not established from inspected paths (flagged, not asserted as discard).
- Full-pipeline end-to-end operation: not exercised.

## 10. Boundaries (after capabilities, not as premise)
Runtime exercise and independent verification are the next steps; some output dirs are empty (scope, not capability absence); the full pipeline was not exercised. Contradictory or absent evidence remains separate (null + reason) rather than forced into agreement.

## 11. Honesty
Read-only; no RSMV modifications or runtime execution authorized/performed. Characterized from inspected files only; no generalization beyond them. Working tree, not commit-verified. The two prior reports remain separate audit artifacts; this one adds behavioral characterization with per-capability verification levels.
