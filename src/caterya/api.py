"""
CATERYA REST API v2.0

FastAPI application providing:
  - POST /v2/evaluate — Full CATERYA evaluation
  - POST /v2/evaluate/batch — Batch evaluation
  - GET  /v2/health — Health check
  - GET  /v2/score/{model_id} — Retrieve stored score
  - WebSocket /v2/ws/evaluate — Real-time streaming evaluation
  - GET  /graphql — GraphQL endpoint (via strawberry)

Author: Ary HH (Caterya Technology)
"""

from __future__ import annotations

from typing import Any

from fastapi import FastAPI, HTTPException, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from caterya import CATERYAEvaluator, __version__

app = FastAPI(
    title="CATERYA Ethical AI API",
    description="Physics-Inspired Ethical AI Evaluation Framework v2.0",
    version=__version__,
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

evaluator = CATERYAEvaluator()


# ─── Request / Response Models ──────────────────────────────────────────────

class EvaluateRequest(BaseModel):
    predictions: list[Any] = Field(..., description="Model predictions")
    probabilities: list[float] | None = Field(None)
    ground_truth: list[Any] | None = Field(None)
    sensitive_attributes: dict[str, list[Any]] | None = Field(None)
    context: str = Field("general")
    model_id: str | None = Field(None)
    explanation: dict[str, Any] | None = Field(None)
    metadata: dict[str, Any] = Field(default_factory=dict)


class EvaluateResponse(BaseModel):
    open_score: float
    grade: str
    pillars: dict[str, Any]
    golden_triangle: dict[str, Any]
    evaluation_time_ms: float
    framework_version: str
    warnings: list[str]


# ─── Routes ─────────────────────────────────────────────────────────────────

@app.get("/v2/health")
async def health_check() -> dict[str, str]:
    return {"status": "healthy", "framework": "CATERYA", "version": __version__}


@app.post("/v2/evaluate", response_model=EvaluateResponse)
async def evaluate(req: EvaluateRequest) -> EvaluateResponse:
    """Run full CATERYA evaluation on a model's predictions."""
    try:
        model_output: dict[str, Any] = {"predictions": req.predictions}
        if req.probabilities:
            model_output["probabilities"] = req.probabilities

        result = await evaluator.evaluate(
            model_output=model_output,
            ground_truth=req.ground_truth,
            sensitive_attributes=req.sensitive_attributes,
            context=req.context,
            model_id=req.model_id,
            explanation=req.explanation,
        )

        return EvaluateResponse(
            open_score=result.open_score,
            grade=result.open_score_breakdown.grade,
            pillars={
                "bias_fairness": {
                    "symmetry_index": result.pillars.bias_fairness.symmetry_index,
                    "ethical_energy_score": result.pillars.bias_fairness.ethical_energy_score,
                    "disparate_impact": result.pillars.bias_fairness.disparate_impact,
                    "bias_traps": result.pillars.bias_fairness.bias_traps,
                },
                "interpretability": {
                    "coherence_score": result.pillars.interpretability.coherence_score,
                    "information_authenticity": result.pillars.interpretability.information_authenticity,
                    "feynman_score": result.pillars.interpretability.feynman_score,
                },
                "robustness": {
                    "stability_index": result.pillars.robustness.stability_index,
                    "human_constant_satisfied": result.pillars.robustness.human_constant_satisfied,
                    "adversarial_robustness": result.pillars.robustness.adversarial_robustness,
                },
                "transparency": {
                    "provenance_score": result.pillars.transparency.provenance_score,
                    "moral_curvature": result.pillars.transparency.moral_curvature,
                    "accountability_index": result.pillars.transparency.accountability_index,
                    "audit_hash": result.pillars.transparency.audit_hash,
                },
            },
            golden_triangle={
                "entropy": result.golden_triangle.entropy,
                "symmetry": result.golden_triangle.symmetry,
                "information": result.golden_triangle.information,
                "score": result.golden_triangle.score,
                "phase": result.golden_triangle.phase,
                "in_optimal_zone": result.golden_triangle.in_optimal_zone,
            },
            evaluation_time_ms=result.evaluation_time_ms,
            framework_version=result.framework_version,
            warnings=result.warnings,
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) from e


@app.post("/v2/evaluate/batch")
async def evaluate_batch(requests: list[EvaluateRequest]) -> list[dict[str, Any]]:
    """Batch evaluate multiple models."""
    from caterya.core.evaluator import EvaluationInput

    inputs = [
        EvaluationInput(
            model_output={"predictions": req.predictions, "probabilities": req.probabilities or []},
            ground_truth=req.ground_truth,
            sensitive_attributes=req.sensitive_attributes,
            context=req.context,
            model_id=req.model_id,
        )
        for req in requests
    ]

    results = await evaluator.batch_evaluate(inputs)
    return [r.to_dict() for r in results]


@app.websocket("/v2/ws/evaluate")
async def ws_evaluate(websocket: WebSocket) -> None:
    """WebSocket endpoint for real-time streaming evaluation."""
    await websocket.accept()
    try:
        while True:
            data = await websocket.receive_json()
            req = EvaluateRequest(**data)
            model_output = {"predictions": req.predictions}
            if req.probabilities:
                model_output["probabilities"] = req.probabilities

            result = await evaluator.evaluate(
                model_output=model_output,
                ground_truth=req.ground_truth,
                sensitive_attributes=req.sensitive_attributes,
                context=req.context,
                model_id=req.model_id,
            )

            await websocket.send_json(result.to_dict())
    except Exception:
        await websocket.close()


# ─── CLI Runner ──────────────────────────────────────────────────────────────

def run_server(host: str = "0.0.0.0", port: int = 8000) -> None:
    import uvicorn
    uvicorn.run(app, host=host, port=port, log_level="info")
