"""
Memory lifecycle (continuation item 2).

Diagnostic ONLY — production solver and the 215131 run are not modified.

Question: does residency/cadence change device memory lifecycle — peak/resident
device memory, retained memory after the run, and cleanup — and how many host-device
transfers does each path perform?

Modes:
  A : transfer every step (production-equivalent; step() uploads, advances, downloads).
  B : residency K (upload once, advance on device, download every K + final).

Measures:
  - peak device memory (total - min free sampled each step),
  - transfer counts (uploads/downloads),
  - allocated/reserved pool memory before run, after run+del, and after free_all
    (to separate the solver's retained state from the caching allocator's retention).

H=400 steps; A and B(K=25) and B(K=200).
"""
import json
import os
import sys
from datetime import datetime, timezone

import cupy as cp

sys.path.insert(0, r"C:/Users/krist/Desktop/quantum-simulation-main/quantum-simulation-main")
from quantumlab.core.grid import Grid1D
from quantumlab.core.wavefunction import WaveFunction1D
from quantumlab.potentials.oscillator import HarmonicOscillator
from quantumlab.solvers.split_operator import SplitOperatorSolver

BASE = r"C:/Users/krist/Desktop/quantum-simulation-cpd-audit-2026-11-20"
OUTDIR = os.path.join(BASE, "forward", "perf_attribution", "diagnostics")
os.makedirs(OUTDIR, exist_ok=True)

N, XMIN, XMAX, DT, H = 256, -8.0, 8.0, 0.01, 400

grid = Grid1D(N, XMIN, XMAX)
V = HarmonicOscillator(omega=1.0, m=1.0)
psi0 = WaveFunction1D.gaussian(grid, 0.0, 0.5, 1.0)
psi0.normalize()
solver = SplitOperatorSolver(grid, V, DT, hbar=1.0, m=1.0, backend="cupy", device_id=0)


def snap():
    free, total = cp.cuda.runtime.memGetInfo()
    pool = cp.get_default_memory_pool()
    return {
        "device_free_bytes": int(free),
        "device_total_bytes": int(total),
        "device_used_bytes": int(total - free),
        "pool_allocated_bytes": int(pool.used_bytes()),
        "pool_reserved_bytes": int(pool.total_bytes()),
    }


def run_A(H):
    psi = psi0
    min_free = 10**30
    total = 0
    for _ in range(H):
        psi = solver.step(psi)
        free, total = cp.cuda.runtime.memGetInfo()
        min_free = min(min_free, free)
    peak = total - min_free
    del psi
    cp.cuda.Stream.null.synchronize()
    after_del = snap()
    cp.get_default_memory_pool().free_all_blocks()
    cp.cuda.Stream.null.synchronize()
    after_free = snap()
    return {
        "mode": "A_transfer_every_step",
        "steps": H,
        "uploads": H,
        "downloads": H,
        "total_transfers": 2 * H,
        "peak_device_used_bytes": int(peak),
        "min_free_bytes": int(min_free),
        "after_del": after_del,
        "after_free_all": after_free,
    }


def run_B(H, K):
    psi_dev = solver._upload(psi0)
    cp.cuda.Stream.null.synchronize()
    min_free = 10**30
    total = 0
    wf = None
    for i in range(1, H + 1):
        psi_dev = solver._advance(psi_dev)
        if i % K == 0 or i == H:
            wf = solver._download(psi_dev)
        free, total = cp.cuda.runtime.memGetInfo()
        min_free = min(min_free, free)
    peak = total - min_free
    downloads = H // K + 1
    uploads = 1
    del psi_dev
    del wf
    cp.cuda.Stream.null.synchronize()
    after_del = snap()
    cp.get_default_memory_pool().free_all_blocks()
    cp.cuda.Stream.null.synchronize()
    after_free = snap()
    return {
        "mode": f"B_residency_K{K}",
        "steps": H,
        "uploads": uploads,
        "downloads": downloads,
        "total_transfers": uploads + downloads,
        "peak_device_used_bytes": int(peak),
        "min_free_bytes": int(min_free),
        "after_del": after_del,
        "after_free_all": after_free,
    }


out = {
    "timestamp_utc": datetime.now(timezone.utc).isoformat(),
    "environment": {"cupy": cp.__version__, "device": bytes(cp.cuda.runtime.getDeviceProperties(0)["name"]).decode()},
    "config": {"N": N, "dt": DT, "H": H, "K_values": [25, 200], "D273_config": True},
    "note": "diagnostic only; production solver untouched. Memory lifecycle: peak, retained, cleanup.",
}

out["baseline"] = snap()
out["runs"] = [
    run_A(H),
    run_B(H, 25),
    run_B(H, 200),
]

# summary: peak comparison and cleanup behavior
a = out["runs"][0]
b25 = out["runs"][1]
b200 = out["runs"][2]
out["summary"] = {
    "peak_A_vs_B25_delta_bytes": b25["peak_device_used_bytes"] - a["peak_device_used_bytes"],
    "peak_A_vs_B200_delta_bytes": b200["peak_device_used_bytes"] - a["peak_device_used_bytes"],
    "transfers_A": a["total_transfers"],
    "transfers_B25": b25["total_transfers"],
    "transfers_B200": b200["total_transfers"],
    "allocated_after_del_A": a["after_del"]["pool_allocated_bytes"],
    "allocated_after_del_B25": b25["after_del"]["pool_allocated_bytes"],
    "reserved_after_del_A": a["after_del"]["pool_reserved_bytes"],
    "reserved_after_free_all_A": a["after_free_all"]["pool_reserved_bytes"],
    "reserved_after_free_all_B25": b25["after_free_all"]["pool_reserved_bytes"],
    "note": "allocated after del should drop; reserved may stay (caching allocator) until free_all",
}

outpath = os.path.join(OUTDIR, "memory_lifecycle_diagnostic.json")
with open(outpath, "w", encoding="utf-8") as f:
    json.dump(out, f, indent=2, default=str)
    f.write("\n")


def mb(b):
    return f"{b/1048576:.2f} MiB"


print("=" * 84)
print("Memory lifecycle (diagnostic only; production untouched)")
print("=" * 84)
bl = out["baseline"]
print(f"baseline: used={mb(bl['device_used_bytes'])} pool_alloc={mb(bl['pool_allocated_bytes'])} pool_res={mb(bl['pool_reserved_bytes'])}")
print()
for r in out["runs"]:
    print(f"{r['mode']} (steps={r['steps']}, transfers={r['total_transfers']} "
          f"[{r['uploads']} up + {r['downloads']} down])")
    print(f"  peak device used={mb(r['peak_device_used_bytes'])}  min_free={mb(r['min_free_bytes'])}")
    print(f"  after del: alloc={mb(r['after_del']['pool_allocated_bytes'])} reserved={mb(r['after_del']['pool_reserved_bytes'])}")
    print(f"  after free_all: alloc={mb(r['after_free_all']['pool_allocated_bytes'])} reserved={mb(r['after_free_all']['pool_reserved_bytes'])}")
    print()
s = out["summary"]
print(f"peak A vs B25 delta={mb(s['peak_A_vs_B25_delta_bytes'])}  A vs B200 delta={mb(s['peak_A_vs_B200_delta_bytes'])}")
print(f"transfers: A={s['transfers_A']}  B25={s['transfers_B25']}  B200={s['transfers_B200']}")
print(f"allocated after del: A={mb(s['allocated_after_del_A'])} B25={mb(s['allocated_after_del_B25'])}")
print(f"reserved after del: A={mb(s['reserved_after_del_A'])} -> after free_all: A={mb(s['reserved_after_free_all_A'])} B25={mb(s['reserved_after_free_all_B25'])}")
print(f"\nsaved: {outpath}")