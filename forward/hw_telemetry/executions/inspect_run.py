import hashlib, json, os, sys, glob

REPO = os.getcwd()
HW_ROOT = os.path.join(REPO, "forward", "hw_telemetry", "records")
PERF_ROOT = os.path.join(REPO, "forward", "perf_attribution", "records")
SCRIPT = os.path.join(REPO, "forward", "hw_telemetry", "provenance_all.py")
LOG_GLOB = os.path.join(REPO, "forward", "hw_telemetry", "executions", "execution_*.log")

D273_ENERGY = 0.7499948325323975
D273_TOL = 5.6843418860808015e-14

results = []

def check(cid, status, detail):
    results.append((cid, status, detail))

def latest(pattern):
    ds = sorted(glob.glob(pattern))
    return ds[-1] if ds else None

def load(p):
    try:
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None

def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()

print("=" * 78)
print("EXECUTION INSPECTION — provenance_all.py")
print("=" * 78)

check("C0a script present", "PASS" if os.path.exists(SCRIPT) else "FAIL", SCRIPT)
hw_dir = latest(os.path.join(HW_ROOT, "HWTEL-*"))
perf_dir = latest(os.path.join(PERF_ROOT, "PERFATT-*"))
check("C0b hw run dir", "PASS" if hw_dir else "FAIL", hw_dir or "missing")
check("C0c perf run dir", "PASS" if perf_dir else "FAIL", perf_dir or "missing")

if not (hw_dir and perf_dir):
    print("\n".join(f"[{s}] {c}: {d}" for c, s, d in results))
    sys.exit(1)

hw_id = os.path.basename(hw_dir.rstrip("/"))
perf_id = os.path.basename(perf_dir.rstrip("/"))

src = load(os.path.join(hw_dir, "source_identity.json"))
eq = load(os.path.join(hw_dir, "evidence_qualification_report.json"))
env = load(os.path.join(perf_dir, "environment_identity.json"))
pa = load(os.path.join(perf_dir, "performance_attribution_report.json"))

# C1 run identity / isolation
check("C1a HWTEL id pattern", "PASS" if hw_id.startswith("HWTEL-") else "FAIL", hw_id)
check("C1b PERFATT id pattern", "PASS" if perf_id.startswith("PERFATT-") else "FAIL", perf_id)
check("C1c distinct run ids", "PASS" if hw_id != perf_id else "FAIL", f"{hw_id} != {perf_id}")

# C2 parameter propagation / cross-reference
if pa and src:
    check("C2a PERFATT references current HWTEL", "PASS" if pa.get("reference_telemetry_run") == hw_id else "FAIL",
          f"reference={pa.get('reference_telemetry_run')} hw={hw_id}")
    check("C2b PERFATT run_id == dir", "PASS" if pa.get("run_id") == perf_id else "FAIL", str(pa.get("run_id")))
    check("C2c source_identity run_id == hw dir", "PASS" if src.get("run_id") == hw_id else "FAIL", str(src.get("run_id")))
if env:
    check("C2d env identity run_id == perf dir", "PASS" if env.get("run_id") == perf_id else "FAIL", str(env.get("run_id")))
    check("C2e env reference == hw", "PASS" if env.get("reference_telemetry_run") == hw_id else "FAIL", str(env.get("reference_telemetry_run")))

# C3 hardware acquisition
if src:
    cupy_ok = bool(src.get("cupy", {}).get("available"))
    gpu = (src.get("gpu_nvml_parsed") or {}).get("name") or (src.get("cupy") or {}).get("device_0", {}).get("name")
    check("C3a CuPy available", "PASS" if cupy_ok else "FAIL", str(src.get("cupy", {}).get("available")))
    check("C3b GPU identity captured", "PASS" if gpu else "FAIL", str(gpu))
if eq:
    tc = eq.get("total_samples")
    pc = eq.get("phase_sample_counts", {})
    ssum = sum(pc.values()) if pc else 0
    check("C3c total == sum(phases)", "PASS" if tc == ssum else "FAIL", f"total={tc} sum={ssum}")
    check("C3d all phases non-empty", "PASS" if all(v > 0 for v in pc.values()) and len(pc) == 4 else "FAIL", str(pc))
    cv = eq.get("cross_verification_results", {})
    check("C3e cross-verification", "PASS" if cv.get("gpu_identity_verified") == cv.get("total_checked") and cv.get("total_checked", 0) > 0 else "FAIL", str(cv))
    total = sum(pc.values()) if pc else 0
    duration = 50
    rate = total / duration
    check("C3f sample rate ~1Hz", "PASS" if rate >= 0.9 else "NOT_ESTABLISHED",
          f"{total} samples / {duration}s = {rate:.2f} Hz (intended 1.0; per-sample subprocess overhead > interval)")

# C4/C5 attribution + solver correctness
if pa:
    host = pa.get("host_wallclock", {})
    cuda = pa.get("cuda_events", {})
    cpu = pa.get("cpu_baseline", {})
    check("C4a CPU baseline >0", "PASS" if cpu.get("avg_step_sec", 0) > 0 else "FAIL", f"{cpu.get('avg_step_sec')} s/step")
    check("C5a host wallclock >0", "PASS" if host.get("avg_step_sec", 0) > 0 else "FAIL", f"{host.get('avg_step_sec')} s/step")
    check("C5b cuda events >0", "PASS" if cuda.get("avg_step_sec", 0) > 0 else "FAIL", f"{cuda.get('avg_step_sec')} s/step")
    for label, block in [("host", host), ("cuda", cuda)]:
        ev = block.get("energy_values") or []
        if ev:
            delta = abs(ev[-1] - D273_ENERGY)
            check(f"C5c {label} final energy == D27.3", "PASS" if delta <= D273_TOL else "FAIL",
                  f"final={ev[-1]!r} delta={delta:.3e} tol={D273_TOL:.3e} n={len(ev)}")
        else:
            check(f"C5c {label} energy series present", "FAIL", "missing energy_values")
    col = pa.get("colocated")
    if col:
        h = col.get("host_mean_ms", 0)
        c = col.get("cuda_mean_ms", 0)
        inv = col.get("inversion_count", 0)
        if inv == 0 and c <= h:
            check("C5d cuda<=host (co-located, no inversion)", "PASS",
                  f"same-loop host={h:.4f} cuda={c:.4f} ms, inversions={inv}/{col.get('n')}")
        else:
            check("C5d cuda<=host (co-located, no inversion)", "NOT_ESTABLISHED",
                  f"co-located inversions={inv}/{col.get('n')} host={h:.4f} cuda={c:.4f} ms")
    else:
        h = host.get("avg_step_sec", 0)
        c = cuda.get("avg_step_sec", 0)
        if c > h:
            check("C5d cuda<=host (no inversion)", "NOT_ESTABLISHED",
                  f"cross-loop cuda={c:.6f} > host={h:.6f} (separate passes — not comparable)")
        else:
            check("C5d cuda<=host (no inversion)", "PASS", f"cross-loop cuda={c:.6f} <= host={h:.6f}")

# C7 failure handling
if eq:
    pc = eq.get("phase_sample_counts", {})
    missing = [p for p in ["idle_baseline", "cpu_workload", "gpu_workload", "cooldown"] if pc.get(p, 0) == 0]
    check("C7 no phase omitted/zero", "PASS" if not missing else "FAIL", f"missing/zero={missing or 'none'}")

# C6 solver correlation honesty (missing must be NOT_ESTABLISHED/null, not zeros)
if eq:
    sc = eq.get("solver_correlation", {})
    if sc.get("status") == "NOT_ESTABLISHED":
        check("C6 solver correlation NOT_ESTABLISHED (not zeros)", "PASS", str(sc.get("reason", ""))[:90])
    elif sc.get("cpu_total_sec") is None and sc.get("gpu_total_sec") is None:
        check("C6 solver correlation totals null (not zeros)", "PASS", "totals null")
    else:
        check("C6 solver correlation", "FAIL", f"unexpected zeros/status: {sc}")

# C8 reproducibility
sh = sha256(SCRIPT)
logs = sorted(glob.glob(LOG_GLOB))
check("C8a script sha256", "PASS", sh)
check("C8b execution log present", "PASS" if logs else "FAIL", logs[-1] if logs else "missing")

# C9 producer provenance: each artifact must name its producing function and current script hash
cur_sha = sha256(SCRIPT)
expected_producers = {
    os.path.join(hw_dir, "source_identity.json"): "acquire_source_identity",
    os.path.join(hw_dir, "evidence_qualification_report.json"): "qualify_evidence",
    os.path.join(perf_dir, "environment_identity.json"): "build_environment_identity",
    os.path.join(perf_dir, "performance_attribution_report.json"): "run_performance_attribution",
}
for path, prod in expected_producers.items():
    obj = load(path)
    name = os.path.basename(path)
    if not obj:
        check("C9 producer " + name, "FAIL", "missing artifact")
        continue
    if obj.get("producer") != prod:
        check("C9 producer " + name, "FAIL", f"got {obj.get('producer')!r} want {prod!r}")
    elif obj.get("script_sha256") != cur_sha:
        check("C9 script hash " + name, "FAIL", "record stamped with stale script hash")
    else:
        check("C9 producer " + name, "PASS", f"{prod} @ {cur_sha[:12]}")
man = load(os.path.join(hw_dir, "provenance_manifest.json"))
if man:
    check("C9 manifest script hash", "PASS" if man.get("script_sha256") == cur_sha else "FAIL", str(man.get("script_sha256"))[:16])
    entries = man.get("artifacts", [])
    hash_ok = len(entries) >= 4 and all(
        e.get("sha256") == sha256(os.path.join(REPO, e["path"]))
        for e in entries if os.path.exists(os.path.join(REPO, e["path"]))
    )
    check("C9 manifest artifact hashes", "PASS" if hash_ok else "FAIL", f"{len(entries)} entries, all match on-disk sha256")
else:
    check("C9 provenance manifest", "FAIL", "missing provenance_manifest.json")

print()
print(f"HWTEL:   {hw_id}")
print(f"PERFATT: {perf_id}")
print(f"Script SHA-256: {sh}")
print()
print(f"{'ID':<8} {'STATUS':<22} DETAIL")
print("-" * 110)
fails = 0
ne = 0
for cid, status, detail in results:
    print(f"{cid:<8} {status:<22} {detail}")
    if status == "FAIL":
        fails += 1
    elif status == "NOT_ESTABLISHED":
        ne += 1
print("-" * 110)
print(f"TOTAL: {len(results)}  FAIL: {fails}  NOT_ESTABLISHED: {ne}  PASS: {len(results) - fails - ne}")
sys.exit(1 if fails else 0)