#!/usr/bin/env python3
"""
Read-only numerical diagnosis for the vortex gate covariance instability.

Five independent evidence tracks:
A. Rank — SVD of J, numerical rank, singular spectrum
B. Conditioning — Eigenvalues of J^T J, condition numbers
C. Scaling — Raw vs column-scaled Jacobian
D. Covariance — Direct inverse vs SVD-derived pseudoinverse
E. Identifiability — Singular vectors, parameter correlations, profile comparison

Preserves everything. Modifies nothing.
"""

import json
import math
import os
import sys
import hashlib

import numpy as np

BASE = r"C:/Users/krist/Desktop/quantum-simulation-cpd-audit-2026-11-20"
DERIV = os.path.join(BASE, "cpd_vortex_gate_derivation_2026-11-22.py")
ESTIM = os.path.join(BASE, "cpd_vortex_d3_remediation_v4_2026-11-22.py")
OUT_DIR = os.path.join(BASE, "forward", "vortex_gate", "diagnosis")
os.makedirs(OUT_DIR, exist_ok=True)

sys.path.insert(0, BASE)
sys.path.insert(0, r"C:/Users/krist/Desktop/quantum-simulation-main/quantum-simulation-main")

import importlib.util

# load estimator
spec = importlib.util.spec_from_file_location("rev4", ESTIM)
rev4 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rev4)

# load derivation helpers (for _valid_crossing_points etc.)
spec2 = importlib.util.spec_from_file_location("deriv", DERIV)
deriv = importlib.util.module_from_spec(spec2)
spec2.loader.exec_module(deriv)

# pinned constants
DEV_PROFILES = [(1.5, -1.0), (-2.0, 1.5), (0.0, 2.5), (2.25, 0.75),
                (-1.25, -2.25), (0.75, -2.75), (-2.75, -0.75)]
DERIV_HOLDOUT = [(2.0, 2.0), (-2.0, -2.0), (1.0, -2.0), (-2.0, 1.0), (2.5, 0.25), (-0.5, 2.5)]
DOMAINS = (6.0, 8.0, 12.0)
DX_TARGET = 0.1875
R_LOOP = rev4.R_LOOP
ANGLES = tuple(range(0, 360, 10))

def build_at(N, displacement, L):
    g = rev4.Grid3D(N, -L, L, N, -L, L, N, -L, L)
    X, Y, Z = np.meshgrid(g.x, g.x, g.x, indexing="ij")
    dx_, dy_ = X - displacement[0], Y - displacement[1]
    rp = np.sqrt(dx_**2 + dy_**2)
    psi = rev4.WaveFunction3D(g, rp * np.exp(-(rp**2 + Z**2) / (4.0 * rev4.SIGMA**2))
                         * np.exp(1j*np.arctan2(dy_, dx_)))
    psi.normalize()
    return g, psi

def collect_observations(profiles, domains, tag):
    out = []
    for L in domains:
        N = max(8, int(round(2 * L / DX_TARGET)))
        for disp in profiles:
            g, psi = build_at(N, disp, L)
            k = int(np.abs(g.z).argmin())
            sl = psi.psi[:, :, k]
            rec = rev4.analyse(sl, g.x, g.y, np.abs(sl)**2, true_disp=disp)
            out.append({
                "tag": tag,
                "L": L,
                "N": N,
                "dx": 2*L/N,
                "displacement": list(disp),
                "rec": rec,
                "grid": g,
                "sl": sl,
            })
    return out

def get_jacobian(xa, ya, sl, centre, radius):
    """Extract the final Jacobian from the Gauss-Newton refinement (same as centre_std)."""
    pts = deriv._valid_crossing_points(xa, ya, sl, R_LOOP)
    if len(pts) < 4:
        return None, None, None
    xc, yc, rr = float(centre[0]), float(centre[1]), float(radius)
    J = None
    for _ in range(60):
        xs = np.array([p[0] for p in pts]) - xc
        ys = np.array([p[1] for p in pts]) - yc
        d = np.hypot(xs, ys)
        if np.any(d == 0):
            return None, None, None
        res = d - rr
        J = np.column_stack([(-xs)/d, (-ys)/d, -np.ones(len(pts))])
        step, *_ = np.linalg.lstsq(J, res, rcond=None)
        xc += float(step[0]); yc += float(step[1]); rr += float(step[2])
        if float(np.linalg.norm(step)) < 1e-12:
            break
    return J, np.array(pts), (xc, yc, rr)

def diagnose_jacobian(J, param_names=("cx", "cy", "r")):
    """All five tracks for a single Jacobian."""
    if J is None or J.shape[0] < J.shape[1]:
        return {"valid": False, "reason": "insufficient rows or None"}
    m, n = J.shape
    # A: SVD of J
    U, s, Vt = np.linalg.svd(J, full_matrices=False)
    singular_values = s.tolist()
    # numerical rank with standard tolerance
    rank = int(np.sum(s > max(m, n) * np.finfo(s.dtype).eps * s[0]))
    # B: Conditioning
    JtJ = J.T @ J
    eigvals = np.linalg.eigvalsh(JtJ)  # symmetric positive semidefinite
    eigvals = np.sort(eigvals)[::-1].tolist()  # descending
    cond_J = float(s[0] / s[-1]) if s[-1] > 0 else float("inf")
    cond_JtJ = float(eigvals[0] / eigvals[-1]) if eigvals[-1] > 0 else float("inf")
    # C: Scaling
    col_norms = np.linalg.norm(J, axis=0)
    J_scaled = J / col_norms
    U2, s2_arr, Vt2 = np.linalg.svd(J_scaled, full_matrices=False)
    s2 = s2_arr.tolist()
    rank_scaled = int(np.sum(s2_arr > max(m, n) * np.finfo(s2_arr.dtype).eps * s2_arr[0]))
    cond_scaled = float(s2_arr[0] / s2_arr[-1]) if s2_arr[-1] > 0 else float("inf")
    # D: Covariance methods
    sig2 = None
    try:
        # direct inverse
        cov_direct = np.linalg.inv(JtJ)
        direct_ok = True
    except np.linalg.LinAlgError:
        cov_direct = None
        direct_ok = False
    # SVD pseudoinverse
    # sig2 estimated from residuals (needs residuals from the fit)
    # We'll compute both with a placeholder sig2=1, then the caller can scale
    V = Vt.T
    # pseudoinverse of JtJ: V @ diag(1/s^2) @ V^T
    with np.errstate(divide="ignore", invalid="ignore"):
        s_inv = np.where(s > 1e-12, 1.0 / (s**2), 0.0)
    pinv_JtJ = (V * s_inv) @ V.T
    # E: Identifiability — singular vectors
    weak_dirs = []
    for i in range(len(s)):
        if s[i] / s[0] < 1e-6:
            weak_dirs.append({
                "singular_value": s[i],
                "right_singular_vector": V[:, i].tolist(),
                "parameter_names": list(param_names),
            })
    return {
        "valid": True,
        "m": m, "n": n,
        "singular_values": singular_values,
        "rank": rank,
        "eigenvalues_JtJ": eigvals,
        "cond_J": cond_J,
        "cond_JtJ": cond_JtJ,
        "col_norms": col_norms.tolist(),
        "scaled_singular_values": s2,
        "scaled_rank": rank_scaled,
        "scaled_cond_J": cond_scaled,
        "direct_inverse_ok": direct_ok,
        "cov_direct_diag": np.diag(cov_direct).tolist() if direct_ok else None,
        "pinv_JtJ_diag": np.diag(pinv_JtJ).tolist(),
        "weak_parameter_directions": weak_dirs,
        "param_names": list(param_names),
    }

def compute_centre_std_methods(J, res):
    """Compute centre_std via direct and SVD methods."""
    if J is None or len(res) < 4:
        return None
    m, n = J.shape
    sig2 = float(np.sum(res**2)) / (m - n)
    JtJ = J.T @ J
    out = {}
    # direct
    try:
        cov_d = sig2 * np.linalg.inv(JtJ)
        out["direct"] = {
            "centre_std": float(math.sqrt(max(cov_d[0,0] + cov_d[1,1], 0.0))),
            "cov_diag": np.diag(cov_d).tolist(),
        }
    except np.linalg.LinAlgError:
        out["direct"] = {"centre_std": None, "cov_diag": None}
    # SVD pseudoinverse
    U, s, Vt = np.linalg.svd(J, full_matrices=False)
    V = Vt.T
    with np.errstate(divide="ignore", invalid="ignore"):
        s_inv = np.where(s > 1e-12, 1.0 / (s**2), 0.0)
    pinv_JtJ = (V * s_inv) @ V.T
    cov_p = sig2 * pinv_JtJ
    out["svd_pseudoinverse"] = {
        "centre_std": float(math.sqrt(max(cov_p[0,0] + cov_p[1,1], 0.0))),
        "cov_diag": np.diag(cov_p).tolist(),
        "truncated_singular_values": int(np.sum(s <= 1e-12)),
    }
    # SVD with explicit rank cutoff at numerical rank
    rank = int(np.sum(s > max(m, n) * np.finfo(s.dtype).eps * s[0]))
    if rank < n:
        s_r = s.copy()
        s_r[rank:] = 0.0
        with np.errstate(divide="ignore", invalid="ignore"):
            s_inv_r = np.where(s_r > 0, 1.0 / (s_r**2), 0.0)
        pinv_JtJ_r = (V * s_inv_r) @ V.T
        cov_r = sig2 * pinv_JtJ_r
        out["svd_rank_truncated"] = {
            "centre_std": float(math.sqrt(max(cov_r[0,0] + cov_r[1,1], 0.0))),
            "cov_diag": np.diag(cov_r).tolist(),
            "rank_used": rank,
        }
    return out

def sanitize(obj):
    if isinstance(obj, float):
        if math.isnan(obj) or math.isinf(obj):
            return "non_finite"
        return obj
    if isinstance(obj, dict):
        return {k: sanitize(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [sanitize(v) for v in obj]
    return obj

def main():
    dev = collect_observations(DEV_PROFILES, DOMAINS, "development")
    hold = collect_observations(DERIV_HOLDOUT, DOMAINS, "derivation_holdout")
    all_obs = dev + hold

    # Load prior output to get original gate fields
    prior_path = os.path.join(BASE, "pks_research_index", "quantum_vortex_gate_derivation_prior_2026-12-11.json")
    prior = json.load(open(prior_path, encoding="utf-8"))
    prior_by_key = {}
    for bucket in ("development", "holdout"):
        for f in prior[bucket]:
            key = (f["profile_set"], f["L"], tuple(f["displacement"]))
            prior_by_key[key] = f

    print(f"Total observations: {len(all_obs)} (dev={len(dev)}, holdout={len(hold)})")

    results = []
    for obs in all_obs:
        rec = obs["rec"]
        if not rec.get("circle_fit"):
            results.append({"profile": obs, "diagnosis": {"valid": False, "reason": "no circle fit"}})
            continue
        cf = rec["circle_fit"]
        J, pts, refined = get_jacobian(obs["grid"].x, obs["grid"].y, obs["sl"], cf["centre"], cf["radius"])
        if J is None:
            results.append({"profile": obs, "diagnosis": {"valid": False, "reason": "no valid crossing points"}})
            continue
        # residuals at final refined params
        xs = np.array([p[0] for p in pts]) - refined[0]
        ys = np.array([p[1] for p in pts]) - refined[1]
        d = np.hypot(xs, ys)
        res = d - refined[2]
        diag = diagnose_jacobian(J)
        diag["cov_methods"] = compute_centre_std_methods(J, res)
        # gate accept from prior output
        tag = obs["tag"]
        # prior output uses "development" and "holdout" as profile_set
        prior_tag = "development" if tag == "development" else "holdout"
        key = (prior_tag, obs["L"], tuple(obs["displacement"]))
        prior_rec = prior_by_key.get(key)
        if prior_rec:
            diag["original_gate_accept"] = prior_rec.get("gate_accept")
            diag["original_centre_std"] = prior_rec.get("centre_std")
            diag["original_error_vs_true"] = prior_rec.get("error_vs_true")
        else:
            diag["original_gate_accept"] = None
            diag["original_centre_std"] = None
            diag["original_error_vs_true"] = None
        results.append({"profile": {"tag": obs["tag"], "L": obs["L"], "displacement": obs["displacement"]}, "diagnosis": diag})
        # progress
        valid = "V" if diag.get("valid") else "X"
        direct_ok = diag.get("cov_methods", {}).get("direct", {}).get("centre_std") is not None
        print(f"  {valid} L={obs['L']:.1f} disp={obs['displacement']} rank={diag.get('rank')} cond={diag.get('cond_J'):.2e} direct_ok={direct_ok}")

    # summary
    diag_only = [r["diagnosis"] for r in results if r["diagnosis"].get("valid")]
    n_total = len(results)
    n_valid = len(diag_only)
    n_direct_ok = sum(1 for d in diag_only if d.get("cov_methods", {}).get("direct", {}).get("centre_std") is not None)
    n_degenerate = sum(1 for d in diag_only if d.get("cond_J", 0) > 1e12 or d.get("cond_JtJ", 0) > 1e12)
    summary = {
        "total_observations": n_total,
        "valid_jacobian": n_valid,
        "direct_inverse_ok": n_direct_ok,
        "degenerate_condition": n_degenerate,
        "rank_deficient": sum(1 for d in diag_only if d.get("rank", 3) < 3),
    }

    out = {
        "record": "vortex_gate_covariance_diagnosis",
        "date": "2026-12-12",
        "read_only": True,
        "summary": summary,
        "observations": results,
    }
    out_path = os.path.join(OUT_DIR, "covariance_diagnosis_2026-12-12.json")
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(sanitize(out), fh, indent=2)
        fh.write("\n")
    print(f"\nWritten: {out_path}")
    print(f"Summary: {summary}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
