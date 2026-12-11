"""Folders the notebook uses."""
from pathlib import Path

HERE = Path(__file__).resolve().parent
BUILD = HERE / 'build'                # made by build_sim.sh
CHECKPOINTS = HERE / 'checkpoints'    # trained actors (.h5) are saved here


def build_py_src(name: str) -> Path:
    """Folder with the simulator module (l2f_sim) and the evaluator (evaluate_robustness_tanh)."""
    return BUILD / name / 'src'
