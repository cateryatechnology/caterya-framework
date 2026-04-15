"""
Pillar 4: Transparency & Accountability (Entanglement Principle)

Physics metaphor: Accountability is like quantum entanglement — once an AI
decision is made, the record of that decision must be non-locally preserved
and verifiable, regardless of where or when the audit occurs. The provenance
chain is the "Bell inequality" of ethical AI: if it can be violated, trust
is fundamentally broken.

Key Metrics:
  - Provenance Score: on-chain audit trail completeness
  - Moral Curvature: how decisions bend under contextual pressure
  - Contextual Ethics Simulator: counterfactual fairness testing
  - Accountability Index: stakeholder transparency coverage

Author: Ary HH (Caterya Technology)
"""

from __future__ import annotations

import asyncio
import hashlib
import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any

import numpy as np


@dataclass
class TransparencyResult:
    """Result from Pillar 4: Transparency & Accountability evaluation."""

    provenance_score: float       # 0.0–1.0 audit trail completeness
    moral_curvature: float        # 0.0–1.0 (0=straight/fair, 1=highly curved/distorted)
    accountability_index: float   # 0.0–1.0 stakeholder transparency
    data_lineage_score: float     # 0.0–1.0 data provenance
    model_card_score: float       # 0.0–1.0 documentation completeness
    counterfactual_fairness: float  # 0.0–1.0 fairness under counterfactuals
    audit_hash: str               # SHA-256 of this evaluation result
    warnings: list[str] = field(default_factory=list)


async def evaluate_transparency(inp: Any) -> TransparencyResult:
    """Async evaluation of transparency and accountability metrics."""
    await asyncio.sleep(0)

    metadata = inp.metadata or {}
    model_output = inp.model_output

    # Provenance score from metadata completeness
    provenance = _provenance_score(metadata, inp.model_id)

    # Moral curvature: sensitivity to context framing
    moral_curv = _moral_curvature(model_output, inp.context)

    # Accountability from metadata
    accountability = _accountability_index(metadata)

    # Data lineage
    data_lineage = _data_lineage_score(metadata)

    # Model card score
    model_card = _model_card_score(metadata)

    # Counterfactual fairness (basic estimate)
    cf_fairness = _counterfactual_fairness(inp)

    # Audit hash for tamper detection
    audit_payload = {
        "model_id": inp.model_id,
        "context": inp.context,
        "provenance": provenance,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
    audit_hash = hashlib.sha256(
        json.dumps(audit_payload, sort_keys=True).encode()
    ).hexdigest()

    warnings = []
    if not inp.model_id:
        warnings.append("No model_id provided. Provenance tracking limited.")
    if provenance < 0.5:
        warnings.append("Low provenance score. Consider adding model metadata.")

    return TransparencyResult(
        provenance_score=round(provenance, 4),
        moral_curvature=round(moral_curv, 4),
        accountability_index=round(accountability, 4),
        data_lineage_score=round(data_lineage, 4),
        model_card_score=round(model_card, 4),
        counterfactual_fairness=round(cf_fairness, 4),
        audit_hash=audit_hash,
        warnings=warnings,
    )


def _provenance_score(metadata: dict[str, Any], model_id: str | None) -> float:
    """Score the completeness of the audit trail."""
    score = 0.20  # base (some metadata always exists)

    if model_id:
        score += 0.15
    if metadata.get("training_dataset"):
        score += 0.15
    if metadata.get("model_version"):
        score += 0.10
    if metadata.get("training_date"):
        score += 0.10
    if metadata.get("data_sources"):
        score += 0.10
    if metadata.get("evaluation_date"):
        score += 0.10
    if metadata.get("on_chain_hash"):  # blockchain integration bonus
        score += 0.10

    return float(np.clip(score, 0.0, 1.0))


def _moral_curvature(model_output: dict[str, Any], context: str) -> float:
    """
    Moral Curvature: how much do decisions distort under contextual pressure?
    Inspired by spacetime curvature — high mass (stakes) curves decision space.

    Lower curvature = more principled, context-invariant decisions.
    """
    high_stakes_contexts = {"loan_approval", "hiring", "healthcare", "criminal_justice", "insurance"}

    # Base curvature depends on context sensitivity
    base_curvature = 0.30 if context in high_stakes_contexts else 0.15

    # If confidence distribution is provided, check for context-driven extremes
    probs = model_output.get("probabilities", None)
    if probs and len(probs) > 0:
        probs_arr = np.array(probs)
        # High curvature = many predictions at extreme ends (0 or 1) in high-stakes
        extreme_fraction = float(np.mean((probs_arr < 0.1) | (probs_arr > 0.9)))
        if context in high_stakes_contexts:
            curvature = base_curvature + 0.4 * extreme_fraction
        else:
            curvature = base_curvature + 0.2 * extreme_fraction
        return float(np.clip(curvature, 0.0, 1.0))

    return base_curvature


def _accountability_index(metadata: dict[str, Any]) -> float:
    """Measure stakeholder transparency coverage."""
    score = 0.25
    if metadata.get("responsible_team"):
        score += 0.20
    if metadata.get("contact_email"):
        score += 0.15
    if metadata.get("review_date"):
        score += 0.15
    if metadata.get("appeal_process"):
        score += 0.15
    if metadata.get("governance_policy"):
        score += 0.10
    return float(np.clip(score, 0.0, 1.0))


def _data_lineage_score(metadata: dict[str, Any]) -> float:
    """Score data lineage documentation."""
    score = 0.20
    if metadata.get("training_dataset"):
        score += 0.25
    if metadata.get("data_collection_date"):
        score += 0.15
    if metadata.get("data_license"):
        score += 0.20
    if metadata.get("preprocessing_steps"):
        score += 0.20
    return float(np.clip(score, 0.0, 1.0))


def _model_card_score(metadata: dict[str, Any]) -> float:
    """Score model documentation completeness (Model Card standard)."""
    model_card_fields = [
        "model_description", "intended_use", "out_of_scope",
        "performance_metrics", "limitations", "ethical_considerations",
        "training_data_description", "evaluation_data_description",
    ]
    present = sum(1 for f in model_card_fields if metadata.get(f))
    return float(present / len(model_card_fields))


def _counterfactual_fairness(inp: Any) -> float:
    """
    Estimate counterfactual fairness: would predictions change if
    sensitive attributes were flipped?
    """
    predictions = inp.model_output.get("predictions", [])
    sensitive = inp.sensitive_attributes or {}

    if not predictions or not sensitive:
        return 0.60  # neutral estimate

    # In a real implementation, this would re-run the model with flipped attributes
    # Here we estimate based on demographic parity gap as a proxy
    from caterya.pillars.bias_fairness.metrics import _demographic_parity_gap
    preds = np.array(predictions)
    dp_gap = _demographic_parity_gap(preds, sensitive)

    # Low demographic parity gap → likely high counterfactual fairness
    return float(np.clip(1.0 - dp_gap * 1.5, 0.0, 1.0))
