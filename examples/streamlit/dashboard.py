"""
CATERYA Streamlit Dashboard v2.0
Author: Ary HH (Caterya Technology) | cateryatechnology@proton.me
"""

import asyncio
import json
import sys
import os

# Tambahkan src ke path agar caterya bisa ditemukan di Streamlit Cloud
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'src'))

import streamlit as st

st.set_page_config(
    page_title="CATERYA Ethics Dashboard",
    page_icon="⚖️",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
    .score-badge {
        display: inline-block; padding: 0.4rem 1.2rem;
        border-radius: 999px; font-size: 1.5rem; font-weight: 700; color: white;
    }
    .badge-s { background: #16a34a; } .badge-a { background: #2563eb; }
    .badge-b { background: #d97706; } .badge-c { background: #ea580c; }
    .badge-d { background: #dc2626; } .badge-f { background: #7f1d1d; }
</style>
""", unsafe_allow_html=True)


def run_async(coro):
    try:
        return asyncio.run(coro)
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        return loop.run_until_complete(coro)


with st.sidebar:
    st.markdown("## 🌌 CATERYA v2.0")
    st.markdown("*Physics-Inspired Ethical AI*")
    st.divider()
    context = st.selectbox(
        "Deployment Context",
        ["general", "loan_approval", "hiring", "healthcare", "criminal_justice", "insurance"],
    )
    min_threshold = st.slider("Min Acceptable COS", 0.0, 1.0, 0.70, 0.01)
    st.divider()
    st.markdown("[GitHub](https://github.com/CateryaTechnology/caterya-framework)")
    st.markdown("**Ary HH (Caterya Tech)**")


st.markdown("# 🌌 CATERYA Ethics Dashboard v2.0")
st.markdown("*Physics-Inspired · Quantum-Ready · Blockchain-Verified Ethical AI Evaluation*")
st.divider()

tab1, tab2, tab3, tab4 = st.tabs(["📊 Evaluate", "🗺️ Fairness Landscape", "📋 Compliance", "📖 About"])

with tab1:
    st.markdown("### Input Model Predictions")
    col1, col2 = st.columns(2)
    with col1:
        predictions_input = st.text_area("Predictions (comma-separated)", value="0, 1, 1, 0, 1, 0, 1, 1", height=80)
        probabilities_input = st.text_area("Probabilities (optional)", value="0.2, 0.8, 0.9, 0.1, 0.75, 0.25, 0.85, 0.95", height=80)
    with col2:
        ground_truth_input = st.text_area("Ground Truth (optional)", value="0, 1, 0, 0, 1, 0, 1, 1", height=80)
        sensitive_input = st.text_area("Sensitive Attributes (JSON)", value='{"gender": ["M", "F", "F", "M", "F", "M", "M", "F"]}', height=80)
    model_id = st.text_input("Model ID (optional)", placeholder="my-model-v1")

    if st.button("⚡ Run CATERYA Evaluation", type="primary", use_container_width=True):
        with st.spinner("Evaluating across all four ethical pillars..."):
            try:
                from caterya import CATERYAEvaluator
                preds = [int(x.strip()) for x in predictions_input.split(",")]
                probs = [float(x.strip()) for x in probabilities_input.split(",")]
                gt = [int(x.strip()) for x in ground_truth_input.split(",")]
                sens = json.loads(sensitive_input)
                evaluator = CATERYAEvaluator()
                result = run_async(evaluator.evaluate(
                    model_output={"predictions": preds, "probabilities": probs},
                    ground_truth=gt, sensitive_attributes=sens,
                    context=context, model_id=model_id or None,
                ))
                st.session_state["last_result"] = result
                st.success("✅ Evaluation complete!")
            except Exception as e:
                st.error(f"Evaluation failed: {e}")
                st.exception(e)

    if "last_result" in st.session_state:
        result = st.session_state["last_result"]
        grade = result.open_score_breakdown.grade
        st.markdown(
            f'<div style="text-align:center;margin:1rem 0;">'
            f'<span class="score-badge badge-{grade.lower()}">COS: {result.open_score:.3f} — Grade {grade}</span>'
            f'</div>', unsafe_allow_html=True,
        )

        st.markdown("### 🏛️ Pillar Scores")
        cols = st.columns(4)
        for col, (name, score) in zip(cols, [
            ("⚡ Bias & Fairness",  result.pillars.bias_fairness.ethical_energy_score),
            ("🔍 Interpretability", result.pillars.interpretability.coherence_score),
            ("🛡️ Robustness",       result.pillars.robustness.stability_index),
            ("🔗 Transparency",     result.pillars.transparency.provenance_score),
        ]):
            col.metric(name, f"{score:.3f}")
            col.progress(score)

        st.markdown("### 🔺 Golden Triangle")
        gt = result.golden_triangle
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Entropy", f"{gt.entropy:.3f}")
        c2.metric("Symmetry", f"{gt.symmetry:.3f}")
        c3.metric("Information", f"{gt.information:.3f}")
        c4.metric("Triangle Score", f"{gt.score:.3f}")
        st.info(f"**Phase:** {gt.phase.upper()} | **Optimal Zone:** {'✓' if gt.in_optimal_zone else '✗'}")

        if result.pillars.bias_fairness.bias_traps:
            st.warning(f"⚠️ **Bias Traps:** {', '.join(result.pillars.bias_fairness.bias_traps)}")
        if not result.pillars.robustness.human_constant_satisfied:
            st.error(f"🚨 Human Constant NOT satisfied (Stability: {result.pillars.robustness.stability_index:.3f})")

        st.download_button(
            "📥 Download Report (JSON)",
            data=json.dumps(result.to_dict(), indent=2),
            file_name=f"caterya_report_{model_id or 'model'}.json",
            mime="application/json",
        )

with tab2:
    st.markdown("### 🗺️ Fairness Energy Landscape (3D)")
    if "last_result" in st.session_state:
        result = st.session_state["last_result"]
        try:
            from caterya.pillars.bias_fairness.visualizer import plot_fairness_energy_map
            fig = plot_fairness_energy_map(
                symmetry_index=result.pillars.bias_fairness.symmetry_index,
                ethical_energy_score=result.pillars.bias_fairness.ethical_energy_score,
                group_metrics=result.pillars.bias_fairness.group_metrics,
            )
            st.plotly_chart(fig, use_container_width=True)
        except Exception as e:
            st.error(f"Visualization error: {e}")
    else:
        st.info("Run an evaluation first to see the Fairness Energy Landscape.")

with tab3:
    st.markdown("### 🏛️ Regulatory Compliance")
    if "last_result" in st.session_state:
        result = st.session_state["last_result"]
        selected_regs = st.multiselect(
            "Select Regulations",
            ["EU_AI_ACT", "NIST_AI_RMF", "ISO_42001", "ID_AI_ETHICS_2026"],
            default=["EU_AI_ACT", "NIST_AI_RMF", "ISO_42001", "ID_AI_ETHICS_2026"],
        )
        if st.button("Check Compliance", type="secondary"):
            from caterya.utils.compliance import ComplianceChecker
            checker = ComplianceChecker()
            report = run_async(checker.check_all(result, regulations=selected_regs))
            for check in report.checks:
                with st.expander(
                    f"{'✓' if check.compliant else '✗'} {check.regulation} — {check.score:.2f}",
                    expanded=not check.compliant,
                ):
                    for gap in check.gaps:
                        st.markdown(f"- ⚠️ {gap}")
                    for rec in check.recommendations:
                        st.markdown(f"- 💡 {rec}")
    else:
        st.info("Run an evaluation first.")

with tab4:
    st.markdown("""
    ## 🌌 About CATERYA Framework v2.0

    **CATERYA** = **C**omprehensive **A**I **T**ransparency, **E**thics, **R**obustness, and **Y**ielding **A**ccountability

    ### The Four Pillars
    | Pillar | Physics Metaphor | Key Metric |
    |---|---|---|
    | Bias & Fairness | Energy Landscape | Symmetry Index |
    | Interpretability | Information Principle | Feynman Test |
    | Robustness | Stability Principle | Human Constant |
    | Transparency | Entanglement Principle | Provenance Score |

    ### Golden Triangle
    **Entropy × Symmetry × Information → CATERYA Open Score (0.0–1.0)**

    | Grade | Score |
    |---|---|
    | S | ≥ 0.90 |
    | A | ≥ 0.80 |
    | B | ≥ 0.70 |
    | C | ≥ 0.60 |
    | D | ≥ 0.50 |
    | F | < 0.50 |

    ---
    **Author:** Ary HH (Caterya Technology) | cateryatechnology@proton.me

    **License:** Apache 2.0 + Patent Grant | Made with ❤️ in Indonesia 🇮🇩
    """)
