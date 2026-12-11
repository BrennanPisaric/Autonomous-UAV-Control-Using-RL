# COSC 4P83 Project: TD3 and PPO on a Crazyflie simulator

`4P83_Project.ipynb` trains a quadrotor (Crazyflie 2.1 Brushless) controller with TD3 and PPO
in a C++ simulator, then scores the trained actors in simulated missions (take-off, hover, a circle, landing).

## Contents

| Path | What |
| --- | --- |
| `4P83_Project.ipynb` | The project notebook, with the outputs of our runs |
| `build_sim.sh` | Builds the simulator once (into `build/`) |
| `paths.py`, `run_log.py`, `export.py`, `evaluation.py` | Small helpers the notebook imports: folders, logging, actor export to `.h5`, checkpoint scoring |
| `simulator/` | Simulator source: [learning-to-fly](https://github.com/arplaboratory/learning_to_fly) with our changes, [rl_tools](https://github.com/rl-tools/rl-tools), and the Python binding (`simulator/py/sim_binding.cpp`) |
| `requirements.txt` | Python packages |

## Setup (one time)

You need Python 3.10+, CMake 3.16+, a C++17 compiler, and HDF5:

- macOS: `brew install cmake hdf5`
- Ubuntu / WSL: `sudo apt install cmake g++ libhdf5-dev libopenblas-dev`

Then, from this folder:

```bash
python3 -m pip install -r requirements.txt
./build_sim.sh
```

The build makes `build/E_nb200/src/l2f_sim*.so` (the simulator as a Python module) and
`build/E_nb200/src/evaluate_robustness_tanh` (the checkpoint evaluator). Build with the same
Python you run Jupyter with; to choose one, use `PYTHON=/path/to/python3 ./build_sim.sh`.

## Run

Start Jupyter from this folder (`jupyter notebook 4P83_Project.ipynb`) and run the cells in order.
The TD3 and PPO sections are independent; run the PPO section from a fresh kernel.
A full run is 2M simulator steps per algorithm (several hours on a CPU).
Trained actors are saved under `checkpoints/`.
