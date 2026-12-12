# COSC 4P83 Project: TD3 vs PPO for quadrotor control

We train a controller for a simulated Crazyflie 2.1 Brushless quadrotor with two actor-critic
algorithms, **TD3** and **PPO**, and compare them on the same flight test.
Everything is in `4P83_Project.ipynb`, which also explains both methods.

## Setup (one time)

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

Run the cells in order: setup, TD3 (train), PPO (train), then the 5-seed comparison.
Each training run is 2M simulator steps (10–15 minutes on our machine), so the whole
notebook (12 runs) takes about 2.5 hours.

## Results

Each final actor flies a scripted mission 15 times per condition: take off to 0.75 m, hover,
fly a 0.6 m circle in 10 s, and land. Single run (seed 0):

| Condition | TD3 crashes | TD3 circle error | PPO crashes | PPO circle error |
| --- | ---: | ---: | ---: | ---: |
| Clean | 0 | 9.0 cm | 0 | 9.6 cm |
| Randomized drone (mass, inertia, motors) | 2 | 13.1 cm | 0 | 10.3 cm |
| 1% chance per step of a position-estimate jump | 0 | 10.9 cm | 0 | 11.8 cm |

Hover jitter (spread of the motor commands while hovering; lower is smoother): TD3 0.36, PPO 0.03.

Both fly the clean mission about equally well. PPO is more robust to a randomized drone and  
much smoother on the motors; TD3 is slightly better with position-estimate jumps.

The notebook also tests a figure 8 and compares 5 seeds per algorithm; those results will be added after the next full run.
