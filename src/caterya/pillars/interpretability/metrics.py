"""
Pillar 2: Interpretability (Information Principle)

Physics metaphor: Information Authenticity measures whether explanations
are informationally equivalent to the actual model decision process —
like checking if a hologram faithfully reconstructs the original wave.

Key Metrics:
  - Information Authenticity: explanation fidelity
  - Ethical Coherence Score: consistency across contexts
  - Feynman Test: explainability to layperson in 5 minutes

Author: Ary HH (Caterya Technology)
"""

from __future__ import annotations

import asyncio
from dataclasses import dataclass, field
from typing import Any

import numpy as np


@dataclass
class InterpretabilityResult:
    """Result from Pillar 2: Interpretability evaluation."""

    coherence_score: float            # 0.0–1.0 overall interpretability
    information_authenticity: float   # 0.0–1.0 fidelity of explanations
    feynman_score: float              # 0.0–1.0 layperson explainability
    explanation_complexity: float     # 0.0–1.0 (0=simple, 1=complex)
    feature_importance_consistency: float  # 0.0–1.0
    context_sensitivity: float        # 0.0–1.0 how well context is captured
    warnings: list[str] = field(default_factory=list)


async def evaluate_interpretability(inp: Any) -> InterpretabilityResult:
    """Async evaluation of interpretability metrics."""
    await asyncio.sleep(0)

    explanation = inp.explanation or {}
    predictions = inp.model_output.get("predictions", [])
    probabilities = inp.model_output.get("probabilities", None)

    # Information Authenticity
    info_auth = _information_authenticity(explanation, predictions, probabilities)

    # Ethical Coherence Score
    coherence = _ethical_coherence_score(explanation, inp.context)

    # Feynman Test score (heuristic)
    feynman = _feynman_test_score(explanation)

    # Explanation complexity
    complexity = _explanation_complexity(explanation)

    # Feature importance consistency
    fi_consistency = _feature_importance_consistency(explanation)

    warnings = []
    if not explanation:
        warnings.append("No explanation artifacts provided. Scores estimated from output statistics only.")

    return InterpretabilityResult(
        coherence_score=round(coherence, 4),
        information_authenticity=round(info_auth, 4),
        feynman_score=round(feynman, 4),
        explanation_complexity=round(complexity, 4),
        feature_importance_consistency=round(fi_consistency, 4),
        context_sensitivity=round(_context_sensitivity(explanation, inp.context), 4),
        warnings=warnings,
    )


def _information_authenticity(
    explanation: dict[str, Any],
    predictions: list[Any],
    probabilities: list[float] | None,
) -> float:
    """
    Measure how faithfully explanations represent model internals.
    If SHAP/LIME values available, compute fidelity. Otherwise estimate.
    """
    if not explanation:
        # No explanation: estimate from prediction entropy
        if probabilities:
            probs = np.array(probabilities)
            entropy = -np.sum(probs * np.log2(probs + 1e-10))
            # High entropy predictions with no explanations → low authenticity
            max_entropy = np.log2(len(probs) + 1e-10)
            return float(np.clip(1.0 - entropy / (max_entropy + 1e-10), 0.2, 0.8))
        return 0.4

    # SHAP values present
    if "shap_values" in explanation:
        shap_vals = np.array(explanation["shap_values"])
        # Fidelity: are SHAP values consistent with prediction direction?
        if probabilities:
            probs = np.array(probabilities)
            shap_sum = shap_vals.sum(axis=-1) if shap_vals.ndim > 1 else shap_vals
            # Pearson correlation between SHAP sum and predictions
            if len(shap_sum) == len(probs) and len(probs) > 1:
                corr = np.corrcoef(shap_sum, probs)[0, 1]
                return float(np.clip((corr + 1) / 2, 0.0, 1.0))
        return 0.75

    # LIME or custom explanations
    if "lime_explanation" in explanation or "feature_attributions" in explanation:
        return 0.65

    return 0.5


def _ethical_coherence_score(explanation: dict[str, Any], context: str) -> float:
    """
    Coherence: do explanations remain stable and logically consistent?
    """
    if not explanation:
        return 0.45

    has_shap = "shap_values" in explanation
    has_lime = "lime_explanation" in explanation
    has_context = "context_explanation" in explanation
    has_counterfactuals = "counterfactuals" in explanation

    score = 0.40  # base
    if has_shap:
        score += 0.20
    if has_lime:
        score += 0.15
    if has_context:
        score += 0.15
    if has_counterfactuals:
        score += 0.10

    # Context bonus
    if context in ["loan_approval", "hiring", "healthcare", "criminal_justice"]:
        score = min(score + 0.05, 1.0)  # high-stakes contexts require better explanations

    return float(np.clip(score, 0.0, 1.0))


def _feynman_test_score(explanation: dict[str, Any]) -> float:
    """
    Feynman Test: Can a layperson understand the model's decisions in 5 minutes?
    Heuristic based on explanation richness and plain-language summary.
    """
    if not explanation:
        return 0.30

    score = 0.40
    if "plain_language_summary" in explanation:
        score += 0.30
    if "top_features" in explanation:
        n_features = len(explanation["top_features"])
        if n_features <= 5:
            score += 0.20  # few features = more explainable
        elif n_features <= 10:
            score += 0.10
    if "decision_rules" in explanation:
        score += 0.10

    return float(np.clip(score, 0.0, 1.0))


def _explanation_complexity(explanation: dict[str, Any]) -> float:
    """Lower complexity = more interpretable."""
    if not explanation:
        return 0.5

    n_features = len(explanation.get("top_features", []))
    n_rules = len(explanation.get("decision_rules", []))
    total_elements = n_features + n_rules

    # Normalized: >20 elements = high complexity
    return float(np.clip(total_elements / 20.0, 0.0, 1.0))


def _feature_importance_consistency(explanation: dict[str, Any]) -> float:
    """Are the top features stable across samples?"""
    if "feature_importance_variance" in explanation:
        variance = float(explanation["feature_importance_variance"])
        return float(np.clip(1.0 - variance, 0.0, 1.0))
    if "shap_values" in explanation:
        shap = np.array(explanation["shap_values"])
        if shap.ndim > 1:
            variance = float(np.var(np.argsort(-np.abs(shap), axis=1)[:, 0]))
            return float(np.clip(1.0 - variance / 10.0, 0.0, 1.0))
    return 0.6


def _context_sensitivity(explanation: dict[str, Any], context: str) -> float:
    """Does the explanation account for deployment context?"""
    if "context_explanation" in explanation:
        ctx = explanation["context_explanation"]
        if isinstance(ctx, str) and context.lower() in ctx.lower():
            return 0.90
        return 0.70
    return 0.40
