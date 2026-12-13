# RSMV capability-first, five-layer architecture inventory (2026-12-11)

**Status:** Capability-first investigation (systems archaeology). Read-only; RSMV unmodified. **No gap-first scoring.** Scope: the `rsmv-upstream` tree, characterized from a directory/file inventory (counts + key-file sizes) plus earlier reads of `opcode_reader.ts` and three extractors. I did **not** exercise the runtime, so no subsystem is claimed independently verified. Working tree, not commit-verified.

**Method:** Discover → Understand → Demonstrate → Verify → Characterize → only then limitations. Directory/file presence and captured artifacts are evidence of **Investigative / Implemented / Experimentally demonstrated** territory, not proof every subsystem operates. The earlier gap analysis (missing hashes/truncation tags/raw+resolved pairing) was too narrow: it examined the decoder and three extractors and generalized about the whole project. This inventory covers the architecture.

**Classification legend (not interchangeable):** Implemented · Operational · Experimentally demonstrated · Independently verified · Partially implemented · Investigative · Unverified. *Here, "Independently verified" = NOT PERFORMED by me; runtime exercise is a separate step.*

## 1. Inherited capabilities (upstream Skillbert RSMV baseline)

Upstream is a cache downloader, decoder, and model viewer with generated definitions and tooling. The tree carries that baseline plus generated infrastructure.

- **Cache access/download:** `src/cache/` (20), root `cache/` (14: 8 .json + 6 .sqlite3), `src/utils/RSMVCacheDB.ts` (3,632 B), `legacycache.ts`, `memorycache.ts`, `classicloader.ts`, `xtea.ts`, `compression.ts`, `crc32util.ts`.
- **Decoding/schema:** `opcode_reader.ts` (1,691 lines), `opdecoder.ts`, `src/opcodes/` (69), `opcodes/` (50: 39 .jsonc + 11 .json), `generated/` (80: 70 .ts + 9 .js + 1 .json), `src/parser/` (5), `rsmv_parser_core.ts`, `decode_frame.ts`, `utils.ts`.
- **3D reconstruction/model viewer:** `src/3d/` (42), `src/viewer/` (40), `rt7model.ts`, `gltfutil.ts`, root `model.glb`/`model.png`/`model.ogg`.
- **Tier:** Implemented (architectural; entry points and generated artifacts present). Operational for core decode/view is plausible but **not exercised here**.

## 2. Extended capabilities (user additions)

- **Client-script interpretation / runtime behavior:** `src/clientscript/` (29, incl. `interpreter.ts` 30,612 B), `src/scriptrunner.ts` (3,950 B), `src/scriptrunner.d.ts`.
- **Interface reconstruction:** `src/tools/auditors/` (8) — incl. `extract_npc_relations.ts`; `scripts/interface/` (4: `analyze_interface_connections.js`, `copy-assets.js`, `direct_pog2_extract.ts`, `logic_joiner.ts`).
- **Spatial reconstruction:** `src/tools/spatial/` (4), `src/map/` (20), `scripts/spatial_bridge_heatmap.ts`, `scripts/discover_collision_rules.ts`.
- **Pedagogy / structural analysis:** `src/headless/` (6), `src/types/pedagogy.ts` (4,234 B), `src/logic/` (2), `src/rs3shaders/` (8), `src/assets/` (11, incl .mp4), `pedagogy_profile.json`, `src/scripts/` (92 .ts).
- **Sovereign forensics / extraction:** `scripts/.pog2/sovereign/` (505: 429 .ts, 26 .cjs, 14 .json, 14 .txt, 5 .js), `scripts/.pog2/` (512 total incl. `synthesize_barrows_logic.ts`), `scripts/training/` (2 .py: `cross_reference_cache.py`, `scrape_bestiary.py`), `scripts/decode_kinematics.ts`, `grounding_decoder.ts`, `enum_forensics.ts`, `extract_cache_logic.ts`, `extract-unified.js`, `src/scripts/` (92).
- **Captured data artifacts:** `extracted_layers/` (115 .json — captured extraction evidence), `test_extract/` (11 .json), `model_scan/` (1 .json), `pedestal_chain/` (1 .json), `scratch/` (30: 28 .ts + 2 .hex), `generated/`/`opcodes/` (schemas/definitions), `blooming_burrow_entities.json` + `blooming_burrow_anchors.txt`.
- **Tier:** Implemented (entry points) · Investigative (many scripts/experiments) · Experimentally demonstrated where captured artifacts exist (`extracted_layers/` 115, `cache/` sqlite3, `test_extract/` 11, `model_scan/` 1, `pedestal_chain/` 1). Not independently verified by me.

## 3. Cross-system capabilities (decoding × scripts × interfaces × spatial × 3D)

The connectors that make the subsystems interact:

- **Decode → interpret/execute:** `opcode_reader`/`opdecoder`/`src/opcodes` → `src/clientscript/interpreter.ts` + `src/scriptrunner.ts` (run/analyze scripts).
- **Decode → reconstruct interfaces/spatial:** decoded NPC/item/map data → `src/tools/auditors/` (interface reconstruction) + `src/tools/spatial/` + `src/map/` (spatial/terrain) + `src/3d/` (render reconstructed models/scenes).
- **Reconstruct → present:** `src/viewer/` (40, incl. `SovereignWorldLoader.ts` 5,509 B) as the combined viewer; `src/logic/` (2) + `src/headless/` (6) for pedagogy/structural analysis; `scripts/interface/` (`logic_joiner`, `analyze_interface_connections`) and `scripts/.pog2/sovereign/` (505) as combined pipelines.
- **Tier:** Implemented (connectors/entry points present) · Operational not exercised here · Emergent-by-design at this layer. The decode→interpret→reconstruct→visualize→pedagogy chain is architecturally wired; end-to-end operation is **not independently verified**.

## 4. Experimental capabilities (working implementations / repeatable results / captured evidence)

- **Captured evidence present:** `extracted_layers/` (115 .json), `cache/` (14, incl 6 .sqlite3), `test_extract/` (11 .json), `model_scan/` (1 .json), `pedestal_chain/` (1 .json), `scratch/` (30), `generated/` (80 schemas), `opcodes/` (50 definitions), `scripts/.pog2/` (512 incl `sovereign/` 505), `scripts/training/` (2 .py), `scripts/interface/` (4).
- **Forensic/investigative scripts:** `scripts/decode_kinematics.ts`, `discover_collision_rules.ts`, `enum_forensics.ts`, `grounding_decoder.ts`, `spatial_bridge_heatmap.ts`, `extract_cache_logic.ts`, `extract-unified.js`, `test_script_struct.ts`, `verify_anim_transform.ts`, `verify_frames.ts`, `quick_config_scan.ts`, `dump_cache.ts`, `dump_map_names.ts`, `find_*.ts` (locate_havenhythe, find_lumbridge_portals, find_sounds, find_sub_bridge, find_lum_objects, resolve_lum_objects, find_anything), `analyze_lum_truth.ts`, `src/scripts/` (92).
- **Tier:** Experimentally demonstrated where captured artifacts exist; Investigative for scripts without captured outputs; Unverified for anything I have not run. Note: empty output dirs (`extract/`, `extracted_items/`, `save/`, `tmp_items/`, `avatar_models/`, `public/`) show **no captured output present here** — a scope observation, not evidence the corresponding capability is absent (they may simply be unrun). This is not a gap-first claim.

## 5. Emergent capabilities (combined architecture doing what no module can alone)

The combination — `src/opcodes`/`opcode_reader` (decode) → `src/clientscript/interpreter.ts` + `src/scriptrunner.ts` (interpret/run) → `src/tools/auditors/` + `src/tools/spatial/` + `src/map/` (reconstruct interfaces/spatial) → `src/3d/` (render) → `src/viewer/`/`SovereignWorldLoader.ts` (present) → `src/logic/` + `src/headless/` + `src/types/pedagogy.ts` (pedagogy/structural analysis) — plus the 505-file `scripts/.pog2/sovereign/` pipeline and `scripts/interface/` joiners — is an architecture whose whole is more than its parts: decode, interpret, reconstruct across domains, and present/analyze in one workflow. This is **emergent by design** at the architectural level; I have not exercised the full chain end-to-end, so it is characterized as designed/implemented, not independently demonstrated.

## 6. What this changes (and the audit principle)

- RSMV is a **substantial extension** of upstream, not "an opcode decoder with three extraction scripts." The architecture spans cache access, decoding/schema, client-script interpretation/runtime, interface/spatial reconstruction, 3D/viewer, shaders, pedagogy/headless, and a large sovereign forensics pipeline.
- Preserve the seven-tier distinction; do not collapse Implemented/Operational/Experimentally demonstrated/Independently verified/Partially implemented/Investigative/Unverified. **Independently verified = not performed here.**
- Limitations, only now and as boundaries (not deficiencies): runtime exercise not performed; some output dirs empty (scope, not capability absence); the full pipeline not exercised end-to-end. A gap analysis, if desired, is separate and scoped.

## 7. Honesty / scope

Read-only; no RSMV changes. Characterized from a directory/file inventory (counts + key sizes) plus earlier reads of `opcode_reader.ts` and three extractors. Presence of files/dirs is evidence of implemented/investigative territory, **not** proof every subsystem operates; no runtime was executed, so "Operational/Experimentally demonstrated/Independently verified" are assigned only where captured artifacts exist and are otherwise marked Investigative/Unverified/Not performed. Working tree, not commit-verified. Full-pipeline exercise and independent verification are the next steps, not assumed.
