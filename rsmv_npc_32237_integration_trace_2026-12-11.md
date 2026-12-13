# RSMV NPC 32237 (Bee Marley) — forward/backward integration trace (2026-12-11)

**Status:** Controlled integration trace for one NPC record. Read-only; no runtime execution, no RSMV edits/commits/promotion. Grounded by the audit manifest `provenance_audit/manifest_npc_32237.json` (11,848 bytes) and local occurrence checks in `rsmv-upstream` / `rsmv-upstream-check`. Working tree, not commit-verified. This is the record-level companion to the `model.glb` trace; it does not replace it.

**Target record (as supplied):**
```
{
  "animation_group": 4822,
  "unk_1A": 5,
  "unknown_B3": {"unknown_1":16234,"unknown_2":15334,"unknown_3":16234,"unknown_4":-16234,"unknown_5":15634,"unknown_6":-16234},
  "actions_0": "Talk to",
  "scaleXZ": 200, "scaleY": 200, "unknown_8C": 30,
  "ambient_sound": {"unk1":57940,"unk2":57940,"unk3":57940,"unk4":57940,"unk45":7},
  "unknown_A4": {"unknown_1":265,"unknown_2":285},
  "combat": 0,
  "name": "Bee Marley",
  "models": [137067],
  "headModels": [137068],
  "movementCapabilities": 3,
  "action_cursors_0": 44,
  "$fileid": 32237,
  "$decoder": "npcs",
  "$filename": "TIMED_EVENT_BEE_TLE_BEE_FLAVOUR_2"
}
```

## 1. Provenance status of the record itself
The record is **object-level provenance-bearing**: `$fileid` 32237, `$decoder` `npcs`, `$filename` `TIMED_EVENT_BEE_TLE_BEE_FLAVOUR_2` identify the cache entry and decoder. This is the opposite of `model.glb`, which carried no identity. The record is a *declaration*; geometry is joined only through the model IDs (`137067`, `137068`). So the bridge key is the model ID — a rendered mesh exported from this NPC would carry no record identity unless a sidecar/manifest is attached (same gap as the GLB).

## 2. Field disposition (from the audit manifest)
**Known fields (16 entries in `fields`):** name → NPC renderer/UI (display); animation_group `bas_4822` → animation engine → model rendering; models `[137067]` → 3D rendering pipeline; headModels `[137068]` → 3D rendering/chat bubble; action_cursors_0 `cursor_44` → UI interaction layer; ambient_sound (4 slots + unk45) → audio; combat → combat; movementCapabilities → movement; scaleXZ/scaleY → scaling; actions_0 → interaction/UI.

**Resolved references (5):** animation_group `bas_4822` → `BUMBLEBEE_PET`; models `model_137067` → `INSECT_FLYING_BUMBLEBEE`; headModels `model_137068` → `INSECT_FLYING_BUMBLEBEE_CHAT`; action_cursors_0 `cursor_44` → `CURSOR_TALKTO`; ambient_sound.unk1-4 `sound_57940` → `EASTER25_BEEKEEPING_WASP_WINGS_01` (4 slots, same sound, preserved as 4 — not normalized to 1).

**Unknown semantics (5), reader/consumer null, preserved, unverified:**
- `unknown_1A` = 5 (int).
- `unknown_8C` = 30 (int).
- `unknown_B3` = ordered 6-element signed list `[16234, 15334, 16234, -16234, 15634, -16234]` — order/sign/multiplicity preserved, not absolute-value-normalized.
- `unknown_A4` = ordered 2-element `[265, 285]`.
- `unk45` = 7 — **appears in both top-level and ambient_sound**; dual placement preserved, not merged.

**Count note (flagged, not silently reconciled):** `classification_summary` says total_fields 18 (8 observed + 5 resolved + 5 unresolved), but `fields` has 16 entries and `unknown_fields` has 5 → 21 declared entries. A plausible reconciliation is excluding the 3 metadata keys (`$fileid`/`$decoder`/`$filename`) from the field count (21 − 3 = 18). This is a hypothesis; the manifest's arithmetic and the entry lists should be reconciled before relying on the totals.

## 3. Forward trace (record → scene/renderer)
- Record → resolved references (section 2) → model IDs `137067`/`137068`.
- Consumer wiring exists: `3d/scene/avatar.ts`, `3d/modeltothree.ts`, `useAsyncModelData` (avatar/simplemodes) — the 3D pipeline path for NPC/avatar reconstruction is implemented/wired at the schema level.
- **Model mesh files for 137067/137068 are not present** in `rsmv-upstream/extracted_layers/model_137067.jsonl` / `model_137068.jsonl` (and `rsmv-upstream-check` has no `extracted_layers` directory). So the forward path is **wired/implemented up to the model ID**, but **geometry attachment is Not established** on disk — null + reason, not an inferred mesh.
- No runtime rendered this NPC (governance: no runtime).

## 4. Backward trace (geometry → record)
- If a mesh is rendered: mesh → model ID `137067`/`137068` → NPC record `$fileid` 32237 via `$decoder` `npcs` / `$filename` → `src/opcodes/npcs.jsonc` / `generated/npcs` (build-specific opcode layout) → NPC major archive/file/build → original bytes.
- The record anchors backward at the object level; a bare mesh does not (gap edge). The model ID is the join key. The reverse of the GLB case: here the *record* carries identity; the *mesh* would not.
- Model-ID → model-file lookup is **not established** for these two IDs in the current extracted layers (no model_*.jsonl); this is the concrete gap to close before a full backward run.

## 5. Unknown-field treatment
Preserved exactly: ordered arrays (B3 6-element signed; A4 2-element), dual `unk45` placement, int values (1A=5, 8C=30), and the 4-slot ambient sound. Not normalized, not collapsed, not interpreted. Readers/consumers null are **scope-limited** findings (per the unified taxonomy: no consumer in scope is not a global conclusion — the interpreter/third-party/OS/external tooling may consume them). They are not dead code by default.

## 6. Evidence table (six levels as specified)
| Transition | Level | Basis |
|---|---|---|
| Record/JSON + manifest present, fields/unknowns preserved | Implemented | manifest 11,848 bytes; entry lists |
| Resolved references (5) | Wired | cross-references resolved to names; resolution sources not runtime-traced |
| Consumer wiring (name/animation/models/cursor/sound) | Implemented/Wired | schema/consumer paths in repo |
| Model geometry 137067/137068 attachment | Not established | no model_*.jsonl in extracted_layers |
| Unknown field semantics/readers/consumers | Not established | reader/consumer null; preserved/unverified |
| Runtime render/export of this NPC | Not performed | governance |

## 7. Provenance-preserving graph (draft)
`record 32237` ($fileid/$decoder/$filename) → fields → 5 resolved refs → model IDs 137067/137068 → **[gap: no model files in extracted_layers]** → scene/renderer; reverse edges same. Unknown-field edges are "preserved, semantics open." Contrast with the GLB trace: the GLB had no identity node; this record has an identity node but the mesh side lacks it — the model ID is the only bridge, and it is currently unlinked to geometry on disk.

## 8. Next steps (read-only; no runtime)
1. Locate model 137067/137068 in the cache/model table with real linkage (extract/query), not the id_lookup placeholder — closes the forward geometry gap and enables a full backward run.
2. Trace the `npcs` opcode layout for `unknown_8C`/`unknown_A4`/`unknown_B3`/`unk_1A`/`unk45` against the build-specific decoder — they may be real opcodes with build-dependent meanings, not genuine unknowns.
3. Resolve `unk45` dual placement (top-level vs ambient_sound) and whether it is one semantic or two.
4. Reconcile the manifest count (18 vs 21) explicitly before citing totals.
5. If geometry is found, run the renderer/analysis with the model IDs; then repeat the backward trace from the mesh to confirm the model-ID join.
6. Consider a sidecar manifest (GLB/mesh SHA-256 → record $fileid/decoder/filename) so exported meshes carry provenance, mirroring the record's identity.

## 9. Boundaries
Read-only on RSMV; manifest and record inspected in place; no runtime, no edits/commits/promotion. The manifest is an audit artifact, not runtime proof. Working tree, not commit-verified. GitHub-side hashes not fetched.
