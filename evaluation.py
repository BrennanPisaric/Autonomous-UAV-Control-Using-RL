"""Score actor checkpoints with the simulator's evaluate_robustness_tanh program.

Taken from l2f/py/train.py of the project repository (evaluation part only).
"""
import os
import subprocess

import run_log

log = run_log.setup('evaluation.py')
BASE_ENV = dict(os.environ)
MOTOR_GAIN, MOTOR_OFFSET = 0.05, 500  # per-motor mismatch of variant E
# train_mission.sh's ev(): 0.75 m, 0.6 m circle in 10 s, 6 ms delay, ground effect, no outer correction
EVAL_ENV = {'L2F_MISSION_H': '0.75', 'L2F_MISSION_R': '0.6', 'L2F_MISSION_P': '10', 'L2F_MISSION_V_DOWN': '0.25',
            'L2F_EVAL_GE': '1', 'L2F_EVAL_NOISE': '1', 'L2F_DR_SCALE': '0.5', 'L2F_EVAL_DELAY_MS': '6',
            'L2F_EVAL_KI': '0', 'L2F_MOTOR_GAIN': str(MOTOR_GAIN), 'L2F_MOTOR_OFFSET': str(MOTOR_OFFSET)}


def first_number(text, prefix):
    """The number right after `prefix` in text (as train_mission.sh's first_number)."""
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
    """Return the crash count, circle error in cm, and hover jitter as reported by the evaluator."""
    # Later entries win, so --env can override EVAL_ENV (e.g. L2F_EVAL_DELAY_MS).
    env = {**BASE_ENV, **EVAL_ENV, **extra_env, 'L2F_EVAL_DR': str(dr), 'L2F_GLITCH_P': str(glitch)}
    result = subprocess.run([str(evaluator), str(checkpoint), str(episodes), 'mission'], env=env,
                            capture_output=True, text=True)
    if result.returncode:
        raise RuntimeError(f'Mission evaluation failed for {checkpoint}: {result.stderr.strip()}')
    out = result.stdout
    circle = next((first_number(line, 'tracking error mean') for line in out.splitlines()
                   if line.strip().startswith('circle')), '')
    return first_number(out, 'crashed '), circle, first_number(out, 'metric) ')


def evaluate(run, evaluator, episodes, extra_env):
    """train_mission.sh's checkpoint table: clean / randomized / 1% jumps per checkpoint."""
    def ev(ck, dr, glitch):
        crashes, circle, jitter = evaluate_mission(ck, evaluator, episodes, extra_env, dr, glitch)
        return f"crash {crashes:>2} circle {circle:>5} cm jitter {jitter}"
    log.info('checkpoint   clean                             | randomized                        | jumps 1%')
    for ck in sorted(run.glob('actor_*.h5'))[-11:]:
        step = int(ck.stem.split('_')[1])
        log.info('%d  %s | %s | %s', step, ev(ck, 0, 0), ev(ck, 1, 0), ev(ck, 0, 0.01))
