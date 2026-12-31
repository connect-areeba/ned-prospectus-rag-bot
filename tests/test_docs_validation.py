"""Automated documentation validation: verifies Markdown links, headings, and absence of secrets."""

from __future__ import annotations

import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
_LINK_RE = re.compile(r"\[[^\]]+\]\(([^)#]+)(?:#[^)]*)?\)")
_SECRET_RE = re.compile(r"AIza[0-9A-Za-z\-_]{20,}|gho_[0-9A-Za-z]{20,}|sk-[0-9A-Za-z]{20,}")


def _markdown_files() -> list[Path]:
    files = list(REPO_ROOT.glob("*.md"))
    docs_dir = REPO_ROOT / "docs"
    if docs_dir.exists():
        files.extend(docs_dir.glob("*.md"))
    return sorted(files)


def test_all_markdown_docs_have_headings_and_no_secrets():
    md_files = _markdown_files()
    assert len(md_files) >= 10
    for md in md_files:
        text = md.read_text(encoding="utf-8")
        assert text.strip(), f"Empty markdown file: {md}"
        assert any(line.startswith("#") for line in text.splitlines()), f"Missing heading in {md}"
        assert not _SECRET_RE.search(text), f"Potential secret found in {md}"


def test_all_relative_markdown_links_resolve():
    for md in _markdown_files():
        text = md.read_text(encoding="utf-8")
        for match in _LINK_RE.finditer(text):
            target = match.group(1).strip()
            if target.startswith(("http://", "https://", "mailto:")):
                continue
            resolved = (md.parent / target).resolve()
            assert resolved.exists(), f"Broken link '{target}' in {md.name}"
