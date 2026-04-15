"""
CATERYA Framework v2.0
Physics-Inspired Ethical AI Evaluation

Author: Ary HH (Caterya Technology)
Email:  cateryatechnology@proton.me
GitHub: https://github.com/CateryaTechnology/caterya-framework
License: Apache 2.0 + Patent Grant
"""

from __future__ import annotations

__version__ = "2.0.0"
__author__ = "Ary HH (Caterya Technology)"
__email__ = "cateryatechnology@proton.me"
__license__ = "Apache-2.0"

from caterya.core.evaluator import CATERYAEvaluator
from caterya.core.open_score import CATERYAOpenScore, OpenScoreResult
from caterya.core.golden_triangle import GoldenTriangle, GoldenTriangleResult

__all__ = [
    "CATERYAEvaluator",
    "CATERYAOpenScore",
    "OpenScoreResult",
    "GoldenTriangle",
    "GoldenTriangleResult",
    "__version__",
]
