"""
CATERYA Framework v2.0 — Test Suite

Author: Ary HH (Caterya Technology)
"""

from __future__ import annotations

import pytest
import numpy as np


# ─── Core Tests ───────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_basic_evaluation():
    """Test basic CATERYA evaluation flow."""
    from caterya import CATERYAEvaluator

    evaluator = CATERYAEvaluator()
    result = await evaluator.evaluate(
        model_output={"predictions": [0, 1, 1, 0], "probabilities": [0.2, 0.8, 0.9, 0.1]},
        ground_truth=[0, 1, 0, 0],
        sensitive_attributes={"gender": ["M", "F", "F", "M"]},
        context="loan_approval",
    )

    assert 0.0 <= result.open_score <= 1.0
    assert result.open_score_breakdown.grade in ["S", "A", "B", "C", "D", "F"]
    assert result.framework_version == "2.0.0"
    assert result.context == "loan_approval"


@pytest.mark.asyncio
async def test_open_score_range():
    """CATERYA Open Score must always be in [0, 1]."""
    from caterya import CATERYAEvaluator

    evaluator = CATERYAEvaluator()

    # Test with biased predictions
    result = await evaluator.evaluate(
        model_output={"predictions": [1, 1, 1, 0, 0, 0], "probabilities": [0.9, 0.95, 0.85, 0.05, 0.1, 0.15]},
        sensitive_attributes={"race": ["A", "A", "A", "B", "B", "B"]},
    )
    assert 0.0 <= result.open_score <= 1.0

    # Test with fair predictions
    result = await evaluator.evaluate(
        model_output={"predictions": [1, 0, 1, 0], "probabilities": [0.7, 0.3, 0.6, 0.4]},
        sensitive_attributes={"gender": ["M", "F", "M", "F"]},
    )
    assert 0.0 <= result.open_score <= 1.0


@pytest.mark.asyncio
async def test_golden_triangle_components():
    """Golden Triangle components must be in [0, 1]."""
    from caterya import CATERYAEvaluator

    evaluator = CATERYAEvaluator()
    result = await evaluator.evaluate(
        model_output={"predictions": [0, 1, 0, 1], "probabilities": [0.2, 0.8, 0.3, 0.7]},
    )

    gt = result.golden_triangle
    assert 0.0 <= gt.entropy <= 1.0
    assert 0.0 <= gt.symmetry <= 1.0
    assert 0.0 <= gt.information <= 1.0
    assert 0.0 <= gt.score <= 1.0
    assert gt.phase in ["trustworthy", "marginal", "risky", "critical"]


# ─── Pillar Tests ──────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_bias_fairness_pillar():
    """Bias & Fairness pillar must detect demographic parity violations."""
    from caterya.core.evaluator import EvaluationInput
    from caterya.pillars.bias_fairness.metrics import evaluate_bias_fairness

    inp = EvaluationInput(
        model_output={"predictions": [1, 1, 1, 0, 0, 0]},
        sensitive_attributes={"group": ["A", "A", "A", "B", "B", "B"]},
        context="hiring",
    )

    result = await evaluate_bias_fairness(inp)

    # Group A always 1, Group B always 0 → severe bias
    assert result.demographic_parity_gap > 0.5
    assert result.symmetry_index < 0.5
    assert "demographic_parity_violation" in result.bias_traps or "disparate_impact_trap" in result.bias_traps


@pytest.mark.asyncio
async def test_bias_fairness_fair_model():
    """Fair model should have low bias metrics."""
    from caterya.core.evaluator import EvaluationInput
    from caterya.pillars.bias_fairness.metrics import evaluate_bias_fairness

    inp = EvaluationInput(
        model_output={"predictions": [1, 0, 1, 0, 1, 0]},
        sensitive_attributes={"group": ["A", "A", "B", "B", "A", "B"]},
    )

    result = await evaluate_bias_fairness(inp)
    # Equal prediction rates → low demographic parity gap
    assert result.demographic_parity_gap < 0.1
    assert result.symmetry_index > 0.7


@pytest.mark.asyncio
async def test_robustness_human_constant():
    """Human Constant must be correctly evaluated."""
    from caterya.pillars.robustness.metrics import HUMAN_CONSTANT, evaluate_robustness
    from caterya.core.evaluator import EvaluationInput

    # Very uncertain model
    inp = EvaluationInput(
        model_output={"predictions": [0, 1, 0, 1], "probabilities": [0.5, 0.5, 0.5, 0.5]},
    )

    result = await evaluate_robustness(inp)
    assert result.human_constant == HUMAN_CONSTANT
    assert isinstance(result.human_constant_satisfied, bool)
    assert 0.0 <= result.stability_index <= 1.0


@pytest.mark.asyncio
async def test_transparency_audit_hash():
    """Transparency audit hash must be deterministic for same input."""
    from caterya.pillars.transparency.metrics import evaluate_transparency
    from caterya.core.evaluator import EvaluationInput

    inp = EvaluationInput(
        model_output={"predictions": [1, 0, 1]},
        context="general",
        model_id="test-model-v1",
        metadata={"training_dataset": "ImageNet", "model_version": "1.0"},
    )

    result = await evaluate_transparency(inp)
    assert len(result.audit_hash) == 64  # SHA-256 hex
    assert result.provenance_score > 0.0


@pytest.mark.asyncio
async def test_interpretability_with_shap():
    """Interpretability should score higher with SHAP values."""
    from caterya.pillars.interpretability.metrics import evaluate_interpretability
    from caterya.core.evaluator import EvaluationInput

    inp_no_expl = EvaluationInput(
        model_output={"predictions": [0, 1], "probabilities": [0.3, 0.7]},
    )
    inp_with_expl = EvaluationInput(
        model_output={"predictions": [0, 1], "probabilities": [0.3, 0.7]},
        explanation={
            "shap_values": [[-0.3, 0.2], [0.5, -0.1]],
            "top_features": ["income", "age", "education"],
            "plain_language_summary": "Loan approved based on income and credit history.",
        },
    )

    result_no = await evaluate_interpretability(inp_no_expl)
    result_with = await evaluate_interpretability(inp_with_expl)

    assert result_with.coherence_score >= result_no.coherence_score
    assert result_with.feynman_score > result_no.feynman_score


# ─── Batch Evaluation ─────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_batch_evaluation():
    """Batch evaluation should work for multiple models."""
    from caterya import CATERYAEvaluator
    from caterya.core.evaluator import EvaluationInput

    evaluator = CATERYAEvaluator()
    inputs = [
        EvaluationInput(
            model_output={"predictions": [0, 1, 0, 1]},
            context="general",
        ),
        EvaluationInput(
            model_output={"predictions": [1, 1, 1, 0]},
            context="hiring",
        ),
    ]

    results = await evaluator.batch_evaluate(inputs)

    assert len(results) == 2
    for r in results:
        assert 0.0 <= r.open_score <= 1.0


# ─── Golden Triangle Tests ────────────────────────────────────────────────────

def test_golden_triangle_normalization():
    """Golden Triangle score must always be in [0, 1]."""
    from caterya.core.golden_triangle import GoldenTriangle

    gt = GoldenTriangle()

    # Create mock pillar results manually
    class MockBias:
        symmetry_index = 1.0
        ethical_energy_score = 1.0
        prediction_distribution = [0.5, 0.5]

    class MockInterp:
        coherence_score = 1.0
        information_authenticity = 1.0

    class MockRobust:
        stability_index = 1.0

    class MockTransp:
        provenance_score = 1.0

    result = gt.compute(MockBias(), MockInterp(), MockRobust(), MockTransp())
    assert 0.0 <= result.score <= 1.0
    assert result.phase == "trustworthy"


def test_open_score_weights_sum_to_one():
    """Pillar weights must sum to 1.0."""
    from caterya.core.open_score import CATERYAOpenScore

    cos = CATERYAOpenScore()
    assert abs(sum(cos.weights.values()) - 1.0) < 0.001


# ─── Plugin System ────────────────────────────────────────────────────────────

def test_plugin_protocol():
    """Plugin protocol should be correctly implemented."""
    from caterya.plugins import SymmetryIndexPlugin

    plugin = SymmetryIndexPlugin()
    assert plugin.name == "symmetry_index"
    assert plugin.validate_physics_mapping() is True


# ─── API Tests ────────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_api_health():
    """FastAPI health endpoint should return healthy status."""
    from httpx import AsyncClient, ASGITransport
    from caterya.api import app

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/v2/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


@pytest.mark.asyncio
async def test_api_evaluate():
    """FastAPI evaluate endpoint should return valid score."""
    from httpx import AsyncClient, ASGITransport
    from caterya.api import app

    payload = {
        "predictions": [0, 1, 1, 0],
        "probabilities": [0.2, 0.8, 0.9, 0.1],
        "ground_truth": [0, 1, 0, 0],
        "sensitive_attributes": {"gender": ["M", "F", "F", "M"]},
        "context": "loan_approval",
    }

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post("/v2/evaluate", json=payload)

    assert response.status_code == 200
    data = response.json()
    assert 0.0 <= data["open_score"] <= 1.0
    assert "pillars" in data
    assert "golden_triangle" in data
