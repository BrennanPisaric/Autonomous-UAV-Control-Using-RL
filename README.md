# COSC 4P83 Project: TD3 vs PPO for quadrotor control

We train a controller for a simulated Crazyflie 2.1 Brushless quadrotor with two actor-critic
algorithms, **TD3** (off-policy) and **PPO** (on-policy), and compare them. Both use the same
simulator, the same network size, the same training budget (2M simulator steps), and the same
flight test, so the results can be compared directly.

Everything is in `4P83_Project.ipynb`. It already contains the outputs of our runs.

## The task

The actor reads the drone's state (position, orientation, velocities, motor speeds) and outputs
the four motor commands, 100 times per second. Each trained actor is tested on a scripted mission:
take off to 0.75 m, hover, fly a 0.6 m circle in 10 s, and land.

| | TD3 | PPO |
| --- | --- | --- |
| Type | Off-policy, deterministic actor, twin critics | On-policy, Gaussian actor, one critic |
| Networks | 64-64, tanh | 64-64, tanh |
| Data | Replay buffer (700k steps) | Rollouts of 2,048 steps, 4 epochs each |
| Exploration | Gaussian noise (std 0.1) on the action | Learned std per motor (starts at 0.3) |
| Curriculum | Mission difficulty ramps up over the first 800k steps | Hover only for 600k steps, then ramps up over 800k |

## Results (final actor, 2M steps, 15 test flights per condition)

| Condition | TD3 crashes | TD3 circle error | PPO crashes | PPO circle error |
| --- | ---: | ---: | ---: | ---: |
| Clean | 0 | 9.0 cm | 0 | 9.6 cm |
| Randomized (mass, inertia, motors) | 2 | 13.1 cm | 0 | 10.3 cm |
| 1% chance per step of a position-estimate jump | 0 | 10.9 cm | 0 | 11.8 cm |

Hover jitter (spread of the motor commands while hovering; lower is smoother): TD3 0.36, PPO 0.03.

Both fly the clean mission about equally well. PPO is more robust to randomized dynamics and
much smoother on the motors; TD3 is slightly better with position-estimate jumps.
The notebook has the training curves (loss, return, and flight tests every 100k steps).

## Files

| Path | What it is |
| --- | --- |
| `4P83_Project.ipynb` | The project: TD3 section, PPO section, plots and results |
| `build_sim.sh` | Builds the simulator once (into `build/`) |
| `paths.py` | Where the build and the saved actors (`checkpoints/`) are |
| `run_log.py` | Timestamped console logging |
| `export.py` | Saves a PyTorch actor as an `.h5` file the C++ evaluator can read |
| `evaluation.py` | Runs the flight test on a saved actor and reads back the scores |
| `simulator/` | C++ simulator: [learning-to-fly](https://github.com/arplaboratory/learning_to_fly) with our changes, [rl_tools](https://github.com/rl-tools/rl-tools) (headers only), and the Python binding `simulator/py/sim_binding.cpp` |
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

This builds two things into `build/E_nb200/src/`:

- `l2f_sim*.so`: the simulator as a Python module, used for training
- `evaluate_robustness_tanh`: the flight test, used to score saved actors

Build with the same Python you run Jupyter with. To pick one: `PYTHON=/path/to/python3 ./build_sim.sh`.

## Run

```bash
jupyter notebook 4P83_Project.ipynb
```

Run the cells in order. The TD3 and PPO sections are independent; run the PPO section from a
fresh kernel. Each training run is 2M simulator steps, which takes several hours on a CPU.
To skip PPO training, set `train_ppo = False` in the last PPO cell.
Trained actors are saved under `checkpoints/`.
