# COSC 4P83 Project: TD3 vs. PPO for Quadrotor Control

We train a controller for a simulated Crazyflie 2.1 Brushless quadrotor with two actor-critic
algorithms, **TD3** and **PPO**, and compare them on the same flight test.
Everything is in `4P83_Project.ipynb`, which also explains both methods.

## Setup (One Time)

You need Python 3.10+, CMake 3.16+, a C++17 compiler, and HDF5:

- macOS: `brew install cmake hdf5`
- Ubuntu / WSL: `sudo apt install cmake g++ libhdf5-dev libopenblas-dev`

Then, from this folder:

```bash
python3 -m pip install -r requirements.txt
./build_sim.sh
```

If the above bash script doesn't work, run the following:
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

If venv is unavilable run:
```bash
sudo apt update
sudo apt install python3-venv
```

Then retry the above command

This builds the simulator into `build/`. Build with the same Python you run Jupyter with:
`PYTHON=/path/to/python3 ./build_sim.sh`.

## Run
```bash
source .venv/bin/activate
```

```bash
jupyter notebook 4P83_Project.ipynb
```

Run the cells in order: setup, TD3 training and exploration sweep, PPO training and
clip-epsilon sweep, then the final comparison.

- TD3 tests `explore_std = 0.05, 0.1, 0.2`.
- PPO tests `clip_epsilon = 0.1, 0.2, 0.3`.
- Both sweeps use only training seed 0 and reuse the default seed-0 baseline.
  Selection minimizes clean-flight crashes, then tracking error, then hover jitter.
- Every sweep run saves an inference checkpoint (`actor.pt`), evaluator actor (`actor.h5`),
  and metrics/configuration (`results.json`) under `results/hyperparameter_sweeps/`.
  Each algorithm also saves `selection.json` and its best actor under `best/`.
- The final comparison uses the winning settings across seeds 0–4. It reloads the saved
  seed-0 winners and trains seeds 1–4, then reports mean ± standard deviation and plots
  averaged learning curves with standard-deviation bands. Comparison results are saved
  under `comparison/seed_<seed>/` for each algorithm.

Each training run uses 2M simulator steps. Running the entire notebook trains 14 models
(2 seed-0 baselines, 4 additional seed-0 sweep runs, and 8 comparison runs for seeds 1–4).
After a kernel restart, run setup, both algorithm-definition cells, and the final comparison
cell to reload the saved seed-0 winners and train the remaining comparison seeds. Seed 0
was also used for tuning, so the five-seed comparison includes that tuning seed.

## Results

### Seed 0 Hyperparameter Sweeps

The table shows the clean-flight results used to select the winning settings in bold.
TD3 selected **0.05** because it tied with 0.1 on crashes and circle error and had
lower hover jitter. All three PPO settings had zero crashes, and **0.1** had the
lowest circle error.

| Algorithm | Hyperparameter | Setting | Crashes (out of 15) | Circle Error (cm) | Hover Jitter |
| --- | --- | ---: | ---: | ---: | ---: |
| TD3 | `explore_std` | **0.05** | 0 | 9.0 | 0.143 |
| TD3 | `explore_std` | 0.1 | 0 | 9.0 | 0.357 |
| TD3 | `explore_std` | 0.2 | 11 | 22.7 | 0.456 |
| PPO | `clip_epsilon` | **0.1** | 0 | 8.8 | 0.029 |
| PPO | `clip_epsilon` | 0.2 | 0 | 9.6 | 0.033 |
| PPO | `clip_epsilon` | 0.3 | 0 | 11.1 | 0.038 |

### Five-Seed Comparison

The selected settings were evaluated across training seeds 0–4, with 2 million
simulator steps per seed and 15 flights per test condition. Values are mean ±
standard deviation across seeds. Seed 0 also informed hyperparameter selection.
Tracking error measures distance from the circle or figure-eight path. Hover jitter
measures the spread of motor commands during hover and is N/A for Figure 8.

| Algorithm | Test | Crashes (out of 15) | Tracking Error (cm) | Hover Jitter |
| --- | --- | ---: | ---: | ---: |
| TD3 | Clean | 8.8 ± 7.2 | 63.1 ± 45.0 | 0.265 ± 0.114 |
| TD3 | Randomized | 9.0 ± 5.4 | 89.0 ± 75.1 | 0.240 ± 0.085 |
| TD3 | 1% Position Jumps | 8.8 ± 7.2 | 64.4 ± 44.6 | 0.277 ± 0.102 |
| TD3 | Figure 8 | 5.2 ± 4.1 | 25.7 ± 4.5 | N/A |
| PPO | Clean | 0.0 ± 0.0 | 9.1 ± 0.5 | 0.028 ± 0.002 |
| PPO | Randomized | 0.4 ± 0.5 | 10.0 ± 0.4 | 0.028 ± 0.002 |
| PPO | 1% Position Jumps | 0.0 ± 0.0 | 11.5 ± 0.6 | 0.057 ± 0.005 |
| PPO | Figure 8 | 0.2 ± 0.4 | 15.7 ± 1.1 | N/A |

PPO had fewer crashes and lower mean tracking error in all four conditions, and
lower hover jitter in all three scripted mission tests. PPO completed all 75 clean
flights. TD3 crashed in 44 of 75, with crashes ranging from 0 to 15 per seed.
