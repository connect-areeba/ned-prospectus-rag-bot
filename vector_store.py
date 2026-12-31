"""Backward-compatible wrapper exposing LocalVectorStore from ned_assistant.retrieval."""

from __future__ import annotations

import os
import sys
from pathlib import Path

_SRC_DIR = Path(__file__).resolve().parent / "src"
if str(_SRC_DIR) not in sys.path:
    sys.path.insert(0, str(_SRC_DIR))

from ned_assistant.retrieval.vector_store import LocalVectorStore  # noqa: E402, F401

DB_PATH = os.path.join("chroma_db", "vector_store.db")
