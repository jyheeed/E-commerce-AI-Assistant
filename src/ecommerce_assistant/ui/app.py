"""Five-page local demonstration with actual evidence and explicit evaluation gaps."""

import asyncio
import json
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from ecommerce_assistant.agents.runtime import AgentRuntime
from ecommerce_assistant.config import Settings
from ecommerce_assistant.ingestion.registry import read_active_chunks
from ecommerce_assistant.retrieval.dense import citation_for
from ecommerce_assistant.ui.data import ANALYSES, load_analytics

PAGES = [
    "AI Assistant",
    "Business Analytics",
    "Document Explorer",
    "Agent Monitoring",
    "Evaluation Dashboard",
]


def _table(proof) -> pd.DataFrame:
    return pd.DataFrame(proof.rows, columns=proof.columns)


def render_answer(answer) -> None:
    """Display only public answer, proof, statuses and bounded technical events."""
    if answer.synthetic_notice:
        st.info(answer.synthetic_notice)
    if answer.status == "error":
        st.error(answer.text)
    elif answer.status in {"clarification", "insufficient_context"}:
        st.warning(answer.text)
    else:
        st.markdown(answer.text)
    if answer.sql:
        st.caption("Preuve SQL • Olist historique • montants *_cents en centavos BRL")
        st.dataframe(_table(answer.sql), use_container_width=True, hide_index=True)
        if answer.sql.truncated:
            st.warning("Résultats tronqués au plafond de lignes annoncé.")
        with st.expander("SQL exécuté et provenance"):
            st.code(answer.sql.sql, language="sql")
            st.json({"database_id": answer.sql.database_id, "units": answer.sql.units})
    if answer.documentary:
        for citation in answer.documentary.citations:
            with st.expander(citation.display_reference):
                st.write(citation.quote)
                st.caption("DemoShop • politique fictive de démonstration")
    st.caption(f"{answer.route} · {answer.mode} · {answer.elapsed_ms:.0f} ms")


def assistant_page(settings: Settings, live: bool, method: str) -> None:
    st.subheader("Vos données. Des réponses vérifiables.")
    st.write(
        "Interrogez l'historique Olist et les politiques fictives "
        "DemoShop, en français ou en anglais."
    )
    st.session_state.setdefault("messages", [])
    examples = [
        "Quel est le délai de retour d'un produit ?",
        "Quelles sont les cinq catégories les plus vendues en 2018 ?",
        "Combien de commandes sont en retard et que prévoit la politique DemoShop ?",
    ]
    with st.expander("Exemples de questions"):
        for sample in examples:
            st.code(sample, language=None)
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            if message.get("answer") is not None:
                render_answer(message["answer"])
            else:
                st.markdown(message["content"])
    question = st.chat_input("Posez votre question / Ask a question")
    if question:
        history = [
            {"role": m["role"], "content": m["content"]} for m in st.session_state.messages[-8:]
        ]
        st.session_state.messages.append({"role": "user", "content": question})
        with st.chat_message("user"):
            st.write(question)
        with st.chat_message("assistant"), st.spinner("LangGraph → MCP → preuves vérifiées…"):
            answer = asyncio.run(
                AgentRuntime(settings, live=live, method=method).answer(question, history)
            )
            st.session_state.last_answer = answer
            render_answer(answer)
        st.session_state.messages.append(
            {"role": "assistant", "content": answer.text, "answer": answer}
        )


def analytics_page(settings: Settings) -> None:
    st.subheader("Business Analytics")
    st.caption("Agrégats réels Olist • aucun indicateur de démonstration inventé")
    left, right = st.columns([2, 1])
    name = left.selectbox("Analyse", list(ANALYSES))
    year = right.selectbox(
        "Année (analyses ventes/catégories/géographie)", ["Toutes", "2016", "2017", "2018"]
    )
    try:
        result = load_analytics(settings, name, "" if year == "Toutes" else year)
        frame = pd.DataFrame(result["rows"], columns=result["columns"])
        if frame.empty:
            st.info("Aucun résultat pour ces filtres.")
            return
        metrics = [c for c in frame.columns if pd.api.types.is_numeric_dtype(frame[c])]
        top = st.columns(min(3, len(metrics))) if metrics else []
        for col, field in zip(top, metrics[:3], strict=False):
            value = (
                frame[field].sum()
                if not any(w in field for w in ("average", "avg"))
                else (frame[field].mean())
            )
            col.metric(field, f"{value:,.2f}" if isinstance(value, float) else f"{value:,}")
        if len(frame) > 1 and metrics:
            x = next((c for c in frame.columns if c not in metrics), frame.columns[0])
            numeric = next((c for c in metrics if c != x), metrics[0])
            figure = (
                px.line(frame, x=x, y=numeric, markers=True)
                if x in {"month", "year"}
                else (px.bar(frame, x=x, y=numeric))
            )
            figure.update_layout(
                template="plotly_white",
                margin=dict(l=10, r=10, t=20, b=10),
                colorway=["#129b86", "#244f85"],
            )
            st.plotly_chart(figure, use_container_width=True)
        if result["truncated"]:
            st.warning(
                "Tableau tronqué : les totaux affichés couvrent seulement les lignes reçues."
            )
        st.dataframe(frame, use_container_width=True, hide_index=True)
        with st.expander("Requête SQL et unités"):
            st.code(result["sql"], language="sql")
            st.json(result["units"])
    except Exception:
        st.error("Analyse indisponible : vérifiez SQLite et le serveur MCP local.")


def documents_page(settings: Settings) -> None:
    st.subheader("Document Explorer")
    st.info(
        "DemoShop est une entreprise fictive. Ces politiques ne sont "
        "pas des règles officielles Olist."
    )
    try:
        chunks = read_active_chunks(settings.policies_registry)
    except Exception:
        st.warning("Registre documentaire indisponible.")
        return
    documents = {c.metadata.document_id for c in chunks}
    a, b = st.columns(2)
    a.metric("Documents actifs", len(documents))
    b.metric("Passages actifs", len(chunks))
    categories = ["Toutes"] + sorted({c.metadata.category for c in chunks})
    category = st.selectbox("Catégorie", categories)
    for document in sorted(documents):
        selected = [
            c
            for c in chunks
            if c.metadata.document_id == document
            and (category == "Toutes" or c.metadata.category == category)
        ]
        if not selected:
            continue
        with st.expander(f"{selected[0].metadata.document_name} · v{selected[0].metadata.version}"):
            for chunk in selected:
                st.caption(citation_for(chunk))
                st.write(chunk.text)
            st.json(selected[0].metadata.model_dump(mode="json"))
    st.caption(
        "Backend : local persistant de démonstration"
        if settings.qdrant_local_path
        else "Backend : Qdrant Server"
    )
    if st.button("Vérifier les alias de l'index"):
        try:
            from ecommerce_assistant.services import qdrant_client

            client = qdrant_client(settings)
            try:
                st.json(client.get_aliases().model_dump())
            finally:
                client.close()
        except Exception:
            st.warning("Index indisponible ; aucun état de validation réel n'est déduit.")


def monitoring_page() -> None:
    st.subheader("Agent Monitoring")
    answer = st.session_state.get("last_answer")
    if answer is None:
        st.info("Posez une question pour voir une trace réelle de cette session.")
        return
    a, b, c = st.columns(3)
    a.metric("Route", answer.route)
    b.metric("Statut", answer.status)
    c.metric("Latence", f"{answer.elapsed_ms:.0f} ms")
    method = answer.documentary.retrieval_method if answer.documentary else "sans recherche"
    st.caption(f"Recherche : {method}")
    st.dataframe(pd.DataFrame(answer.tools), hide_index=True, use_container_width=True)
    if answer.errors:
        st.error(", ".join(answer.errors))
    st.caption("Les prompts privés, les clés et le raisonnement du modèle ne sont pas affichés.")


def evaluation_page() -> None:
    st.subheader("Evaluation Dashboard")
    files = sorted(Path("benchmarks/results").glob("*/run_metadata.json"))
    measured = []
    for path in files:
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            if (
                data.get("execution_kind") == "real"
                and data.get("export_status") == "complete"
                and data.get("validation_status") in {"MEASURED_DEVELOPMENT", "MEASURED_TEST"}
            ):
                measured.append(path)
        except (ValueError, OSError):
            continue
    if not measured:
        st.info("Non évalué — aucun résultat scientifique validé n'est disponible.")
        st.dataframe(
            pd.DataFrame(
                {
                    "Métrique": [
                        "Recall@K",
                        "Precision@K",
                        "MRR@K",
                        "nDCG@K",
                        "Faithfulness",
                        "Answer Correctness",
                        "Routing Accuracy",
                        "SQL Execution Accuracy",
                    ],
                    "Statut": ["Non évalué"] * 8,
                }
            ),
            hide_index=True,
            use_container_width=True,
        )
    else:
        selected = st.selectbox("Exécution réelle", measured, format_func=lambda p: p.parent.name)
        st.json(json.loads(selected.read_text(encoding="utf-8")))
        for filename in ("retrieval_summary.csv", "generation_summary.csv"):
            summary = selected.parent / filename
            if summary.exists():
                st.dataframe(pd.read_csv(summary), hide_index=True, use_container_width=True)
        agent_report = selected.parent / "agent_results.json"
        if agent_report.exists():
            st.json(json.loads(agent_report.read_text(encoding="utf-8"))["metrics"])
    st.caption(
        "Les fixtures et les annotations en attente ne sont jamais "
        "présentées comme résultats scientifiques."
    )


def main() -> None:
    st.set_page_config(page_title="E-commerce Intelligence", page_icon="◈", layout="wide")
    st.markdown(
        """<style>
    .stApp {background:#f5f7fb} [data-testid="stSidebar"]{background:#edf2f8}
    .block-container{padding-top:2rem;max-width:1250px}
    h1,h2,h3{color:#193651} .stMetric{border:1px solid #dce5ee;border-radius:12px;padding:16px}
    </style>""",
        unsafe_allow_html=True,
    )
    st.title("E-commerce Intelligence")
    st.caption("OLIST HISTORIQUE  ·  DEMOSHOP FICTIF  ·  PREUVES SQL & CITATIONS CANONIQUES")
    page = st.sidebar.radio("Navigation", PAGES)
    local = st.sidebar.checkbox("Qdrant local persistant — démonstration", value=True)
    live = st.sidebar.checkbox("Activer les appels Groq", value=False)
    method = st.sidebar.selectbox("Recherche", ["dense", "sparse", "hybrid", "hybrid_reranked"])
    settings = Settings(qdrant_local_path=Path("data/processed/qdrant_demo") if local else None)
    st.sidebar.caption(
        "Mode Groq réel"
        if live
        else "Mode sans API : routage et SQL catalogue, réponse documentaire extractive."
    )
    if st.sidebar.button("Nouvelle conversation"):
        st.session_state.messages = []
        st.session_state.pop("last_answer", None)
        st.rerun()
    if page == "AI Assistant":
        assistant_page(settings, live, method)
    elif page == "Business Analytics":
        analytics_page(settings)
    elif page == "Document Explorer":
        documents_page(settings)
    elif page == "Agent Monitoring":
        monitoring_page()
    else:
        evaluation_page()
