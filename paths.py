"""Folders used by the notebook: the simulator build and the saved actor checkpoints."""
from pathlib import Path

HERE = Path(__file__).resolve().parent
BUILD = HERE / 'build'
CHECKPOINTS = HERE / 'checkpoints'


def build_py_src(name: str) -> Path:
    """Folder holding l2f_sim and evaluate_robustness_tanh, built by build_sim.sh."""
    return BUILD / name / 'src'
