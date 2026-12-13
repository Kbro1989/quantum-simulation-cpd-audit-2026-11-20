#!/usr/bin/env bash
# Run the D27.3 forward execution set in order (A, B independent, C backend),
# then apply the pre-registered tolerances.
#
# Interpreter: host Python 3.11.9 (the contract's E1 venv launcher is not runnable;
# see README.md environment note). No packages are installed by this script.
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PY="${PY:-C:/Users/krist/AppData/Local/Microsoft/WindowsApps/python3.11.exe}"

echo "== A: production CPU (numpy) =="
"$PY" "$HERE/exec_a_production_cpu.py"

echo "== B: independent reproduction (standalone) =="
"$PY" "$HERE/exec_b_reference_independent.py"

echo "== C: production GPU (cupy) =="
"$PY" "$HERE/exec_c_production_gpu.py"

echo "== compare against pre-registered tolerance =="
"$PY" "$HERE/compare.py"
