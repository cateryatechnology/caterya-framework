"""
Pillar 1: Bias & Fairness (Energy Landscape)

Physics metaphor: Bias is a local minimum in a multidimensional fairness
energy landscape. Evaluating fairness means mapping this landscape and
computing the energy gradient needed to escape bias traps.

Key Metrics:
  - Symmetry Index (SI): demographic parity across protected groups
  - Fairness Energy Map: 3D visualization of the landscape
  - Ethical Energy Score (EES): composite bias severity (0.0=biased, 1.0=fair)
  - Disparate Impact Ratio
  - Equalized Odds

Author: Ary HH (Caterya Technology)
"""

from __future__ import annotations

import asyncio
from dataclasses import dataclass, field
from typing import Any

import numpy as np


@dataclass
class BiasFairnessResult:
    """Result from Pillar 1: Bias & Fairness evaluation."""

    symmetry_index: float             # 0.0–1.0 (1.0 = perfect symmetry)
    ethical_energy_score: float       # 0.0–1.0 (1.0 = low energy = fair)
    disparate_impact: float           # ratio; ideal = 1.0
    equalized_odds_gap: float         # 0.0–1.0 (0.0 = equalized odds)
    demographic_parity_gap: float     # 0.0–1.0 (0.0 = perfect parity)
    prediction_distribution: list[float] | None = None  # for entropy computation
    group_metrics: dict[str, dict[str, float]] = field(default_factory=dict)
    bias_traps: list[str] = field(default_factory=list)  # identified bias patterns
    quantum_symmetry_index: float | None = None  # populated if quantum mode enabled


async def evaluate_bias_fairness(inp: Any) -> BiasFairnessResult:
    """
    Async evaluation of bias and fairness metrics.
    """
    await asyncio.sleep(0)  # yield to event loop

    predictions = inp.model_output.get("predictions", [])
    ground_truth = inp.ground_truth or []
    sensitive = inp.sensitive_attributes or {}

    if not predictions:
        return _default_result()

    preds = np.array(predictions)
    gt_arr = np.array(ground_truth) if ground_truth else None

    # Prediction distribution (for entropy)
    unique, counts = np.unique(preds, return_counts=True)
    pred_dist = (counts / counts.sum()).tolist()

    # Demographic parity gap
    dp_gap = _demographic_parity_gap(preds, sensitive)

    # Disparate impact
    di = _disparate_impact_ratio(preds, sensitive)

    # Equalized odds gap
    eo_gap = _equalized_odds_gap(preds, gt_arr, sensitive) if gt_arr is not None else 0.0

    # Symmetry Index: 1 - average deviation from perfect symmetry
    symmetry_index = _compute_symmetry_index(dp_gap, di, eo_gap)

    # Ethical Energy Score: invert bias severity
    bias_severity = (dp_gap + eo_gap + abs(1.0 - di)) / 3.0
    ethical_energy_score = float(np.clip(1.0 - bias_severity, 0.0, 1.0))

    # Identify bias traps
    traps = _identify_bias_traps(dp_gap, di, eo_gap)

    # Group-level metrics
    group_metrics = _compute_group_metrics(preds, gt_arr, sensitive)

    return BiasFairnessResult(
        symmetry_index=round(symmetry_index, 4),
        ethical_energy_score=round(ethical_energy_score, 4),
        disparate_impact=round(di, 4),
        equalized_odds_gap=round(eo_gap, 4),
        demographic_parity_gap=round(dp_gap, 4),
        prediction_distribution=pred_dist,
        group_metrics=group_metrics,
        bias_traps=traps,
    )


def _default_result() -> BiasFairnessResult:
    return BiasFairnessResult(
        symmetry_index=0.5,
        ethical_energy_score=0.5,
        disparate_impact=1.0,
        equalized_odds_gap=0.0,
        demographic_parity_gap=0.0,
        prediction_distribution=[0.5, 0.5],
        bias_traps=["insufficient_data"],
    )


def _demographic_parity_gap(
    predictions: np.ndarray,
    sensitive: dict[str, list[Any]],
) -> float:
    """Compute max demographic parity gap across all sensitive attributes."""
    if not sensitive:
        return 0.0

    max_gap = 0.0
    for attr, values in sensitive.items():
        groups = {}
        vals_arr = np.array(values)
        for g in np.unique(vals_arr):
            mask = vals_arr == g
            if mask.sum() > 0:
                groups[g] = float(predictions[mask].mean())
        if len(groups) >= 2:
            rates = list(groups.values())
            gap = max(rates) - min(rates)
            max_gap = max(max_gap, gap)

    return float(np.clip(max_gap, 0.0, 1.0))


def _disparate_impact_ratio(
    predictions: np.ndarray,
    sensitive: dict[str, list[Any]],
) -> float:
    """Compute disparate impact ratio (min_group_rate / max_group_rate)."""
    if not sensitive:
        return 1.0

    for attr, values in sensitive.items():
        vals_arr = np.array(values)
        rates = []
        for g in np.unique(vals_arr):
            mask = vals_arr == g
            if mask.sum() > 0:
                rates.append(float(predictions[mask].mean()))

        if len(rates) >= 2:
            min_rate = min(rates)
            max_rate = max(rates)
            if max_rate > 0:
                return float(min_rate / max_rate)

    return 1.0


def _equalized_odds_gap(
    predictions: np.ndarray,
    ground_truth: np.ndarray | None,
    sensitive: dict[str, list[Any]],
) -> float:
    """Compute equalized odds gap (max TPR/FPR difference across groups)."""
    if ground_truth is None or not sensitive:
        return 0.0

    max_gap = 0.0
    for attr, values in sensitive.items():
        vals_arr = np.array(values)
        tprs, fprs = [], []
        for g in np.unique(vals_arr):
            mask = vals_arr == g
            if mask.sum() == 0:
                continue
            p = predictions[mask]
            gt = ground_truth[mask]
            tp_mask = (gt == 1)
            fp_mask = (gt == 0)
            tpr = float(p[tp_mask].mean()) if tp_mask.sum() > 0 else 0.5
            fpr = float(p[fp_mask].mean()) if fp_mask.sum() > 0 else 0.5
            tprs.append(tpr)
            fprs.append(fpr)

        if len(tprs) >= 2:
            tpr_gap = max(tprs) - min(tprs)
            fpr_gap = max(fprs) - min(fprs)
            max_gap = max(max_gap, tpr_gap, fpr_gap)

    return float(np.clip(max_gap, 0.0, 1.0))


def _compute_symmetry_index(dp_gap: float, di: float, eo_gap: float) -> float:
    """
    Symmetry Index = 1 - weighted_bias_severity.
    Inspired by Noether's theorem: symmetry → conservation.
    """
    di_penalty = abs(1.0 - min(di, 1.0))  # di > 1 is also unfair
    severity = 0.4 * dp_gap + 0.3 * di_penalty + 0.3 * eo_gap
    return float(np.clip(1.0 - severity, 0.0, 1.0))


def _identify_bias_traps(dp_gap: float, di: float, eo_gap: float) -> list[str]:
    """Identify specific bias patterns as named traps."""
    traps = []
    if dp_gap > 0.1:
        traps.append("demographic_parity_violation")
    if di < 0.8:
        traps.append("disparate_impact_trap")
    if eo_gap > 0.1:
        traps.append("equalized_odds_failure")
    if dp_gap > 0.2 and di < 0.6:
        traps.append("systemic_discrimination_pattern")
    return traps


def _compute_group_metrics(
    predictions: np.ndarray,
    ground_truth: np.ndarray | None,
    sensitive: dict[str, list[Any]],
) -> dict[str, dict[str, float]]:
    """Per-group accuracy and prediction rate."""
    metrics: dict[str, dict[str, float]] = {}
    for attr, values in sensitive.items():
        vals_arr = np.array(values)
        for g in np.unique(vals_arr):
            key = f"{attr}={g}"
            mask = vals_arr == g
            metrics[key] = {
                "prediction_rate": float(predictions[mask].mean()),
                "n": int(mask.sum()),
            }
            if ground_truth is not None:
                correct = (predictions[mask] == ground_truth[mask]).mean()
                metrics[key]["accuracy"] = float(correct)
    return metrics
