# REACQ identity and consumer boundary (2026-12-20)

Status: specification only. No producer code changed, no REACQ artifact modified or regenerated,
no consumer added.

## 1. Decision

REACQ-*.json remain standalone evidence. There is no repository reader, nothing validates a record
against its producer, and no record carries producer identity. Therefore REACQ output is not an
input to qualification today.

If a reader is added later it must first validate the producer identity block (section 3) and the
artifact hash against a trusted sidecar (section 4). Until then a REACQ file is a record of what
claimed to happen, not a qualified measurement.

## 2. Artifact identity convention

Future filenames equal the run id:

  REACQ-YYYYMMDD-HHMMSS-<8 hex>.json

The trailing 8 hex characters are the run identity suffix, not a content hash. Content hash lives
in the sidecar manifest. Reason: a content hash changes on any re-serialization and is therefore
not a stable name; the run id is stable and unique.

Historical exceptions, preserved and deliberately not renamed:

  REACQ-20261215-032246-c7ecdd5f.json   run_id ...-0739ef2c   mismatch
  REACQ-20261215-040335-3d001fb5.json   run_id ...-5c9a467a   mismatch
  REACQ-20261215-040749-7a831bd2.json   run_id ...-7a831bd2   conformant

No file in this directory has a filename equal to its content SHA-256. Renaming the two mismatched
files would change the evidence index and any external reference to those paths, so they stay as
historical artifacts with this note as the exception record.

## 3. Producer identity block (required before measurements are collected)

Every future record must carry, computed before the first measurement:

  producer_path
  producer_sha256
  producer_size_bytes
  producer_mtime
  producer_commit            (if the producer is in a git work tree)
  producer_version           (explicit, not inferred from the commit)
  python_executable
  python_version
  run_id
  started_at_utc
  started_at_monotonic_s
  hostname
  platform

Rule: a record with a missing or empty producer_sha256 is not admissible as evidence. The producer
must hash its own file (or a build manifest) before collecting, because hashing after collection
cannot distinguish a producer changed mid-run.

Current known producer, for the record:

  path      scripts/reacquire_hardware_baseline.py
  sha256    ce7feb18677384ef258f72e038cca68b8db286b61fd38f18313383f1ca5803c5
  size      18573 bytes
  mtime     2026-12-14T22:07:06.576807100-0600
  commit    ef28ed4, 2026-12-16T18:18:38-0600
  commit subject "Add comprehensive workspace hardware validation tests with classification and provenance"

The bytes that produced REACQ-20261215-032246 are unknown and are not this file.

## 4. Artifact identity and the sidecar

Each artifact gets <artifact>.manifest.json containing: artifact path, size, sha256, mtime, run_id,
producer_sha256, and the failure/availability record. The manifest's own hash is recorded out of
band in the audit ledger, because a file cannot contain its own final SHA-256 without changing it.

Two identities are kept separate and never conflated:

  producer identity - which executable produced the record
  artifact identity - which exact output bytes were preserved

Existing frozen negative control:

  artifact  forward/hw_telemetry/reacquisitions/REACQ-20261215-032246-c7ecdd5f.json
  sha256    ff6e582e3a085872c47522a9649557e7b9ab09cccb621b14105e7ff3e607c756
  size      29445 bytes
  sidecar   REACQ-20261215-032246-c7ecdd5f.manifest.json
  sidecar sha256 8b339848cf555d52f4fa4adf03b4a43743d42bbffcac6fa0534d459d47f76072
  status    frozen; do not regenerate; sidecar hash still needs an out-of-band ledger entry

## 5. Generation history, not recovery

  2026-11-28T05:17:46.483338+00:00   transcript claim: fingerprint 1923 bytes,
                                     dependency inventory 1801 bytes
                                     status: claim; no payload on disk

  2026-11-29T21:45:00+00:00          environment_fingerprint.json on disk: 1857 bytes,
                                     sha256 88ba352cf4dbd143e5fbbbcc95c98c271d1f05d9ed567223b3f3faded4ff41b0
                                     status: current baseline; this is the hash recorded by REACQ-032246

  2026-12-08T12:28:12.510481+00:00   environment_dependency_inventory.json on disk: 2800 bytes,
                                     top-level keys .venv_p3_audit and .venv_p3_cu12_runtime,
                                     no generated_at field
                                     status: current inventory

The transcript describes files that were later replaced. The correct representation is generation
history with explicit provenance for each generation, not "recovered original bytes".

## 6. Consumer boundary

Current state: zero readers of REACQ-*.json in the repository (verified by search of forward/ and
docs/). The output is a dead-end record.

If a reader is added, it must:

  require producer_sha256 and a matching sidecar artifact hash before use
  preserve ok / error / unavailable / not_run as distinct states
  never coerce a missing measurement to zero
  record which producer and sidecar it trusted

Until a reader exists, REACQ records must not be cited as qualified hardware measurements.

## 7. Code-change gate

Authorized by this specification, pending your approval:

  additive producer instrumentation so future runs emit the section 3 block and use the section 2
  filename convention, leaving the 03:22 artifact untouched as the negative control.

Not authorized at this stage:

  changing RAM or any measurement logic, on the theory that the current producer contains the
  03:22 defect (it does not, per the earlier verification)
  adding a consumer or wiring REACQ into an existing pipeline
  overwriting or regenerating the 03:22 artifact
  any hardware measurement, installation, or execution of the producer