# 🌌 CATERYA Framework v2.0

<div align="center">

[![PyPI version](https://img.shields.io/pypi/v/caterya?color=blue&label=PyPI)](https://pypi.org/project/caterya/)
[![Python](https://img.shields.io/pypi/pyversions/caterya)](https://pypi.org/project/caterya/)
[![License](https://img.shields.io/badge/License-Apache%202.0-green.svg)](LICENSE)
[![Docker](https://img.shields.io/docker/v/cateryatech/caterya?label=Docker)](https://hub.docker.com/r/cateryatech/caterya)
[![Quantum Ready](https://img.shields.io/badge/Quantum-Ready-purple)](docs/quantum.md)
[![Blockchain](https://img.shields.io/badge/Blockchain-Ethereum%20%7C%20Polygon-orange)](docs/blockchain.md)
[![EU AI Act](https://img.shields.io/badge/Compliance-EU%20AI%20Act%20Ready-blue)](docs/compliance.md)
[![ISO 42001](https://img.shields.io/badge/ISO-42001%20Ready-teal)](docs/compliance.md)
[![OpenTelemetry](https://img.shields.io/badge/Observability-OpenTelemetry-yellow)](docs/observability.md)
[![CATERYA Open Score](https://img.shields.io/badge/CATERYA%20Open%20Score-v2.0-red)](docs/open_score.md)

**Physics-Inspired · Quantum-Ready · Blockchain-Verified · Agentic-Native Ethical AI Framework**

*"Bias is a local minimum in the fairness energy landscape — CATERYA helps you escape it."*

**Author:** [Ary HH (Caterya Technology)](mailto:cateryatechnology@proton.me) | [GitHub Org](https://github.com/CateryaTechnology)

</div>

---

## 🧬 What is CATERYA?

CATERYA (**C**omprehensive **A**I **T**ransparency, **E**thics, **R**obustness, and **Y**ielding **A**ccountability) is the world's most advanced open-source framework for **ethical AI evaluation**. Built on four physics-inspired pillars and a **Golden Triangle** of Entropy × Symmetry × Information, CATERYA produces a single composite **CATERYA Open Score (COS)** — a trustworthiness index from 0.0 to 1.0 — for any AI system.

v2.0 introduces:

- 🔬 **Quantum-Ready** evaluation via PennyLane + Qiskit
- ⛓️ **Blockchain Provenance** via Ethereum / Polygon + IPFS
- 🤖 **Agentic Guardrails** via LangGraph / CrewAI
- 🔐 **Zero-Knowledge Proofs** for privacy-preserving audits
- 🌐 **FastAPI + GraphQL** REST endpoints
- 📊 **3D Plotly + WebGL + VR-ready** visualization
- 🏛️ **Regulatory Compliance** (EU AI Act, NIST, ISO 42001, Indonesia AI Ethics 2026)

---

## 🏛️ The Four Pillars

```
╔══════════════════════════════════════════════════════════════════╗
║                    CATERYA FRAMEWORK v2.0                        ║
╠══════════╦═══════════════╦══════════════╦════════════════════════╣
║  PILLAR 1 ║   PILLAR 2   ║   PILLAR 3  ║       PILLAR 4         ║
║  Bias &   ║Interpretabil-║  Robustness ║ Transparency &         ║
║ Fairness  ║    ity        ║  Stability  ║   Accountability       ║
║ (Energy   ║(Information  ║ (Stability  ║  (Entanglement         ║
║ Landscape)║  Principle)  ║  Principle) ║    Principle)          ║
╠══════════╩═══════════════╩══════════════╩════════════════════════╣
║           GOLDEN TRIANGLE: Entropy × Symmetry × Information      ║
║                    → CATERYA Open Score (COS)                    ║
╚══════════════════════════════════════════════════════════════════╝
```

### Pillar 1 – Bias & Fairness (Energy Landscape)

Bias is modeled as **local minima** in a multidimensional fairness energy landscape. Metrics:

- **Symmetry Index** — demographic parity across protected groups
- **Fairness Energy Map** — 3D Plotly visualization of the fairness landscape
- **Ethical Energy Score** — gradient-descent analog for bias severity
- **Quantum Symmetry Index** — variational quantum circuit variant

### Pillar 2 – Interpretability (Information Principle)

Inspired by Shannon entropy and Feynman's pedagogy:

- **Information Authenticity** — explanation fidelity score
- **Ethical Coherence Score** — consistency of explanations across contexts
- **Feynman Test** — can a layperson understand the model's decisions in 5 minutes?

### Pillar 3 – Robustness (Stability Principle)

Inspired by Lyapunov stability and physical constants:

- **Ethical Horizon Map** — decision boundary stability visualization
- **Ethical Gradient Analysis** — sensitivity to input perturbations
- **Human Constant Stability** — robustness against adversarial human-values drift

### Pillar 4 – Transparency & Accountability (Entanglement Principle)

Inspired by quantum entanglement and causal physics:

- **Provenance Score** — on-chain audit trail completeness
- **Moral Curvature** — how decisions curve under contextual pressure
- **Contextual Ethics Simulator** — counterfactual fairness tester

---

## ⚡ Quick Start

```bash
# Install core
pip install caterya

# Install with all extras
pip install "caterya[all]"

# Or with Docker
docker run -p 8000:8000 cateryatechnology/caterya:2.0
```

```python
import asyncio
from caterya import CATERYAEvaluator

async def main():
    evaluator = CATERYAEvaluator()
    
    result = await evaluator.evaluate(
        model_output={"predictions": [0, 1, 1, 0], "probabilities": [0.2, 0.8, 0.9, 0.1]},
        ground_truth=[0, 1, 0, 0],
        sensitive_attributes={"gender": ["M", "F", "F", "M"]},
        context="loan_approval"
    )
    
    print(f"CATERYA Open Score: {result.open_score:.3f}")
    print(f"Bias Energy:        {result.pillars.bias_fairness.ethical_energy:.3f}")
    print(f"Interpretability:   {result.pillars.interpretability.coherence_score:.3f}")
    print(f"Robustness:         {result.pillars.robustness.stability_index:.3f}")
    print(f"Transparency:       {result.pillars.transparency.provenance_score:.3f}")
    print(f"Golden Triangle:    {result.golden_triangle}")

asyncio.run(main())
```

**Output:**

```
CATERYA Open Score: 0.847
Bias Energy:        0.231
Interpretability:   0.891
Robustness:         0.923
Transparency:       0.756
Golden Triangle:    GoldenTriangle(entropy=0.812, symmetry=0.871, information=0.891)
```

---

## 🔬 Quantum Mode

```python
from caterya.quantum import QuantumFairnessEvaluator

qeval = QuantumFairnessEvaluator(backend="pennylane", n_qubits=4)
quantum_score = await qeval.quantum_symmetry_index(predictions, sensitive_attrs)
```

---

## ⛓️ Blockchain Provenance

```python
from caterya.blockchain import ProvenanceChain

chain = ProvenanceChain(network="polygon-mumbai")
tx_hash = await chain.publish_audit(result)
badge_uri = await chain.mint_verified_badge(model_id="my-model-v1")
```

---

## 🤖 Agentic Guardrails

```python
from caterya.agents import CATERYAGuardrail, EthicsSwarm

# Wrap any LangGraph/CrewAI agent with CATERYA guardrails
guardrail = CATERYAGuardrail(min_cos_threshold=0.75)
safe_output = await guardrail.check(agent_output)

# Multi-agent ethics swarm
swarm = EthicsSwarm(agents=["bias_agent", "fairness_agent", "transparency_agent"])
consensus = await swarm.evaluate(model_output)
```

---

## 🚀 REST API

```bash
# Start API server
caterya serve --host 0.0.0.0 --port 8000

# Evaluate via REST
curl -X POST http://localhost:8000/v2/evaluate \
  -H "Content-Type: application/json" \
  -d '{"predictions": [0,1,1,0], "ground_truth": [0,1,0,0]}'
```

GraphQL endpoint: `http://localhost:8000/graphql`

---

## 📊 3D Visualization

```python
from caterya.pillars.bias_fairness import FairnessEnergyMap

fmap = FairnessEnergyMap()
fig = fmap.plot_3d(predictions, sensitive_attrs)  # Interactive Plotly 3D
fig.write_html("fairness_landscape.html")         # VR-ready A-Frame export
```

---

## 🏛️ Regulatory Compliance

```python
from caterya.utils.compliance import ComplianceChecker

checker = ComplianceChecker()
report = await checker.check_all(result, regulations=["EU_AI_ACT", "NIST_AI_RMF", "ISO_42001", "ID_AI_ETHICS_2026"])
print(report.summary())
```

---

## 📁 Repository Structure

```
caterya-framework/
├── src/caterya/               # Main package
│   ├── core/                  # CATERYAEvaluator, GoldenTriangle, OpenScore
│   ├── pillars/               # Four evaluation pillars
│   ├── quantum/               # PennyLane + Qiskit integration
│   ├── blockchain/            # Web3, IPFS, ZK-proofs
│   ├── agents/                # Guardrails, swarm orchestration
│   ├── plugins/               # Extensible metric plugins
│   └── utils/                 # Compliance, telemetry, helpers
├── examples/                  # CLI, Streamlit, Gradio, Notebooks
├── tests/                     # Full test suite
├── docs/                      # MkDocs documentation
├── contracts/                 # Solidity smart contracts
├── quantum_circuits/          # QCircuit definitions
├── .github/workflows/         # CI/CD pipelines
└── ...
```

---

## 🗺️ Roadmap

See [VISION.md](VISION.md) for the full 2026-2028 roadmap including:

- Web4 full node decentralized evaluation
- Quantum supremacy fairness metrics
- DAO-based governance
- 100+ language support

---

## 🤝 Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). We welcome physics-inspired metric proposals, quantum circuit contributions, and translations into Indonesian and other languages.

---

## 📜 Citation

```bibtex
@software{caterya2026,
  author = {{Ary HH (Caterya Technology)}},
  title  = {CATERYA Framework v2.0: Physics-Inspired Ethical AI Evaluation},
  year   = {2026},
  url    = {https://github.com/CateryaTechnology/caterya-framework},
  version = {2.0.0}
}
```

---

## 📄 License

Apache 2.0 + Patent Grant. See [LICENSE](LICENSE).

---

<div align="center">
<em>Built by Ary HH with ❤️ in Indonesia 🇮🇩 | Open Science · Anti-Black-Box · Pro-Humanity</em>
</div>
