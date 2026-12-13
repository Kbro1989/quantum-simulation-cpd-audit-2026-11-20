# RSMV model integration trace — one 3D model, forward + backward (2026-12-11)

**Status:** Controlled integration trace, first target = one 3D model. Read-only; no runtime execution, no RSMV edits/commits/promotion. Grounded by local inspection of `rsmv-upstream/model.glb` (GLB header/chunks/JSON parsed; hash computed) and by local occurrence checks for the export/analysis paths. Working tree, not commit-verified. This is the forward/backward companion to the seventh integration trace; it does not replace it.

**Target:** `C:\Users\krist\Desktop\rsmv-upstream\model.glb` — 1,680,072 bytes, SHA-256 `c21fe72acb37a5a432cf2382ec2b06bce82239785b3b794d00088d901d49f5de`. GitHub `master` page: 1.6 MB; latest commit `89b7359c0d12e49c16eb7b8d954a12152417e172` ("Add NPC JSON files and implement cache loader functionality"), Sep 28, 2026; raw: `https://github.com/Kbro1989/rsmv/raw/refs/heads/master/model.glb`. (Local hash/size verified; GitHub-side hash not fetched — size matches the page's 1.6 MB.)

## 1. GLB structure inventory (measured, not inferred)
- Container: glTF 2.0 (`glTF` magic, version 2, length == file size); JSON chunk + BIN chunk.
- Generator: `THREE.GLTFExporter` (asset.generator) — produced by a Three.js export, not a custom cache exporter.
- Embedded buffer: 1,141,776 bytes (single embedded buffer, no external URI).
- JSON side: 2,189 bufferViews; 2,169 accessors; 1 scene (root node index 600, unnamed).
- Nodes: 601 total, 555 named; naming is `bone_N`/`root_N` pairs (bone_1/root_1 … bone_15/root_15 seen), i.e. a bone-like hierarchy with no `skin` on any node (0 skins, 0 skinned nodes).
- Meshes: 43, each with 1 primitive. Materials: 22 (all unnamed). Textures/images: 20, all `image/png`, all embedded in the BIN chunk (20 with bufferView).
- Animation: 1 — name `anim`, 1,020 channels / 1,020 samplers.
- Metadata: no `extras` on nodes/meshes; no asset extras; no `rsmv`/`osrs`/`jagex`/`cache`/`modelId`/`model_id`/`npc`/`loc` keywords anywhere in the JSON. (Case-insensitive keyword probe.)

**What this says structurally:** the GLB is a textured, animated, bone-hierarchy asset exported by Three.js. It carries geometry/material/image/animation data, but **no cache or model identity**.

## 2. Forward trace (export side) — where the file is produced
- **Headless avatar CLI:** `src/headless/cli.ts` (36 lines) writes `model.glb` from `ava.modelfile` and `model.png` from `ava.imgfile` (lines 28–29: `await fs.writeFile("model.glb", Buffer.from(ava.modelfile))` and the PNG equivalent). So the root `model.glb` is a headless export output, not a hand-placed asset.
- **Viewer export:** `src/viewer/threejsrender.ts` (1,006 lines) imports `GLTFExporter` and instantiates it at line 780 — the viewer can export the current scene to GLB.
- **GLB analysis:** `src/headless/StructuralAnalyzer.ts` (217 lines) parses GLB and extracts poly count, bone/node/joint counts, materials, dimensions, mesh/animation counts, hierarchy depth, and bone names — the analysis surface that can report on this file.
- **Reconstruction side (model → scene):** `rt7model.ts`, `src/3d/modeltothree.ts`, `src/3d/scene/model.ts`, `src/3d/modelnodes.ts`, `src/3d/mapsquare.ts` carry GLTF/model conversion paths (9 GLTF-related hits).
- **Conclusion for forward:** the export path exists (headless CLI + viewer exporter), and the GLB is a Three.js export of an avatar/scene. Whether `ava.modelfile` is cache-derived is **investigative** — the CLI's model source is not established here.

## 3. Backward trace (GLB → BIN) — what survives
- GLB → JSON chunk (`asset`, `scenes`, `nodes`, `meshes`, `materials`, `textures`, `images`, `animations`, `bufferViews`, `accessors`, `buffers`) + BIN chunk (geometry + 20 embedded PNG images).
- Reconstruction primitives available: accessor geometry (positions/normals/UVs/indices via 2,169 accessors), 43 single-primitive meshes, 22 unnamed materials, 20 embedded PNG textures, 1 animation with 1,020 channels, a bone/root node hierarchy with no skin.
- **Cache identity: absent.** The backward chain stops at the GLB boundary. For each provenance field, current state is `null` (not measured/known), not inferred:
  - Source archive / file ID — absent (no metadata/keywords).
  - Original byte offsets — not represented (glTF bufferViews/accessors are derived views, not original RS offsets).
  - Build/version — absent.
  - Decoder identity/version — absent (generator is THREE.GLTFExporter, not a cache decoder).
  - Opcode values — absent (no opcode metadata in this file).
  - Compression/encryption history — absent.
  - Relationships to other decoded objects — absent (no references/links).
- **Finding:** this GLB cannot be forensically linked to a cache entry on its own. Either it is a headless/sample export that never carried cache metadata, or the export path does not attach extras — both are possible; distinguishing them requires resolving `ava.modelfile` (next step). The file is a valid visualization artifact but a weak provenance artifact.

## 4. External API comparison (OpenRS2 Archive)
- The documented OpenRS2 Archive API exposes cache metadata, XTEA keys, individual archive groups and downloadable cache representations (per the supplied reference). It is an **external acquisition/reference** surface.
- Distinguish, not interchange: (a) native RSMV acquisition (`legacycache`/`memorycache`/`classicloader`/`RSMVCacheDB`), (b) external cache retrieval (OpenRS2 API), (c) cache-format conversion (RSMV decoders/exporters), (d) binary decoding inside RSMV (`opcode_reader`/`opdecoder`/parsers). The GLB here sits at (c)/(d) output, with no (a) identity.
- I did **not** call the OpenRS2 API (no runtime); the API description is treated as documented reference, not queried evidence.

## 5. Evidence table per transition (six levels, as specified)
Levels: Investigative (function/implementation located) → Implemented (decoder/transformation exists) → Wired (actual caller/dependency identified) → Operational (execution evidence) → Independently verified (independent reproduction) → End-to-end demonstrated (input traced to final output). "Not established" is the pre-Investigative default.

| Transition | Level | Basis |
|---|---|---|
| GLB file integrity/structure | Implemented | header/chunks/JSON parsed locally; size/hash |
| GLB → glTF reconstruction primitives | Implemented | JSON/BIN structure measured |
| Model → scene (modeltothree/rt7model/model.ts) | Implemented | files present; GLTF/model conversion hits |
| Scene → GLB export (threejsrender GLTFExporter) | Wired | import + instantiation at line 780 |
| Avatar CLI → model.glb write | Wired | cli.ts lines 28–29 write the file |
| `ava.modelfile` cache origin | Not established | source not traced |
| GLB → archive/file/build/opcode/provenance | Not established | no metadata/keywords; null fields |
| Any runtime execution of CLI/viewer/analysis | Not performed | governance: no runtime |

## 6. Provenance-preserving integration graph (draft)
Nodes: `model.glb` (file, hash/size) → JSON chunk (asset/scenes/nodes/meshes/materials/textures/images/animations/bufferViews/accessors/buffers) → BIN chunk (geometry + 20 PNGs) → reconstruction primitives (accessors, meshes, materials, textures, animation channels, node hierarchy). Edges carry the level above. **Gap edge:** no node/edge for source archive, file ID, build, decoder, opcodes, compression history, or cross-object relationships — the graph terminates at the export boundary. Recommended fix (future, not applied): either attach `extras`/metadata at export (model/archive/file/build/decoder/opcode hash) or emit a sidecar manifest keyed by GLB SHA-256 → cache identity; keep the GLB itself unchanged.

## 7. Next steps (read-only investigation; no runtime)
1. Resolve `ava.modelfile` origin in `src/headless/cli.ts` / avatar loader — cache-derived vs sample; this decides whether the GLB is a cache export or a test asset.
2. If cache-derived, confirm the exporter path (does it set extras? does any caller attach a manifest?) before concluding provenance loss.
3. Run `StructuralAnalyzer` on the local GLB (its intended use) to corroborate the counts above — that is an execution of an analysis tool, not the app/runtime; governance still forbids runtime app execution.
4. Repeat the same forward/backward on one more model for comparative identity (does any GLB carry metadata?).
5. Only then promote this trace's Investigative/Implemented/Wired rows to Operational/End-to-end with execution evidence.

## 8. Boundaries
Read-only on RSMV; the GLB was inspected in place and parsed locally (no writes to the repo). No app/CLI/viewer runtime executed, no commits, no promotion. Working tree, not commit-verified. GitHub-side hash not fetched (size matches page). The model is a valid GLB with a bone hierarchy and animation, but it is **not** a provenance-bearing artifact for cache forensics without a manifest or exporter metadata.
