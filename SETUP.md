# CATERYA Framework v2.0 — Setup & Deployment Guide

## 1. Git Initialization & First Push

```bash
# First: create repo at https://github.com/CateryaTechnology/caterya-framework (manual via GitHub UI)

# Clone and configure
git clone https://github.com/CateryaTechnology/caterya-framework.git
cd caterya-framework

# Set author identity (REQUIRED)
git config user.name "Ary HH (Caterya Technology)"
git config user.email "cateryatechnology@proton.me"

# Verify
git config user.name   # → Ary HH (Caterya Technology)
git config user.email  # → cateryatechnology@proton.me

# Copy all framework files (after extracting ZIP)
# Then:
git add .
git commit -m "feat: CATERYA Framework v2.0 — Physics-Inspired Ethical AI Evaluation

- Four physics-inspired pillars (Bias/Fairness, Interpretability, Robustness, Transparency)
- Golden Triangle: Entropy × Symmetry × Information → CATERYA Open Score
- Quantum-ready: PennyLane + Qiskit native integration
- Blockchain provenance: Ethereum/Polygon + IPFS + ZK-proofs
- Agentic guardrails: LangGraph + CrewAI support
- FastAPI REST + WebSocket + GraphQL endpoints
- Regulatory compliance: EU AI Act, NIST AI RMF, ISO 42001, Indonesia AI Ethics 2026
- Full CI/CD: GitHub Actions → PyPI + Docker Hub
- Streamlit dashboard, CLI, plugin system

Author: Ary HH (Caterya Technology) <cateryatechnology@proton.me>"

git push origin main

# Tag the release
git tag -a v2.0.0 -m "CATERYA Framework v2.0.0 — Initial release"
git push origin v2.0.0
```

## 2. Local Development Setup

```bash
# Install core + dev
pip install -e ".[dev]"

# Install all extras
pip install -e ".[all]"

# Run tests
pytest tests/ -v

# Run linting
ruff check src/ tests/

# Type checking
mypy src/caterya/ --ignore-missing-imports

# Pre-commit hooks
pre-commit install
```

## 3. Run Demo

```python
import asyncio
from caterya import CATERYAEvaluator

async def demo():
    evaluator = CATERYAEvaluator()
    
    result = await evaluator.evaluate(
        model_output={
            "predictions": [0, 1, 1, 0, 1, 0],
            "probabilities": [0.2, 0.8, 0.9, 0.1, 0.75, 0.25]
        },
        ground_truth=[0, 1, 0, 0, 1, 0],
        sensitive_attributes={"gender": ["M", "F", "F", "M", "F", "M"]},
        context="loan_approval",
        model_id="credit-scoring-v1",
        explanation={
            "shap_values": [[-0.3, 0.2, 0.1], [0.5, -0.1, 0.3],
                            [0.4, 0.1, -0.2], [-0.2, -0.3, 0.1],
                            [0.6, -0.2, 0.1], [-0.4, 0.2, -0.1]],
            "top_features": ["income", "credit_history", "age"],
            "plain_language_summary": "Loan approved primarily based on income and credit history.",
        },
        metadata={
            "training_dataset": "LendingClub 2023",
            "model_version": "1.0.0",
            "training_date": "2024-01-15",
            "responsible_team": "ML Ethics Team",
            "contact_email": "ml-ethics@company.com",
        }
    )
    
    print(result.summary())

asyncio.run(demo())
```

## 4. CLI Usage

```bash
# Basic evaluation
caterya evaluate \
  --predictions "0,1,1,0,1,0" \
  --probabilities "0.2,0.8,0.9,0.1,0.75,0.25" \
  --ground-truth "0,1,0,0,1,0" \
  --sensitive '{"gender": ["M","F","F","M","F","M"]}' \
  --context loan_approval \
  --model-id credit-scoring-v1

# JSON output
caterya evaluate --predictions "0,1,1,0" --json

# Start API server
caterya serve --port 8000
```

## 5. Run API Server

```bash
# Development
uvicorn caterya.api:app --reload --port 8000

# Production (with Docker)
docker-compose up -d

# Test API
curl -X POST http://localhost:8000/v2/evaluate \
  -H "Content-Type: application/json" \
  -d '{
    "predictions": [0, 1, 1, 0],
    "probabilities": [0.2, 0.8, 0.9, 0.1],
    "ground_truth": [0, 1, 0, 0],
    "sensitive_attributes": {"gender": ["M", "F", "F", "M"]},
    "context": "loan_approval"
  }'
```

## 6. Run Streamlit Dashboard

```bash
pip install "caterya[viz]"
streamlit run examples/streamlit/dashboard.py
# Open: http://localhost:8501
```

## 7. Quantum Mode

```bash
pip install "caterya[quantum]"
```

```python
from caterya.quantum import QuantumFairnessEvaluator

qeval = QuantumFairnessEvaluator(backend="pennylane", n_qubits=4)
result = asyncio.run(qeval.quantum_symmetry_index(
    predictions=[0, 1, 1, 0, 1],
    sensitive_attributes={"gender": ["M", "F", "F", "M", "F"]}
))
print(f"Quantum Symmetry Index: {result.quantum_symmetry_index:.4f}")
```

## 8. Blockchain Provenance

```bash
pip install "caterya[blockchain]"

# Deploy CateryaRegistry.sol to Polygon Mumbai testnet first:
# npx hardhat run contracts/deploy.js --network mumbai

# Configure and use:
```

```python
from caterya.blockchain import ProvenanceChain

chain = ProvenanceChain(
    network="polygon-mumbai",
    contract_address="0xYOUR_CONTRACT_ADDRESS",
    private_key="0xYOUR_PRIVATE_KEY",   # use env var in production!
    ipfs_host="localhost",
    ipfs_port=5001,
)

# After evaluation:
record = asyncio.run(chain.publish_audit(result))
print(f"TX Hash: {record.tx_hash}")
print(f"IPFS CID: {record.ipfs_cid}")
```

## 9. Publish to PyPI

```bash
pip install build twine

python -m build
twine upload dist/*
```

Or let CI/CD handle it: push a `v2.x.x` tag to trigger the `publish-pypi` GitHub Action.

## 10. Compliance Check

```python
from caterya.utils.compliance import ComplianceChecker

checker = ComplianceChecker()
report = asyncio.run(checker.check_all(
    result,
    regulations=["EU_AI_ACT", "NIST_AI_RMF", "ISO_42001", "ID_AI_ETHICS_2026"]
))
print(report.summary())
```

## Environment Variables

```bash
# Optional configuration
CATERYA_ENV=production           # development | production
REDIS_URL=redis://localhost:6379 # for caching
OTLP_ENDPOINT=http://otel:4317   # OpenTelemetry collector
BLOCKCHAIN_NETWORK=polygon-mumbai
INFURA_KEY=your_infura_key
PRIVATE_KEY=your_private_key     # NEVER commit this!
```
