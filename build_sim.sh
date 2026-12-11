#!/usr/bin/env bash
# Builds the simulator once, into build/E_nb200/src:
#   l2f_sim*.so               the simulator as a Python module (the notebook imports it)
#   evaluate_robustness_tanh  the program that scores saved actors on the test mission
# Run from this folder. To build for a specific Python: PYTHON=/path/to/python3 ./build_sim.sh
set -euo pipefail
cd "$(dirname "$0")"

PYTHON=${PYTHON:-$(command -v python3)}

# Simulator setup shared by TD3 and PPO (compile-time switches read by the C++ code):
#   L2F_BRUSHLESS               Crazyflie 2.1 Brushless model
#   L2F_REAL_NOISE              realistic sensor noise
#   L2F_MISSION                 take-off / hover / circle / landing mission
#   L2F_RPM_OBS, L2F_HISTORY=0  motor speeds in the observation, no action history
#   L2F_POS_INTEGRAL            position-error integral in the observation
#   *_WEIGHT, *_PENALTY, *_BONUS  reward terms
#   L2F_STEP_LIMIT, L2F_REPLAY_CAP  training length and replay buffer size
FLAGS="-DL2F_BRUSHLESS -DL2F_REAL_NOISE -DL2F_MISSION -DL2F_RPM_OBS -DL2F_HISTORY=0 -DL2F_POS_INTEGRAL \
-DL2F_ANG_ACC_WEIGHT=2e-4 -DL2F_LANDING_SPEED_WEIGHT=5 -DL2F_ACTION_RATE_WEIGHT=1 \
-DL2F_CRASH_PENALTY=200 -DL2F_SURVIVAL_BONUS=0 -DL2F_STEP_LIMIT=2000001 -DL2F_REPLAY_CAP=700000"

# Matrix library: Accelerate on macOS, OpenBLAS on Linux.
if [ "$(uname -s)" = Darwin ]; then
  BLAS=-DRL_TOOLS_BACKEND_ENABLE_ACCELERATE:BOOL=ON
else
  BLAS=-DRL_TOOLS_BACKEND_ENABLE_OPENBLAS:BOOL=ON
fi

cmake -S simulator/learning_to_fly -B build/E_nb200 -DCMAKE_BUILD_TYPE=Release "$BLAS" \
  -DCMAKE_POLICY_VERSION_MINIMUM=3.5 -DPython_EXECUTABLE="$PYTHON" -DCMAKE_CXX_FLAGS="$FLAGS"
cmake --build build/E_nb200 -j
echo "Built: build/E_nb200/src"
