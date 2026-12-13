# RSMV dependency & capability trace (2026-12-11)

**Status:** Read-only dependency/capability trace. RSMV unmodified. No runtime executed; "exercised" below means *wired by an import/call edge*, not *run here*. Scope: 938 code files (.ts/.js/.cjs/.mjs) scanned for importers; entry points checked; RSMVCacheDB/storage keywords inspected. Working tree, not commit-verified.

**Three attribution categories:** Inherited (upstream Skillbert RSMV) · Extended (added/materially changed in this tree) · Novel composition (new workflows from connecting the two). Not every capability is the extension; composition is credited separately.

## 1. Entry points
`src/cli.ts`, `src/main.ts`, `src/model-viewer.ts`, `src/standalone/` (dir; `standalone/index.ts` not found — entry filename differs). CLI/commands: `src/cli.ts`, `clicommands.ts`, `cliparser.ts`, `consoletools.ts`.

## 2. Import/call-path graph (actual importers, regex over code files)

| Module | Importers | Reading |
|---|---|---|
| `opdecoder` | **143** | Central decode primitive: 3D conversion (`rt7model.ts`, `modeltothree`), frame verification (`verify_frames`/`verify_anim_transform`/`test_script_struct`), forensics (`scratch/*`, `scripts/.pog2/sovereign/cache_npc_forensics.ts`), etc. |
| `scriptrunner` | **37** | Runtime/CLI hub: `cli.ts`, `clicommands.ts`, `cliparser.ts`, `consoletools.ts`, `cache/autocache.ts`, `cache/classicloader.ts`, `clientscript/index.ts`, `callibration/callibrator.ts`, `typescript/extractmodule.ts`, etc. |
| `legacycache` | **12** | Foundational cache backend: `classicloader.ts`, `3d/classicmap`, `3d/mapsquare`, `3d/modelnodes`, `3d/modeltothree`, `3d/scene/index`, `cache/classicloader`, `cache/index`, `parser/filetypes`, `scripts/dependencies`, `scripts/filetypes`. |
| `opcode_reader` | **11** | Opcode dispatch/deob: `opdecoder.ts`, `clientscript/callibration/callibrator.ts`, `parser/jsondecoders.ts`, `buildfiletypes`, `testdecode`, `.pog2` debug scripts. |
| `classicloader` | **8** | 3D/map cache loader hub: `3d/classicmap`, `3d/modelnodes`, `3d/modeltothree`, `3d/scene/index`, `cache/autocache`, `map/mapcli`, `scripts/filetypes`. |
| `memorycache` | **2** | `3d/modeltothree` (+ .d.ts). |
| `clientscript/interpreter` | **2** | Narrow bridge: `src/scripts/renderrsinterface.ts` (+ .d.ts) only. |
| `RSMVCacheDB` | **1** | `src/scripts/extract_spatial_grounding.ts` (SQLite cache: sqlite/prepare/insert present; no explicit raw/parsed field names). |
| `SovereignWorldLoader` | **1** | `src/viewer/RSSpatialManager.ts`. |
| `tools/auditors`, `tools/spatial`, `extract_npc_relations`, `decode_kinematics` | **0** | Standalone investigative scripts (invoked directly), not library imports. |

## 3. Representative data paths and representation changes

**(a) 3D / map path**
`legacycache` (12) ← `classicloader` (8) ← `3d/modeltothree`/`modelnodes`/`classicmap`/`scene/index`, `map/mapcli`, `cache/autocache`, `parser/filetypes`, `scripts/filetypes`; decode via `opdecoder` (143) ← `opcode_reader` (11) ← `callibrator`/`jsondecoders`/`buildfiletypes`.
Representations: **bytes → cache entry → decoded structs (opdecoder/opcode_reader) → typed models/objects (modeltothree/scene) → viewer**. Raw opcode visibility: `opcode_reader` keeps the opcode in a hidden `$opcode`/debug trace (not emitted into the result) — raw opcode retained as metadata, not as a result field.

**(b) Client-script path**
cache clientscripts → `opcode_reader` (with `callibrator` deobf) → `clientscript/interpreter` (2 importers: `renderrsinterface`) → `scriptrunner` (37 importers incl. cli/cache/autocache/clientscript index/extractmodule) → `renderrsinterface` (the interpreter's only importer).
Representations: **raw clientscript bytes → deobfuscated opcodes (callibrator) → interpreted ops → executed/analyzed (scriptrunner) → rendered interface (renderrsinterface)**. The interpreter is a narrow bridge, not a broad runtime hub.

**(c) Sovereign / interface / spatial path (standalone + single wiring)**
`tools/auditors`, `tools/spatial`, `extract_npc_relations`, `decode_kinematics` are standalone (0 importers); `RSMVCacheDB` (1: `extract_spatial_grounding`); `SovereignWorldLoader` (1: `RSSpatialManager`); writers of extracted outputs include many `scripts/.pog2/sovereign/*` extractors plus `src/scripts/*`, `src/tools/decode_kinematics_live.ts`, `src/logic/SovereignVarbitBridge.ts`, `src/parser/filetypes.ts`, `scripts/convert-to-unified.js`, `extract-unified.js`, `extract_cache_logic.ts`.
Representations: **cache/raw → parsed JSON evidence** (extractors) → `extracted_layers/`/`cache/`/`test_extract/`; grounding/persistence via `RSMVCacheDB` and `SovereignVarbitBridge`.

## 4. Where raw evidence is retained vs discarded (honest)
- Retained-as-metadata: opcode in hidden `$opcode`/debug trace (`opcode_reader`).
- Retained as captured outputs: `extracted_layers/` (115 .json), `cache/` (14 incl 6 sqlite3), `test_extract/` (11), `model_scan/` (1), `pedestal_chain/` (1), `scratch/` (30), `generated/` (80), `opcodes/` (50).
- **Not explicitly evidenced:** whether extractor outputs retain the original bytes alongside parsed JSON, and whether `RSMVCacheDB`/`legacycache`/`memorycache` retain raw entries internally (keyword `raw`/`parsed` = 0 in RSMVCacheDB; storage abstraction differs). Treat raw-retention as **not established** from the inspected paths, not as proven discard.

## 5. Captured outputs corresponding to the paths
`extracted_layers/` 115 · `cache/` 14 (8 json + 6 sqlite3) · `test_extract/` 11 · `model_scan/` 1 · `pedestal_chain/` 1 · `scratch/` 30 · `generated/` 80 · `opcodes/` 50 · `scripts/.pog2/sovereign/` 505 · `scripts/training/` 2 · `scripts/interface/` 4.

## 6. Which connections are actually exercised (wired vs run)
- **Wired (import/call edges exist):** `opdecoder` (143), `scriptrunner` (37), `legacycache` (12), `opcode_reader` (11), `classicloader` (8), `memorycache` (2), `clientscript/interpreter` (2), `RSMVCacheDB` (1), `SovereignWorldLoader` (1).
- **Standalone / investigative (0 importers):** `tools/auditors`, `tools/spatial`, `extract_npc_relations`, `decode_kinematics` — invoked as scripts, not library-wired.
- **Executed/verified by me:** NOT PERFORMED. Presence of edges = wired; runtime exercise is a separate step.

## 7. Attribution by layer
- **Inherited:** cache acquisition/decoding (`legacycache`/`memorycache`/`RSMVCacheDB`, `opcode_reader`/`opdecoder`), model extraction (`rt7model`/`modeltothree`), map rendering (`classicmap`/`mapsquare`), client-script deobfuscation (`callibrator`/`callibration`).
- **Extended:** `clientscript/interpreter.ts` + `scriptrunner.ts` as a script runtime/CLI hub; `tools/auditors`/`tools/spatial` reconstruction; `SovereignWorldLoader`/`RSSpatialManager`; `src/logic`/`headless`/pedagogy; the `.pog2/sovereign/` extraction pipeline.
- **Novel composition:** decode→interpret→reconstruct→visualize→explain (the (a)/(b)/(c) paths); `logic_joiner`/`analyze_interface_connections`/`SovereignVarbitBridge`; the 505-file `.pog2/sovereign/` pipeline; the `RSMVCacheDB`-backed spatial grounding.

## 8. Honesty / scope
Read-only; no RSMV changes; no runtime executed (wired ≠ run). Importers counted by regex over 938 code files; some entry filenames/indirect edges may differ. Raw-retention and internal cache storage not fully established. Working tree, not commit-verified. This is an evidence-backed architecture of wired capability; independent verification and runtime exercise remain the next steps, not assumed.
