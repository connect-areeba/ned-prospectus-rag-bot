"""Regression tests ensuring backward-compatible root CLI/module entrypoints remain intact."""

from __future__ import annotations

import pytest

import ask
import ingest
import retrieve
import vector_store


@pytest.mark.regression
def test_root_modules_expose_expected_public_api():
    assert callable(ask.ask_question)
    assert callable(ask.ask_question_structured)
    assert callable(ask.load_system_prompt_with_context)
    assert callable(retrieve.retrieve)
    assert callable(retrieve.retrieve_structured)
    assert callable(ingest.build_index)
    assert callable(ingest.parse_markdown_table_to_rows)
    assert hasattr(vector_store, "LocalVectorStore")
