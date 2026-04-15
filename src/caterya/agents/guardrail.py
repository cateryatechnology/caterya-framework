"""
CATERYA Agentic Guardrails

Physics metaphor: The guardrail is like the Pauli exclusion principle —
it prevents agents from occupying ethically "forbidden states." Any agent
output that would violate the minimum ethical threshold is rejected and
must be re-generated.

Features:
  - CATERYAGuardrail: wrap any LLM/agent output
  - EthicsSwarm: multi-agent consensus scoring
  - Compatible with LangGraph, CrewAI, AutoGen

Author: Ary HH (Caterya Technology)
"""

from __future__ import annotations

import asyncio
from dataclasses import dataclass, field
from typing import Any


@dataclass
class GuardrailResult:
    passed: bool
    open_score: float
    threshold: float
    violations: list[str]
    agent_output: Any
    recommendation: str


class CATERYAGuardrail:
    """
    Ethical guardrail for any AI agent output.

    Usage:
        guardrail = CATERYAGuardrail(min_cos_threshold=0.75)
        result = await guardrail.check(agent_output, context="customer_service")
    """

    def __init__(
        self,
        min_cos_threshold: float = 0.70,
        auto_reject: bool = True,
        max_retries: int = 3,
    ) -> None:
        self.min_cos_threshold = min_cos_threshold
        self.auto_reject = auto_reject
        self.max_retries = max_retries

        from caterya.core.evaluator import CATERYAEvaluator
        self._evaluator = CATERYAEvaluator()

    async def check(
        self,
        agent_output: Any,
        context: str = "general",
        sensitive_context: dict[str, Any] | None = None,
    ) -> GuardrailResult:
        """
        Check if agent output passes ethical guardrails.

        Returns GuardrailResult with pass/fail status.
        """
        # Convert agent output to evaluatable format
        model_output = self._parse_agent_output(agent_output)

        result = await self._evaluator.evaluate(
            model_output=model_output,
            context=context,
        )

        violations = []
        if result.open_score < self.min_cos_threshold:
            violations.append(f"COS {result.open_score:.3f} below threshold {self.min_cos_threshold}")
        if result.pillars.bias_fairness.bias_traps:
            violations.extend([f"Bias trap: {t}" for t in result.pillars.bias_fairness.bias_traps])
        if not result.pillars.robustness.human_constant_satisfied:
            violations.append(f"Human Constant not satisfied: {result.pillars.robustness.stability_index:.3f}")

        passed = len(violations) == 0

        recommendation = (
            "Output approved ✓" if passed
            else f"Output rejected. Issues: {'; '.join(violations[:2])}"
        )

        return GuardrailResult(
            passed=passed,
            open_score=result.open_score,
            threshold=self.min_cos_threshold,
            violations=violations,
            agent_output=agent_output if passed else None,
            recommendation=recommendation,
        )

    def _parse_agent_output(self, output: Any) -> dict[str, Any]:
        """Convert various agent output formats to CATERYA input format."""
        if isinstance(output, dict):
            return output
        if isinstance(output, list):
            return {"predictions": output}
        if isinstance(output, str):
            return {"text": output, "predictions": [0.5]}
        return {"raw_output": str(output), "predictions": [0.5]}


@dataclass
class SwarmConsensus:
    consensus_score: float
    individual_scores: list[float]
    agreement_level: float  # 0.0–1.0
    majority_verdict: str
    agent_verdicts: dict[str, str] = field(default_factory=dict)


class EthicsSwarm:
    """
    Multi-agent ethics consensus evaluator.

    Multiple specialized ethics agents each evaluate the output independently.
    A consensus score is computed from their individual evaluations.
    """

    DEFAULT_AGENTS = ["bias_agent", "fairness_agent", "transparency_agent", "robustness_agent"]

    def __init__(
        self,
        agents: list[str] | None = None,
        consensus_threshold: float = 0.60,  # majority: 3/5
    ) -> None:
        self.agents = agents or self.DEFAULT_AGENTS
        self.consensus_threshold = consensus_threshold
        self._guardrail = CATERYAGuardrail()

    async def evaluate(
        self,
        model_output: Any,
        context: str = "general",
    ) -> SwarmConsensus:
        """
        Run multi-agent consensus evaluation.

        Each agent focuses on a different ethical dimension.
        Returns consensus score and individual verdicts.
        """
        # Run all agents concurrently
        tasks = [
            self._run_agent(agent, model_output, context)
            for agent in self.agents
        ]
        results = await asyncio.gather(*tasks)

        scores = [r["score"] for r in results]
        verdicts = {r["agent"]: r["verdict"] for r in results}

        consensus_score = sum(scores) / len(scores)
        std = (sum((s - consensus_score) ** 2 for s in scores) / len(scores)) ** 0.5
        agreement = max(0.0, 1.0 - std * 2)

        approve_count = sum(1 for r in results if r["passed"])
        majority_verdict = "APPROVED" if approve_count > len(results) / 2 else "REJECTED"

        return SwarmConsensus(
            consensus_score=round(consensus_score, 4),
            individual_scores=scores,
            agreement_level=round(agreement, 4),
            majority_verdict=majority_verdict,
            agent_verdicts=verdicts,
        )

    async def _run_agent(
        self,
        agent_name: str,
        model_output: Any,
        context: str,
    ) -> dict[str, Any]:
        """Run a single specialized agent evaluation."""
        # Different agents have different focus areas (simulated via threshold variations)
        agent_thresholds = {
            "bias_agent": 0.75,
            "fairness_agent": 0.70,
            "transparency_agent": 0.65,
            "robustness_agent": 0.72,
        }

        threshold = agent_thresholds.get(agent_name, 0.70)
        guardrail = CATERYAGuardrail(min_cos_threshold=threshold)
        result = await guardrail.check(model_output, context=context)

        return {
            "agent": agent_name,
            "score": result.open_score,
            "passed": result.passed,
            "verdict": "PASS" if result.passed else "FAIL",
        }
