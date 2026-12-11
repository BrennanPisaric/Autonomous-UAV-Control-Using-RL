"""Score saved actors with the C++ program evaluate_robustness_tanh (built by build_sim.sh).

The test mission: take off to 0.75 m, hover, fly a 0.6 m circle in 10 s, then land.
TD3 and PPO actors are scored the same way, so their numbers can be compared directly.
"""
import os
import subprocess

import run_log

log = run_log.setup('evaluation.py')

# Test conditions, passed to the evaluator as environment variables.
MOTOR_GAIN, MOTOR_OFFSET = 0.05, 500    # per-motor mismatch: gain +-5%, offset +-500 rpm
EVAL_ENV = {
    'L2F_MISSION_H': '0.75',            # hover height (m)
    'L2F_MISSION_R': '0.6',             # circle radius (m)
    'L2F_MISSION_P': '10',              # circle period (s)
    'L2F_MISSION_V_DOWN': '0.25',       # landing speed (m/s)
    'L2F_EVAL_GE': '1',                 # ground-effect strength
    'L2F_EVAL_NOISE': '1',              # sensor-noise scale (1 = normal noise)
    'L2F_DR_SCALE': '0.5',              # domain randomization at half the simulator's default ranges, when on
    'L2F_EVAL_DELAY_MS': '6',           # control delay (ms)
    'L2F_EVAL_KI': '0',                 # no outer integrator: the actor flies alone
    'L2F_MOTOR_GAIN': str(MOTOR_GAIN),  # (motor mismatch applies with domain randomization)
    'L2F_MOTOR_OFFSET': str(MOTOR_OFFSET),
}


def first_number(text, prefix):
    """The number right after `prefix` in `text`, as a string ('' if `prefix` is missing)."""
    i = text.find(prefix)
    if i < 0:
        return ''
    j = i + len(prefix)
    while j < len(text) and text[j] == ' ':
        j += 1
    k = j
    while k < len(text) and (text[k].isdigit() or text[k] == '.'):
        k += 1
    return text[j:k]


def evaluate_mission(checkpoint, evaluator, episodes, extra_env, dr=0, glitch=0):
    """Fly `checkpoint` for `episodes` missions.

    Returns (crashes, circle tracking error in cm, hover jitter), as strings from the evaluator.
    dr=1 turns on domain randomization; glitch is the chance per step of a position jump.
    """
    env = {**os.environ, **EVAL_ENV, **extra_env, 'L2F_EVAL_DR': str(dr), 'L2F_GLITCH_P': str(glitch)}
    result = subprocess.run([str(evaluator), str(checkpoint), str(episodes), 'mission'],
                            env=env, capture_output=True, text=True)
    if result.returncode:
        raise RuntimeError(f'Mission evaluation failed for {checkpoint}: {result.stderr.strip()}')
    out = result.stdout
    circle = next((first_number(line, 'tracking error mean') for line in out.splitlines()
                   if line.strip().startswith('circle')), '')
    return first_number(out, 'crashed '), circle, first_number(out, 'metric) ')


def evaluate(run, evaluator, episodes, extra_env):
    """Log a table for the last 11 checkpoints in folder `run`: clean, randomized, and 1% position jumps."""
    def ev(ck, dr, glitch):
        crashes, circle, jitter = evaluate_mission(ck, evaluator, episodes, extra_env, dr, glitch)
        return f"crash {crashes:>2} circle {circle:>5} cm jitter {jitter}"

    log.info('checkpoint   clean                             | randomized                        | jumps 1%')
    for ck in sorted(run.glob('actor_*.h5'))[-11:]:
        step = int(ck.stem.split('_')[1])
        log.info('%d  %s | %s | %s', step, ev(ck, 0, 0), ev(ck, 1, 0), ev(ck, 0, 0.01))
