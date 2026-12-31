"""Loader and schema for the reproducible NED Prospectus RAG evaluation dataset."""

from __future__ import annotations

import json
from pathlib import Path

from pydantic import BaseModel, Field

from ned_assistant.bilingual.language import LanguageCode


class EvalCase(BaseModel):
    """One reproducible evaluation test case."""

    id: str
    category: str
    language: LanguageCode
    query: str
    expected_pages: list[int] = Field(default_factory=list)
    expected_keywords: list[str] = Field(default_factory=list)
    expect_unanswerable: bool = False
    expect_ambiguous: bool = False


def load_eval_dataset(path: Path | str = Path("eval") / "dataset.json") -> list[EvalCase]:
    """Load and validate evaluation cases from JSON."""
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    return [EvalCase(**item) for item in raw]
