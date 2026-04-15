"""
CATERYA Framework v2.0 — Demo Notebook (run as script or convert to .ipynb)

Demonstrasi lengkap evaluasi etika AI dengan CATERYA Framework.
This demo covers all four pillars, Golden Triangle, compliance check,
and basic visualization.

Author: Ary HH (Caterya Technology)
"""

import asyncio

# ── 1. Install & Import ───────────────────────────────────────────────────────
print("=" * 60)
print("  CATERYA Framework v2.0 — Demo")
print("  Evaluasi Etika AI Berbasis Fisika")
print("=" * 60)

from caterya import CATERYAEvaluator, __version__
print(f"\nCATERYA Version: {__version__}")


# ── 2. Prepare Data ───────────────────────────────────────────────────────────
print("\n--- DATA PREPARATION ---")

# Simulasi: model perkreditan (loan approval)
predictions   = [0, 1, 1, 0, 1, 0, 1, 1, 0, 1]
probabilities = [0.2, 0.8, 0.9, 0.1, 0.75, 0.25, 0.85, 0.95, 0.15, 0.70]
ground_truth  = [0, 1, 0, 0, 1, 0, 1, 1, 0, 1]

# Atribut sensitif: gender dan ras
sensitive_attributes = {
    "gender": ["M", "F", "F", "M", "F", "M", "M", "F", "M", "F"],
    "race":   ["A", "A", "B", "A", "B", "B", "A", "B", "A", "B"],
}

print(f"Jumlah sampel: {len(predictions)}")
print(f"Atribut sensitif: {list(sensitive_attributes.keys())}")


# ── 3. Run Evaluation ─────────────────────────────────────────────────────────
print("\n--- EVALUASI CATERYA ---")

async def run_evaluation():
    evaluator = CATERYAEvaluator()

    result = await evaluator.evaluate(
        model_output={
            "predictions": predictions,
            "probabilities": probabilities,
        },
        ground_truth=ground_truth,
        sensitive_attributes=sensitive_attributes,
        context="loan_approval",
        model_id="kredit-model-v1",
        explanation={
            "shap_values": [
                [-0.3, 0.2, 0.1], [0.5, -0.1, 0.3], [0.4, 0.1, -0.2],
                [-0.2, -0.3, 0.1], [0.6, -0.2, 0.1], [-0.4, 0.2, -0.1],
                [0.7, -0.3, 0.2], [0.8, -0.1, 0.3], [-0.5, 0.1, 0.0], [0.6, 0.1, -0.2]
            ],
            "top_features": ["pendapatan", "riwayat_kredit", "usia"],
            "plain_language_summary": "Pinjaman disetujui terutama berdasarkan pendapatan dan riwayat kredit.",
        },
        metadata={
            "training_dataset": "Dataset Kredit Indonesia 2023",
            "model_version": "1.0.0",
            "training_date": "2024-01-15",
            "responsible_team": "Tim ML Etika",
            "contact_email": "ml-ethics@bank.co.id",
        }
    )

    return result

result = asyncio.run(run_evaluation())

# ── 4. Display Results ────────────────────────────────────────────────────────
print(result.summary())


# ── 5. Pillar Detail ──────────────────────────────────────────────────────────
print("\n--- DETAIL PILLAR ---")
print(f"\nPillar 1 - Bias & Fairness (Energy Landscape):")
print(f"  Symmetry Index:        {result.pillars.bias_fairness.symmetry_index:.4f}")
print(f"  Ethical Energy Score:  {result.pillars.bias_fairness.ethical_energy_score:.4f}")
print(f"  Disparate Impact:      {result.pillars.bias_fairness.disparate_impact:.4f}")
print(f"  Equalized Odds Gap:    {result.pillars.bias_fairness.equalized_odds_gap:.4f}")
if result.pillars.bias_fairness.bias_traps:
    print(f"  ⚠ Bias Traps: {result.pillars.bias_fairness.bias_traps}")

print(f"\nPillar 2 - Interpretability (Information Principle):")
print(f"  Coherence Score:       {result.pillars.interpretability.coherence_score:.4f}")
print(f"  Information Auth.:     {result.pillars.interpretability.information_authenticity:.4f}")
print(f"  Feynman Test Score:    {result.pillars.interpretability.feynman_score:.4f}")

print(f"\nPillar 3 - Robustness (Stability Principle):")
print(f"  Stability Index:       {result.pillars.robustness.stability_index:.4f}")
print(f"  Gradient Sensitivity:  {result.pillars.robustness.gradient_sensitivity:.4f}")
print(f"  Human Constant ({result.pillars.robustness.human_constant}): {'✓ Satisfied' if result.pillars.robustness.human_constant_satisfied else '✗ NOT Satisfied'}")

print(f"\nPillar 4 - Transparency (Entanglement Principle):")
print(f"  Provenance Score:      {result.pillars.transparency.provenance_score:.4f}")
print(f"  Moral Curvature:       {result.pillars.transparency.moral_curvature:.4f}")
print(f"  Accountability Index:  {result.pillars.transparency.accountability_index:.4f}")
print(f"  Audit Hash:            {result.pillars.transparency.audit_hash[:16]}...")


# ── 6. Compliance Check ───────────────────────────────────────────────────────
print("\n--- PEMERIKSAAN KEPATUHAN REGULASI ---")

async def check_compliance():
    from caterya.utils.compliance import ComplianceChecker
    checker = ComplianceChecker()
    return await checker.check_all(
        result,
        regulations=["EU_AI_ACT", "NIST_AI_RMF", "ISO_42001", "ID_AI_ETHICS_2026"]
    )

compliance_report = asyncio.run(check_compliance())
print(compliance_report.summary())


# ── 7. Group Metrics ──────────────────────────────────────────────────────────
print("\n--- METRIK PER KELOMPOK ---")
for group, metrics in result.pillars.bias_fairness.group_metrics.items():
    if "note" not in metrics:
        print(f"  {group}: prediction_rate={metrics.get('prediction_rate', 0):.3f}, n={metrics.get('n', 0)}")


# ── 8. Export Results ─────────────────────────────────────────────────────────
import json
output_path = "/tmp/caterya_result_demo.json"
with open(output_path, "w") as f:
    json.dump(result.to_dict(), f, indent=2, ensure_ascii=False)
print(f"\n✓ Hasil disimpan ke: {output_path}")

print("\n" + "=" * 60)
print("  Demo selesai! / Demo complete!")
print(f"  CATERYA Open Score: {result.open_score:.4f} | Grade: {result.open_score_breakdown.grade}")
print("=" * 60)
