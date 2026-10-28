"""Bias-aware space-time costing of 15-to-1 magic state factories on cat-qubit repetition codes."""

from .distill15 import filter_joint, mc_filter, syndrome_table
from .factory import evaluate_designs, level
from .params import Params
from .repcode import mc_p_maj, p_maj
from .search import Design, best_design, enumerate_designs, pareto_mask

__all__ = [
    "Params", "p_maj", "mc_p_maj", "filter_joint", "mc_filter", "syndrome_table",
    "evaluate_designs", "level", "Design", "enumerate_designs", "best_design", "pareto_mask",
]
__version__ = "0.1.0"
