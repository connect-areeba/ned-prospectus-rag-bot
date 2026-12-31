"""Baseline smoke tests verifying repository assets and core existing modules."""

from pathlib import Path

import pytest
from ask import load_system_prompt_with_context
from vector_store import LocalVectorStore

REPO_ROOT = Path(__file__).resolve().parent.parent


def test_prospectus_files_exist():
    assert (REPO_ROOT / "data" / "UGProspectus2025.pdf").exists()
    ocr_path = REPO_ROOT / "data" / "UGProspectus2025_ocr.txt"
    assert ocr_path.exists()
    assert ocr_path.stat().st_size > 100_000


def test_system_prompt_template_contains_context_placeholder():
    prompt_path = REPO_ROOT / "systemprompt.txt"
    assert prompt_path.exists()
    content = prompt_path.read_text(encoding="utf-8")
    assert "{context}" in content


def test_load_system_prompt_replaces_context():
    rendered = load_system_prompt_with_context("[Page 71, Section 4.4] Merit formula text")
    assert "{context}" not in rendered
    assert "[Page 71, Section 4.4] Merit formula text" in rendered


def test_local_vector_store_roundtrip(tmp_path):
    db_path = tmp_path / "test_vectors.db"
    store = LocalVectorStore(db_path=str(db_path))
    store.add(
        ids=["c1", "c2"],
        documents=["Merit formula is 40% HSC and 60% Entry Test", "Fee structure for Regular Scheme"],
        metadatas=[{"printed_page": 71, "section": "4.4"}, {"printed_page": 93, "section": "8.1"}],
        embeddings=[[1.0, 0.0, 0.0], [0.0, 1.0, 0.0]],
    )
    docs, metas, scores = store.query([1.0, 0.0, 0.0], top_k=1)
    assert len(docs) == 1
    assert "Merit formula" in docs[0]
    assert metas[0]["printed_page"] == 71
    assert scores[0] == pytest.approx(1.0, abs=1e-5)
