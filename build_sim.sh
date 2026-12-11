#!/usr/bin/env bash
# Build the simulator Python module (l2f_sim) and the checkpoint evaluator
# (evaluate_robustness_tanh) into build/E_nb200/src. Run once from this folder.
set -euo pipefail
cd "$(dirname "$0")"

PYTHON=${PYTHON:-$(command -v python3)}
FLAGS="-DL2F_BRUSHLESS -DL2F_REAL_NOISE -DL2F_ANG_ACC_WEIGHT=2e-4 -DL2F_LANDING_SPEED_WEIGHT=5 -DL2F_POS_INTEGRAL \
-DL2F_MISSION -DL2F_STEP_LIMIT=2000001 -DL2F_REPLAY_CAP=700000 -DL2F_RPM_OBS -DL2F_HISTORY=0 \
-DL2F_CRASH_PENALTY=200 -DL2F_SURVIVAL_BONUS=0 -DL2F_ACTION_RATE_WEIGHT=1"

if [ "$(uname -s)" = Darwin ]; then
  PLATFORM=(-DRL_TOOLS_BACKEND_ENABLE_ACCELERATE:BOOL=ON -DHIGHFIVE_USE_BOOST=OFF -DCMAKE_POLICY_VERSION_MINIMUM=3.5)
else
  PLATFORM=(-DRL_TOOLS_BACKEND_ENABLE_OPENBLAS:BOOL=ON -DHIGHFIVE_USE_BOOST=OFF -DCMAKE_POLICY_VERSION_MINIMUM=3.5)
fi

cmake -S simulator/learning_to_fly -B build/E_nb200 -DCMAKE_BUILD_TYPE=Release "${PLATFORM[@]}" \
  -DL2F_BUILD_PYTHON=ON -DPython_EXECUTABLE="$PYTHON" -DCMAKE_CXX_FLAGS="$FLAGS"
cmake --build build/E_nb200 -j --target l2f_sim evaluate_robustness_tanh
echo "Built: build/E_nb200/src"
