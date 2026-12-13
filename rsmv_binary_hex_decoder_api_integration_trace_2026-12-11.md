# RSMV binary → hex → decoder → API integration trace (2026-12-11)

**Status:** Binary/hex/decoder/API integration trace. Read-only; no runtime execution, no repo modification, no commits, no promotion. Complements the four prior artifacts (`rsmv_capability_first_architecture_inventory_2026-12-11.md`, `rsmv_dependency_capability_trace_2026-12-11.md`, `rsmv_behavioral_capability_characterization_2026-12-11.md`, `rsmv_frontend_rendering_and_sidebar_layer_trace_2026-12-11.md`). This is the seventh architectural investigation: the data lifecycle **API / BIN / CACHE → BYTES → HEX/BINARY → FORMAT DECODERS → STRUCTURED → RECONSTRUCTION → SIDEBAR / RENDERER / EXPORT**. Grounded by local file/occurrence verification in `rsmv-upstream` (938 code files) — not runtime proof. Working tree, not commit-verified.

**Governance unchanged:** read-only; no runtime; no edits/commits/promotion. Wired does not mean executed. Missing measurements remain `null` with reasons. An absent measurement is `null` + reason, never an invented zero. Attribute conservatively.

**Three-way attribution (kept separate, per the brief):** (1) **Native RSMV cache/binary decoders** (legacycache/memorycache/classicloader/RSMVCacheDB/opcode_reader/opdecoder/parsers/interpreter); (2) **Additional hex/binary forensic extractors** (dump_dbrow_hex, fast_byte_scan, extract_strings_v2, gen_dbrows_opcodes, .pog2 sovereign extract/ingest tools); (3) **External API integrations** (scripts/.pog2/interface + .pog2/sovereign fetch/HTTP callers). Shared infrastructure is allowed; attribution is not.

## 1. Component inventory (bridge components, with import evidence)
| Component | Architectural responsibility | Import evidence |
|---|---|---|
| `legacycache` | Legacy cache acquisition/reading | 12 importers (central hub) |
| `memorycache` | In-memory cache access | 2 importers |
| `classicloader` | Loader orchestration | 8 importers |
| `RSMVCacheDB.ts` | SQLite-backed cache access | 1 importer |
| `opcode_reader.ts` | Binary opcode parsing | 11 importers |
| `opdecoder.ts` | Central decoding/interpretation | 143 importers (central hub) |
| `src/parser/jsondecoders.ts` | Structured decoding | (core parser layer) |
| `src/parser/filetypes.ts` | File-type recognition/routing | (core parser layer) |
| `src/clientscript/interpreter.ts` | Client-script execution semantics | 2 importers |
| `src/scriptrunner.ts` | Processing/tool execution | 37 importers (central hub) |
| `modeltothree.ts` | Structured model → renderable geometry | (core 3D layer; 13 `dependencies` hits incl. `modeltothree`) |

The three central hubs — `opdecoder` (143), `scriptrunner` (37), `legacycache` (12) — carry most call paths; `opcode_reader` (11) and `classicloader` (8) support them. A high importer count proves the component is wired, not that it is exercised in any path.

## 2. Acquisition and binary access (Layer A/B)
- **Sources:** local BIN/cache directories, remote APIs, OpenRS2, user-selected sources (per the brief). Local format variants: older `.dat`+`.idx`; newer `.dat2`+`.idx`.
- **Accessors:** `legacycache`, `memorycache`, `classicloader`, `RSMVCacheDB` (SQLite). `src/cache/` also holds `downloader.ts`, `openrs2loader.*`, `compression.ts`, `index.ts` (cache index), plus root `compression.ts`/`xtea.ts`/`crc32util.ts`.
- **Forward vs backward:** forward = bytes → object; backward = rendered object → originating cache entry/archive/file ID/binary/decoder (forensic provenance). The backward trace is the provenance-critical direction and is not proven by file existence alone.

## 3. Hexadecimal and byte decoders (Layer C) — catalog with evidence
Hexadecimal inspection and byte parsing are real and widespread, but concentrated in distinct roles:
- **Byte readers / buffer parsing:** `opcode_reader.ts`, `opdecoder.ts`, `rsmv_parser_core.ts`, `utils.ts`, `compression.ts`, `crc32util.ts`, `xtea.ts` (32 files mention `ByteBuffer`/`DataView`/`getUint8`/`readInt`/`readShort`). The core parser + compression + util layers own the byte primitives.
- **Hexadecimal inspection:** `dump_dbrow_hex.ts` (root hex dumper), `opcode_reader.ts`, `rsmv_parser_core.ts`, `gen_dbrows_opcodes.js`, `generated/cacheindex.js`, `generated/mapsquare_tiles.js`, `generated/npcs.js` (60 files mention hex/toHex). Hex serves both inspection and round-trip encoding; `dump_dbrow_hex` is a forensic/debug tool, not the semantic decoder.
- **Decoder registry:** 180 files reference `opdecoder`/`parserFunctions`/`parserPrimitives`/`hardcodes` (e.g. `decode_frame.ts`, `rt7model.ts`, `test_script_struct.ts`, `verify_anim_transform.ts`, `verify_frames.ts`). The registry is pervasive; per-format decoders (RT7 model, script structs, anim transforms) sit alongside the central `opdecoder`.
- **Four operations kept distinct:** (1) hex inspection (bytes→hex), (2) binary parsing (ints/strings/offsets/flags/variable fields), (3) container decoding (decompress/decrypt/extract archive), (4) semantic decoding (field meaning in a specific RS format). A readable hex dump does not imply semantic decoding.
- **Provenance retention:** the opcode reader retains hidden `$opcode` metadata in certain decoded objects (per prior audit). Whether that mechanism is consistent across the other decoders is an open investigation, not a finding.

## 4. Compression and encryption (Layer C, transformations)
- **XTEA:** `xtea.ts` (root) + `src/libs/xtea.d.ts`; `compression.ts` (root) and `src/cache/compression.ts` also reference it (12 files total).
- **CRC32:** `crc32util.ts` (root) + widespread use in `src/3d/classicmap.ts`, `mapsquare.ts`, `modeltothree.ts`, `materials/sprite.ts`, `src/cache/downloader.ts`, `src/clientscript/index.ts`, etc. (20 files).
- **BZip2:** `src/libs/bzip2fork.ts` + `compression.ts` + root `compression.ts` (6 files).
- **Gzip/zlib/inflate/deflate:** 35 files — real across `compression.ts`, `webpack*.js`, generated/cacheindex.js, and scratch analysis tools; decompression is a genuine path, though spread across build/generated/tooling.
- **Whirlpool:** only `src/tools/auditors/map_all_boundaries.ts` (1 file) — this reads as an auditor/validation use, not the core cache loader. Treat Whirlpool's role as unverified pending caller tracing; do not assume it is in the acquisition path.
- **Encrypt/decrypt/cipher:** 10 files — `compression.ts`, `xtea.ts`, `generated/cacheindex.js`, `src/cache/compression.ts`, `src/libs/proctexes.js`, `src/libs/xtea.d.ts`, `.pog2/sovereign/HitmarkForensics.ts`, etc. Encryption references cluster in the cache-compression and XTEA layers.

**Distinguish actual implementations from references.** `compression.ts`/xtea/bzip2fork/crc32util are the implementation surfaces; `proctexes.js`/`xtea.d.ts`/`cacheindex` are supporting/interface/generated. Whirlpool is an auditor hit — implementation role not established.

## 5. Format-specific decoding (Layer D)
- **Models:** `rt7model.ts` (RT7), `modeltothree.ts` (structured→geometry), `opcode_reader.ts`/`rsmv_parser_core.ts` (model reads).
- **Scripts:** `src/clientscript/interpreter.ts` (execution semantics) + `src/scriptrunner.ts` (execution/tooling) + `decode_frame.ts` (frame/script decoding).
- **Maps:** `src/map/` (backends/chunksummary/collisionimage/layers/svgrender/varianttracker) + `3d/mapsquare.ts`/`classicmap.ts`.
- **Animations:** `verify_anim_transform.ts`/`verify_frames.ts` (verification harnesses), `decode_frame.ts`.
- **Interfaces/sprites/config:** `src/parser/jsondecoders.ts`/`filetypes.ts`, `viewers/*`, `src/viewer/jsonsearch.tsx`.
- **Config definitions:** `generated/cacheindex.js` and parser layers.

## 6. API connectivity (Layer E / API)
- **HTTP/API surface:** 50 files mention `fetch(`/`axios`/`express`/`router`/`listen(`/`https?://`/`/api/`/`endpoint`. They **cluster in `scripts/.pog2/interface/` (capture_plan, debug_tools, ground_sovereign_substrate, ingest_full_reference_sets) and `scripts/.pog2/sovereign/` (audit_workers, cache_generalization_ingest, test_substrate)** plus tool scripts — i.e. the API connectivity surface is predominantly **sovereign/tool-side**, not (yet) proven as a viewer/backend server.
- **Implication:** the frontend and CLI may share core decoders (opdecoder 143 / scriptrunner 37 importers) but separate top-level integrations (viewers vs CLI) need caller-level confirmation. "Shares the underlying decoding functions" is the likely shape; "separate implementations" is not established. Do not conflate a fetch call with an endpoint contract.

## 7. Frontend consumption and reconstruction (Layers F/G)
- **Frontend:** `scenenodes.tsx` modes + `tabs/` + `3d/` + `threejsrender.ts`; entity/spatial/structural/relationship/processing layers per the frontend trace. `useAsyncModelData` (2 hits: avatar/simplemodes) bridges selection→reconstruction; `GraphSearchView` (2: scenenodes/search) for relationships.
- **Reconstruction:** `modeltothree.ts` + `3d/scene/` + `src/map/`; `src/parser/jsondecoders.ts`/`filetypes.ts` produce structured data the 3D/map layers consume.
- **Shared vs separate:** the viewer and CLI import the same core (`opdecoder`, `scriptrunner`), so a shared decoding core is highly likely; per-consumer wrapper differences are not proven.

## 8. Extraction and export (reverse direction)
- **Export paths:** `opcode_reader.ts`, `rsmv_parser_core.ts`, `rt7model.ts` (gltf/obj/stl/ply/toDataURL — 63 files), plus `scripts/convert-to-unified.js` + `scripts/extract-unified.js` (unified JSON), and `.pog2/sovereign/extract_*` (directional collision, tools). Export spans model/core and tooling.
- **Extraction writers:** the same core that decodes feeds writers; whether the writer preserves original bytes/offsets/decoder metadata is the provenance question (next section), not assumed.

## 9. BIN-to-extracted-artifact mapping and provenance/retention matrix
- **Mapping:** each extracted artifact should be traceable to (source BIN/archive, build number, file ID, archive ID, offsets, decoder, opcode set, transformation history). `dump_dbrow_hex` and the hex dumper/parser layers expose raw bytes; whether that provenance survives into JSON/GLTF/OBJ output is **unverified** — the pipeline is assumed to progressively convert, and loss of original representation is a risk, not a confirmed fact.
- **Retention matrix (per artifact):** original bytes — ?; offsets — ?; archive/file ID — ?; build number — ?; opcode values (`$opcode`) — partial (opcode reader, certain objects); transformation history (XTEA/CRC/zlib/bzip2) — ?. Mark each `null` + reason until traced; do not infer retention from readable hex.
- **Opcode metadata consistency:** `$opcode` exists in certain decoded objects (prior audit). Consistency across other decoders is an open check.

## 10. Unconnected / standalone tools (not auto "dead code")
Standalone tools without importers are candidates for investigation, not dead code: e.g. `dump_dbrow_hex.ts`, `fast_byte_scan.ts`, `extract_strings_v2.ts`, `gen_dbrows_opcodes.js`, `rsmv_parser_core.ts` (if it lacks importers), and `.pog2/sovereign` extract/audit tools. Some are build/generated/generated-index helpers. Each needs its own call-path check before any label.

## 11. Seven-tier verification classification (applied per claim)
1. **Not established** — no evidence.
2. **Investigative** — file/occurrence evidence exists, behavior not run.
3. **Implemented** — code/definition present on disk.
4. **Wired** — importers/call graph show integration.
5. **Operational** — actual run produced output (not done here).
6. **Independently verified** — external/independent confirmation (not done here).
7. **Demonstrated end-to-end** — full path exercised with evidence (not done here).
Most findings in this trace are tier 2–4 (investigative/implemented/wired); runtime is deliberately not executed.

## 12. Eight concrete traces (read-only scope)
1. **BIN acquisition** — sources, formats, index readers, archive access, remote retrieval.
2. **Hex/byte decoders** — every hex conversion, byte reader, buffer parser, opcode reader, decoder registry (catalog above).
3. **Compression/encryption** — XTEA/CRC/Whirlpool/BZip2/Gzip/zlib; implementation vs reference (section 4).
4. **Format-specific decoding** — models/animations/maps/interfaces/sprites/config/scripts ↔ decoders (section 5).
5. **API connectivity** — HTTP endpoints/cache APIs/filesystem/CLI/internal calls (section 6; caller-level pending).
6. **Frontend consumption** — which sidebar components call which loaders and receive which representations (frontend trace).
7. **Extraction/export** — decoded → JSON/GLTF/OBJ/images/maps (section 8).
8. **Provenance/retention** — original bytes/offsets/archive/file/build/opcode/transformation history (section 9; mostly `null` + reason).

**Forward:** raw binary → rendered object. **Backward:** rendered object → originating cache entry/archive/file ID/binary/decoder. The backward trace is the forensic-provenance direction and is the priority for the next step.

## 13. Deliverables and audit boundaries
This artifact supplies: component inventory (section 1), import/call graph evidence (section 1 + prior trace), acquisition→decoder dependency (sections 2–4), hex/binary decoding catalog (section 3), API endpoint/caller inventory (section 6, caller-level pending), decoder→sidebar mapping (section 7), decoder→renderer mapping (frontend trace), BIN-to-extracted-artifact mapping (section 9), provenance/retention matrix (section 9), unconnected/standalone tools (section 10), and seven-tier classifications (section 11).

Used public `master` via GitHub read-only + local working-tree occurrence verification. Did not modify the repo, run the app, execute sidebar/scripts, or independently verify browser/server/runtime behavior. Source = implementation/wiring, not proven operation. Path-fidelity note: master references `scripts/jsonindexer.ts`/`scripts/dependencies.ts`/root `jsonsearch.ts`; locally `src/scripts/dependencies.ts` and `src/viewer/jsonsearch.tsx` exist, and `jsonindexer` is referenced (5) without a matching file found.

**Central finding:** RSMV has the structural substrate of a complete binary-to-semantic-to-visualization platform — shared central hubs (opdecoder 143, scriptrunner 37, legacycache 12), a pervasive decoder registry (180), real byte/hex primitives, compression/XTEA/CRC/BZip2 surfaces, and export paths — but the **integration completeness** (which specific pipelines are wired end-to-end and which provenance survives) is not established by file presence. The next step is caller-level tracing of 1–2 representative forward and backward paths to promote investigative findings to operational/experimental evidence, not another inventory.
