"""
ask.py - Backward-compatible CLI QA entrypoint for NED AI Admission Assistant.
Delegates to NEDAdmissionAssistant while preserving `load_system_prompt_with_context`
and `ask_question` signatures.
"""

from __future__ import annotations

import sys
from pathlib import Path

_SRC_DIR = Path(__file__).resolve().parent / "src"
if str(_SRC_DIR) not in sys.path:
    sys.path.insert(0, str(_SRC_DIR))

from ned_assistant.config import get_settings  # noqa: E402
from ned_assistant.generation.grounding import (  # noqa: E402
    load_system_prompt_with_context as _load_prompt,
)
from ned_assistant.generation.qa_engine import NEDAdmissionAssistant, QAResponse  # noqa: E402

SYSTEM_PROMPT_PATH = "systemprompt.txt"
_assistant: NEDAdmissionAssistant | None = None


def get_assistant() -> NEDAdmissionAssistant:
    global _assistant
    if _assistant is None:
        _assistant = NEDAdmissionAssistant(settings=get_settings())
    return _assistant


def load_system_prompt_with_context(context_text: str) -> str:
    """Load systemprompt.txt and inject context via exact str.replace('{context}', ...)."""
    return _load_prompt(context_text=context_text, system_prompt_path=SYSTEM_PROMPT_PATH)


def ask_question_structured(question: str, k: int = 5) -> QAResponse:
    """Run full guarded hybrid RAG pipeline and return structured QAResponse."""
    return get_assistant().answer(question=question, top_k=k, enforce_rate_limit=False)


def ask_question(question: str, k: int = 5) -> str:
    """Perform hybrid retrieval and grounded answer generation, returning answer text."""
    return ask_question_structured(question=question, k=k).answer


if __name__ == "__main__":
    if len(sys.argv) > 1:
        query = " ".join(sys.argv[1:])
    else:
        query = input("Ask NED AI Admission Assistant (Prospectus 2025):\n> ")

    print("\nRetrieving prospectus passages and generating grounded answer...")
    response = ask_question_structured(query)
    print("\n" + "=" * 60)
    print(f"NED ADMISSIONS ASSISTANT ({response.retrieval_mode} | {response.language}):")
    print("=" * 60)
    print(response.answer)
    if response.citations:
        print("\nSources:")
        for c in response.citations:
            print(f"  - Page {c.printed_page} ({c.section})")
