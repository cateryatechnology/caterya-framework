"""
Golden Triangle — Core of CATERYA Open Score

Physics metaphor: Three conservation laws of ethical AI.
  Entropy   = Diversity (second law of thermodynamics analog)
  Symmetry  = Fairness (Noether's theorem: symmetry → conservation)
  Information = Clarity (Shannon's information theory)

Their product defines the "Ethical Phase Space" — the region of trustworthy AI.

Author: Ary HH (Caterya Technology)
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import TYPE_CHECKING

import numpy as np

if TYPE_CHECKING:
    from caterya.pillars.bias_fairness.metrics import BiasFairnessResult
    from caterya.pillars.interpretability.metrics import InterpretabilityResult
    from caterya.pillars.robustness.metrics import RobustnessResult
    from caterya.pillars.transparency.metrics import TransparencyResult


@dataclass
class GoldenTriangleResult:
    """Result of Golden Triangle computation."""

    entropy: float       # 0.0–1.0: diversity of decision distribution
    symmetry: float      # 0.0–1.0: fairness across groups
    information: float   # 0.0–1.0: clarity/interpretability of decisions
    product: float       # entropy × symmetry × information (raw)
    score: float         # normalized triangle score (0.0–1.0)
    in_optimal_zone: bool  # True if score > 0.70 (trustworthy zone threshold)
    phase: str           # "trustworthy" | "marginal" | "risky" | "critical"

    def __str__(self) -> str:
        return (
            f"GoldenTriangle(entropy={self.entropy:.3f}, "
            f"symmetry={self.symmetry:.3f}, "
            f"information={self.information:.3f}, "
            f"score={self.score:.3f}, "
            f"phase={self.phase})"
        )


class GoldenTriangle:
    """
    Compute the CATERYA Golden Triangle score.

    The Golden Triangle defines the optimal trustworthy zone in ethical AI space:
        Entropy × Symmetry × Information → COS adjustment factor

    Phase transitions:
        score > 0.80: trustworthy
        score > 0.60: marginal (attention needed)
        score > 0.40: risky (intervention required)
        score ≤ 0.40: critical (do not deploy)
    """

    OPTIMAL_ZONE_THRESHOLD: float = 0.70
    PHASE_BOUNDARIES = {
        "trustworthy": 0.80,
        "marginal": 0.60,
        "risky": 0.40,
    }

    def compute(
        self,
        bias_result: "BiasFairnessResult",
        interpretability_result: "InterpretabilityResult",
        robustness_result: "RobustnessResult",
        transparency_result: "TransparencyResult",
    ) -> GoldenTriangleResult:
        """Compute the Golden Triangle from pillar results."""

        # Entropy = diversity signal (from bias pillar)
        # High entropy = diverse, balanced predictions → good
        entropy = self._compute_entropy_component(bias_result)

        # Symmetry = fairness signal (from bias + transparency)
        symmetry = self._compute_symmetry_component(bias_result, transparency_result)

        # Information = clarity signal (from interpretability + robustness)
        information = self._compute_information_component(interpretability_result, robustness_result)

        # Raw product (geometric mean for stability)
        product = entropy * symmetry * information
        score = self._normalize(product)

        phase = self._classify_phase(score)

        return GoldenTriangleResult(
            entropy=round(entropy, 4),
            symmetry=round(symmetry, 4),
            information=round(information, 4),
            product=round(product, 6),
            score=round(score, 4),
            in_optimal_zone=score >= self.OPTIMAL_ZONE_THRESHOLD,
            phase=phase,
        )

    def _compute_entropy_component(self, bias_result: "BiasFairnessResult") -> float:
        """
        Compute normalized entropy from prediction distribution.
        High entropy (diverse predictions) is desirable — avoids homogeneous discrimination.
        """
        probs = bias_result.prediction_distribution
        if probs is None or len(probs) == 0:
            return 0.5  # unknown → neutral

        probs_arr = np.array(probs, dtype=float)
        probs_arr = probs_arr / probs_arr.sum()  # normalize

        # Shannon entropy
        entropy = -np.sum(probs_arr * np.log2(probs_arr + 1e-10))
        max_entropy = math.log2(len(probs_arr)) if len(probs_arr) > 1 else 1.0
        normalized = entropy / max_entropy if max_entropy > 0 else 0.5

        return float(np.clip(normalized, 0.0, 1.0))

    def _compute_symmetry_component(
        self,
        bias_result: "BiasFairnessResult",
        transparency_result: "TransparencyResult",
    ) -> float:
        """
        Compute symmetry from fairness metrics.
        Perfect symmetry = all groups treated identically.
        """
        si = bias_result.symmetry_index          # 0.0–1.0
        ps = transparency_result.provenance_score  # 0.0–1.0

        # Weighted combination: symmetry index dominant (0.7), provenance reinforces (0.3)
        symmetry = 0.7 * si + 0.3 * ps
        return float(np.clip(symmetry, 0.0, 1.0))

    def _compute_information_component(
        self,
        interp_result: "InterpretabilityResult",
        robust_result: "RobustnessResult",
    ) -> float:
        """
        Compute information quality from interpretability + robustness.
        High information = clear, stable, consistent explanations.
        """
        coherence = interp_result.coherence_score     # 0.0–1.0
        stability = robust_result.stability_index     # 0.0–1.0
        authenticity = interp_result.information_authenticity  # 0.0–1.0

        information = 0.4 * coherence + 0.35 * stability + 0.25 * authenticity
        return float(np.clip(information, 0.0, 1.0))

    def _normalize(self, product: float) -> float:
        """
        Normalize the raw product to [0, 1].
        Uses cube root to handle the geometric mean of three [0,1] values.
        """
        # Cube root of product gives geometric mean
        score = product ** (1 / 3) if product > 0 else 0.0
        return float(np.clip(score, 0.0, 1.0))

    def _classify_phase(self, score: float) -> str:
        if score >= self.PHASE_BOUNDARIES["trustworthy"]:
            return "trustworthy"
        elif score >= self.PHASE_BOUNDARIES["marginal"]:
            return "marginal"
        elif score >= self.PHASE_BOUNDARIES["risky"]:
            return "risky"
        else:
            return "critical"
