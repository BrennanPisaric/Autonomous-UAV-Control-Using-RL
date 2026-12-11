# COSC 4P83 Project: TD3 vs PPO for quadrotor control

We train a controller for a simulated Crazyflie 2.1 Brushless quadrotor with two actor-critic
algorithms, **TD3** and **PPO**, and compare them on the same flight test.
Everything is in `4P83_Project.ipynb`, which contains the outputs of our runs and explains both methods.

## Setup (one time)

You need Python 3.10+, CMake 3.16+, a C++17 compiler, and HDF5:

- macOS: `brew install cmake hdf5`
- Ubuntu / WSL: `sudo apt install cmake g++ libhdf5-dev libopenblas-dev`

Then, from this folder:

```bash
python3 -m pip install -r requirements.txt
./build_sim.sh
```

This builds the simulator into `build/E_nb200/src/`: `l2f_sim*.so` (the simulator as a Python
module, used for training) and `evaluate_robustness_tanh` (the flight test for saved actors).
Build with the same Python you run Jupyter with: `PYTHON=/path/to/python3 ./build_sim.sh`.

## Run

```bash
jupyter notebook 4P83_Project.ipynb
```

Run the cells in order. Run the PPO section from a fresh kernel. Each algorithm trains for
2M simulator steps (several hours on a CPU). Trained actors are saved under `checkpoints/`.

## Results

Each final actor flies a scripted mission 15 times per condition: take off to 0.75 m, hover,
fly a 0.6 m circle in 10 s, and land.

| Condition | TD3 crashes | TD3 circle error | PPO crashes | PPO circle error |
| --- | ---: | ---: | ---: | ---: |
| Clean | 0 | 9.0 cm | 0 | 9.6 cm |
| Randomized drone (mass, inertia, motors) | 2 | 13.1 cm | 0 | 10.3 cm |
| 1% chance per step of a position-estimate jump | 0 | 10.9 cm | 0 | 11.8 cm |

Hover jitter (spread of the motor commands while hovering; lower is smoother): TD3 0.36, PPO 0.03.

Both fly the clean mission about equally well. PPO is more robust to a randomized drone and
much smoother on the motors; TD3 is slightly better with position-estimate jumps.

## Files

| Path | What it is |
| --- | --- |
| `4P83_Project.ipynb` | The project: TD3, PPO, plots and results |
| `build_sim.sh` | Builds the simulator |
| `paths.py`, `run_log.py`, `export.py`, `evaluation.py` | Helpers the notebook imports: folders, logging, saving actors, flight test |
| `simulator/` | C++ simulator: [learning-to-fly](https://github.com/arplaboratory/learning_to_fly) with our changes, [rl_tools](https://github.com/rl-tools/rl-tools), and the Python binding `simulator/py/sim_binding.cpp` |
| `requirements.txt` | Python packages |
