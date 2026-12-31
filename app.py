"""
app.py - Responsive, Accessible Streamlit UI for the NED AI Admission Assistant.
Backed by HybridRetriever (BM25 + Gemini Dense RRF), bilingual English/Roman Urdu support,
prompt-injection & PII guardrails, source citation cards, and quick-reference admission guides.
"""

from __future__ import annotations

import os
import sys
import uuid
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

_SRC_DIR = Path(__file__).resolve().parent / "src"
if str(_SRC_DIR) not in sys.path:
    sys.path.insert(0, str(_SRC_DIR))

from ned_assistant.config import get_settings  # noqa: E402
from ned_assistant.domain.guides import (  # noqa: E402
    SUGGESTED_QUESTIONS_BILINGUAL,
    list_guides,
)
from ned_assistant.generation.citations import SourceCitation  # noqa: E402
from ned_assistant.generation.qa_engine import NEDAdmissionAssistant  # noqa: E402
from ned_assistant.health import check_system_health  # noqa: E402
from ned_assistant.ui.components import (  # noqa: E402
    render_citation_cards_html,
    render_copy_button_html,
    render_disclaimer_banner_html,
    render_header_html,
    render_loading_indicator_html,
)
from ned_assistant.ui.styles import APP_CSS  # noqa: E402

STUDENT_SVG_PATH = os.path.join("assets", "student_icon.svg")
BOT_SVG_PATH = os.path.join("assets", "bot_icon.svg")

WELCOME_MESSAGE = (
    "Assalam-o-Alaikum & Welcome! I am your **NED AI Admission Assistant** (Prospectus 2025). "
    "Ask me in **English** or **Roman Urdu** about degree programs, eligibility, merit formula, "
    "required documents, Regular vs Self-Finance fees, or seat categories."
)

st.set_page_config(
    page_title="NED AI Admission Assistant (Prospectus 2025)",
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(APP_CSS, unsafe_allow_html=True)


@st.cache_resource
def get_assistant_instance() -> NEDAdmissionAssistant:
    return NEDAdmissionAssistant(settings=get_settings())


def _render_sidebar(assistant: NEDAdmissionAssistant) -> bool:
    settings = assistant.settings
    health = check_system_health(settings)
    mode_label = (
        "Hybrid (Vector + BM25)"
        if health.vector_chunks > 0 and health.bm25_chunks > 0
        else "BM25 Lexical"
    )
    status_label = health.status.capitalize()

    with st.sidebar:
        st.markdown(
            f"<div style='font-weight:700;font-size:1rem;margin-bottom:0.8rem;'>"
            f"NED ADMISSION ASSISTANT // {settings.prospectus_year}</div>",
            unsafe_allow_html=True,
        )

        st.markdown(
            f"<div style='background:#FFFFFF;border:1.5px solid #A6BED4;border-radius:14px;"
            f"padding:0.85rem;margin-bottom:1rem;font-size:0.82rem;'>"
            f"<strong>Health:</strong> {status_label}<br/>"
            f"<strong>Retrieval Mode:</strong> {mode_label}<br/>"
            f"<strong>Indexed Chunks:</strong> {max(health.bm25_chunks, health.vector_chunks)}<br/>"
            f"<strong>Languages:</strong> English &amp; Roman Urdu"
            f"</div>",
            unsafe_allow_html=True,
        )

        st.markdown("**Suggested Questions**")
        for idx, item in enumerate(SUGGESTED_QUESTIONS_BILINGUAL):
            if st.button(item["label"], key=f"sidebar_q_{idx}"):
                st.session_state["queued_prompt"] = item["query"]

        st.divider()
        show_raw_chunks = st.checkbox("Inspect raw retrieved chunks", value=False)
        if st.button("Clear Conversation", key="clear_chat_btn"):
            st.session_state["messages"] = [{"role": "assistant", "content": WELCOME_MESSAGE}]
            st.rerun()

    return show_raw_chunks


def _render_guides_tab() -> None:
    st.markdown(
        "Quick-reference guides compiled strictly from the **NED Undergraduate Prospectus 2025**. "
        "Click any sample question to ask the assistant directly."
    )
    guides = list_guides()
    for guide in guides:
        with st.expander(f"{guide.title} — {guide.source_pages}", expanded=False):
            st.markdown(guide.summary)
            for point in guide.key_points:
                st.markdown(f"- {point}")
            st.caption(guide.staleness_notice)
            cols = st.columns(min(len(guide.sample_questions), 2))
            for idx, q in enumerate(guide.sample_questions):
                if cols[idx % len(cols)].button(q, key=f"guide_{guide.id}_{idx}"):
                    st.session_state["queued_prompt"] = q
                    st.rerun()


def _render_message_extras(msg: dict, msg_idx: int, show_raw_chunks: bool) -> None:
    citations_raw = msg.get("citations") or []
    if citations_raw:
        citations = [
            c if isinstance(c, SourceCitation) else SourceCitation(**c)
            for c in citations_raw
        ]
        st.markdown(render_citation_cards_html(citations), unsafe_allow_html=True)

    if msg.get("role") == "assistant" and msg_idx > 0:
        components.html(
            render_copy_button_html(msg["content"], button_id=f"copy_msg_{msg_idx}"),
            height=38,
        )

    if msg.get("warnings"):
        if "rate_limited" in msg["warnings"]:
            st.warning("Rate limit reached. Please wait a moment before sending another question.")
        elif "llm_service_unavailable" in msg["warnings"]:
            st.info("AI generation is temporarily unavailable; showing verified prospectus excerpts.")

    if show_raw_chunks and msg.get("raw_context"):
        with st.expander("Raw Retrieved Prospectus Chunks"):
            st.code(msg["raw_context"], language="markdown")


def main() -> None:
    assistant = get_assistant_instance()
    settings = assistant.settings

    if "session_id" not in st.session_state:
        st.session_state["session_id"] = str(uuid.uuid4())
    if "messages" not in st.session_state:
        st.session_state["messages"] = [{"role": "assistant", "content": WELCOME_MESSAGE}]

    show_raw_chunks = _render_sidebar(assistant)

    vec_count = assistant.retriever.vector_store.count()
    retrieval_badge = "Hybrid Vector + BM25" if vec_count > 0 else "BM25 Lexical Search"
    st.markdown(
        render_header_html(
            prospectus_year=settings.prospectus_year,
            retrieval_badge=retrieval_badge,
        ),
        unsafe_allow_html=True,
    )
    st.markdown(render_disclaimer_banner_html(), unsafe_allow_html=True)

    chat_tab, guides_tab = st.tabs(["Chat Assistant", "Admission Guides (2025)"])

    with guides_tab:
        _render_guides_tab()

    with chat_tab:
        # Quick starter chips when conversation is fresh
        if len(st.session_state["messages"]) == 1:
            st.markdown("**Try asking:**")
            cols = st.columns(3)
            for idx, item in enumerate(SUGGESTED_QUESTIONS_BILINGUAL[:6]):
                if cols[idx % 3].button(item["label"], key=f"starter_chip_{idx}"):
                    st.session_state["queued_prompt"] = item["query"]

        for idx, msg in enumerate(st.session_state["messages"]):
            avatar = BOT_SVG_PATH if msg["role"] == "assistant" else STUDENT_SVG_PATH
            with st.chat_message(msg["role"], avatar=avatar):
                st.markdown(msg["content"])
                _render_message_extras(msg, idx, show_raw_chunks)

        user_input = st.session_state.pop("queued_prompt", None)
        typed_input = st.chat_input(
            "Ask in English or Roman Urdu about NED admissions, fees, eligibility, or documents..."
        )
        if typed_input:
            user_input = typed_input

        if user_input:
            history_before = [
                {"role": m["role"], "content": m["content"]}
                for m in st.session_state["messages"][1:]
            ]
            st.session_state["messages"].append({"role": "user", "content": user_input})
            with st.chat_message("user", avatar=STUDENT_SVG_PATH):
                st.markdown(user_input)

            with st.chat_message("assistant", avatar=BOT_SVG_PATH):
                loader = st.empty()
                loader.markdown(render_loading_indicator_html(), unsafe_allow_html=True)
                try:
                    response = assistant.answer(
                        question=user_input,
                        chat_history=history_before,
                        session_id=st.session_state["session_id"],
                    )
                except Exception:
                    loader.empty()
                    st.error(
                        "An unexpected error occurred while processing your question. "
                        "Please try again or verify details with the NED Admissions Office."
                    )
                    return

                loader.empty()
                st.markdown(response.answer)

                assistant_msg = {
                    "role": "assistant",
                    "content": response.answer,
                    "citations": [c.model_dump() for c in response.citations],
                    "warnings": response.warnings,
                    "raw_context": response.raw_context,
                }
                msg_idx = len(st.session_state["messages"])
                _render_message_extras(assistant_msg, msg_idx, show_raw_chunks)

            st.session_state["messages"].append(assistant_msg)


if __name__ == "__main__":
    main()
