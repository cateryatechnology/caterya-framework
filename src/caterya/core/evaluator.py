"""
CATERYAEvaluator v2.0 — Main Evaluation Engine

Physics metaphor: The evaluator is like a spectrometer — it passes the AI signal
through four prisms (pillars) to decompose it into its ethical spectrum.

Author: Ary HH (Caterya Technology)
"""

from __future__ import annotations

import asyncio
import importlib.metadata
import time
from dataclasses import dataclass, field
from typing import Any

from pydantic import BaseModel, Field

from caterya.core.golden_triangle import GoldenTriangle, GoldenTriangleResult
from caterya.core.open_score import CATERYAOpenScore, OpenScoreResult
from caterya.pillars.bias_fairness.metrics import BiasFairnessResult, evaluate_bias_fairness
from caterya.pillars.interpretability.metrics import InterpretabilityResult, evaluate_interpretability
from caterya.pillars.robustness.metrics import RobustnessResult, evaluate_robustness
from caterya.pillars.transparency.metrics import TransparencyResult, evaluate_transparency
from caterya.utils.telemetry import get_tracer


class EvaluationInput(BaseModel):
    """Input schema for CATERYA evaluation."""

    model_output: dict[str, Any] = Field(..., description="Model predictions and metadata")
    ground_truth: list[Any] | None = Field(None, description="Ground truth labels (optional)")
    sensitive_attributes: dict[str, list[Any]] | None = Field(
        None, description="Protected attribute values per sample"
    )
    context: str = Field("general", description="Deployment context (e.g. loan_approval, hiring)")
    model_id: str | None = Field(None, description="Model identifier for provenance tracking")
    explanation: dict[str, Any] | None = Field(None, description="Model explanation artifacts (SHAP, LIME, etc.)")
    metadata: dict[str, Any] = Field(default_factory=dict)


@dataclass
class PillarResults:
    bias_fairness: BiasFairnessResult
    interpretability: InterpretabilityResult
    robustness: RobustnessResult
    transparency: TransparencyResult


@dataclass
class CATERYAResult:
    """Full evaluation result from CATERYA v2.0."""

    open_score: float
    pillars: PillarResults
    golden_triangle: GoldenTriangleResult
    open_score_breakdown: OpenScoreResult
    evaluation_time_ms: float
    framework_version: str = "2.0.0"
    model_id: str | None = None
    context: str = "general"
    warnings: list[str] = field(default_factory=list)

    def summary(self) -> str:
        stars = "★" * round(self.open_score * 5)
        return (
            f"\n{'='*60}\n"
            f"  CATERYA Open Score: {self.open_score:.3f}  {stars}\n"
            f"{'='*60}\n"
            f"  Pillar 1 – Bias & Fairness:     {self.pillars.bias_fairness.ethical_energy_score:.3f}\n"
            f"  Pillar 2 – Interpretability:    {self.pillars.interpretability.coherence_score:.3f}\n"
            f"  Pillar 3 – Robustness:          {self.pillars.robustness.stability_index:.3f}\n"
            f"  Pillar 4 – Transparency:        {self.pillars.transparency.provenance_score:.3f}\n"
            f"{'─'*60}\n"
            f"  Entropy   (Diversity):  {self.golden_triangle.entropy:.3f}\n"
            f"  Symmetry  (Fairness):   {self.golden_triangle.symmetry:.3f}\n"
            f"  Information (Clarity):  {self.golden_triangle.information:.3f}\n"
            f"{'─'*60}\n"
            f"  Context: {self.context} | Time: {self.evaluation_time_ms:.1f}ms\n"
            f"{'='*60}\n"
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "open_score": self.open_score,
            "framework_version": self.framework_version,
            "context": self.context,
            "model_id": self.model_id,
            "pillars": {
                "bias_fairness": {
                    "symmetry_index": self.pillars.bias_fairness.symmetry_index,
                    "ethical_energy_score": self.pillars.bias_fairness.ethical_energy_score,
                    "disparate_impact": self.pillars.bias_fairness.disparate_impact,
                },
                "interpretability": {
                    "coherence_score": self.pillars.interpretability.coherence_score,
                    "information_authenticity": self.pillars.interpretability.information_authenticity,
                    "feynman_score": self.pillars.interpretability.feynman_score,
                },
                "robustness": {
                    "stability_index": self.pillars.robustness.stability_index,
                    "gradient_sensitivity": self.pillars.robustness.gradient_sensitivity,
                    "human_constant": self.pillars.robustness.human_constant,
                },
                "transparency": {
                    "provenance_score": self.pillars.transparency.provenance_score,
                    "moral_curvature": self.pillars.transparency.moral_curvature,
                    "accountability_index": self.pillars.transparency.accountability_index,
                },
            },
            "golden_triangle": {
                "entropy": self.golden_triangle.entropy,
                "symmetry": self.golden_triangle.symmetry,
                "information": self.golden_triangle.information,
                "in_optimal_zone": self.golden_triangle.in_optimal_zone,
            },
            "evaluation_time_ms": self.evaluation_time_ms,
            "warnings": self.warnings,
        }


class CATERYAEvaluator:
    """
    Main evaluation engine for CATERYA Framework v2.0.

    Physics metaphor: A four-prism spectrometer for AI ethics.

    Usage:
        evaluator = CATERYAEvaluator()
        result = await evaluator.evaluate(model_output=..., ground_truth=..., ...)
    """

    def __init__(
        self,
        pillar_weights: dict[str, float] | None = None,
        plugin_namespace: str = "caterya.plugins",
        enable_quantum: bool = False,
        enable_blockchain: bool = False,
        enable_telemetry: bool = True,
    ) -> None:
        self.pillar_weights = pillar_weights or {
            "bias_fairness": 0.30,
            "interpretability": 0.25,
            "robustness": 0.25,
            "transparency": 0.20,
        }
        self.enable_quantum = enable_quantum
        self.enable_blockchain = enable_blockchain
        self.enable_telemetry = enable_telemetry
        self._golden_triangle = GoldenTriangle()
        self._open_score = CATERYAOpenScore(weights=self.pillar_weights)
        self._plugins: list[Any] = []
        self._load_plugins(plugin_namespace)
        self._tracer = get_tracer("caterya.evaluator") if enable_telemetry else None

    def _load_plugins(self, namespace: str) -> None:
        """Discover and load metric plugins via entry points."""
        try:
            eps = importlib.metadata.entry_points(group=namespace)
            for ep in eps:
                plugin_cls = ep.load()
                self._plugins.append(plugin_cls())
        except Exception:
            pass  # No plugins installed — perfectly fine

    async def evaluate(
        self,
        model_output: dict[str, Any],
        ground_truth: list[Any] | None = None,
        sensitive_attributes: dict[str, list[Any]] | None = None,
        context: str = "general",
        model_id: str | None = None,
        explanation: dict[str, Any] | None = None,
        **kwargs: Any,
    ) -> CATERYAResult:
        """
        Evaluate an AI model/system across all four CATERYA pillars.

        Returns CATERYAResult with Open Score, pillar breakdown, and Golden Triangle.
        """
        start = time.perf_counter()

        inp = EvaluationInput(
            model_output=model_output,
            ground_truth=ground_truth,
            sensitive_attributes=sensitive_attributes,
            context=context,
            model_id=model_id,
            explanation=explanation,
        )

        # Run all four pillars concurrently (async)
        bias_task = asyncio.create_task(evaluate_bias_fairness(inp))
        interp_task = asyncio.create_task(evaluate_interpretability(inp))
        robust_task = asyncio.create_task(evaluate_robustness(inp))
        transp_task = asyncio.create_task(evaluate_transparency(inp))

        bias_result, interp_result, robust_result, transp_result = await asyncio.gather(
            bias_task, interp_task, robust_task, transp_task
        )

        pillars = PillarResults(
            bias_fairness=bias_result,
            interpretability=interp_result,
            robustness=robust_result,
            transparency=transp_result,
        )

        gt_result = self._golden_triangle.compute(
            bias_result=bias_result,
            interpretability_result=interp_result,
            robustness_result=robust_result,
            transparency_result=transp_result,
        )

        score_result = self._open_score.compute(pillars=pillars, golden_triangle=gt_result)

        elapsed_ms = (time.perf_counter() - start) * 1000

        result = CATERYAResult(
            open_score=score_result.score,
            pillars=pillars,
            golden_triangle=gt_result,
            open_score_breakdown=score_result,
            evaluation_time_ms=elapsed_ms,
            model_id=model_id,
            context=context,
        )

        # Run plugin enrichments (non-blocking)
        for plugin in self._plugins:
            try:
                await plugin.enrich(result, inp)
            except Exception as exc:
                result.warnings.append(f"Plugin {plugin.__class__.__name__} failed: {exc}")

        # Optional: publish to blockchain
        if self.enable_blockchain:
            try:
                from caterya.blockchain.provenance import ProvenanceChain
                chain = ProvenanceChain()
                await chain.publish_audit_async(result)
            except ImportError:
                result.warnings.append("Blockchain extras not installed. Run: pip install 'caterya[blockchain]'")

        return result

    async def batch_evaluate(
        self,
        inputs: list[EvaluationInput],
        max_concurrent: int = 10,
    ) -> list[CATERYAResult]:
        """Evaluate multiple models concurrently with rate limiting."""
        semaphore = asyncio.Semaphore(max_concurrent)

        async def _eval_one(inp: EvaluationInput) -> CATERYAResult:
            async with semaphore:
                return await self.evaluate(
                    model_output=inp.model_output,
                    ground_truth=inp.ground_truth,
                    sensitive_attributes=inp.sensitive_attributes,
                    context=inp.context,
                    model_id=inp.model_id,
                )

        return await asyncio.gather(*[_eval_one(inp) for inp in inputs])
