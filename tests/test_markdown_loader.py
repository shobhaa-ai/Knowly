from knowly.ingestion.loaders.markdown_loader import MarkdownLoader


def test_markdown_loader_extracts_sections(tmp_path):
    file_path = tmp_path / "guide.md"
    file_path.write_text(
        "# Introduction\nKnowly is a RAG application.\n"
        "## Features\nIt supports document search.",
        encoding="utf-8",
    )

    documents = MarkdownLoader().load(file_path)

    assert len(documents) == 2
    assert documents[0].page_content == "Knowly is a RAG application."
    assert documents[1].page_content == "It supports document search."


def test_markdown_loader_preserves_heading_metadata(tmp_path):
    file_path = tmp_path / "guide.md"
    file_path.write_text(
        "# Introduction\nWelcome.\n## Features\nSearch and retrieval.",
        encoding="utf-8",
    )

    documents = MarkdownLoader().load(file_path)

    assert documents[0].metadata["section_heading"] == "Introduction"
    assert documents[1].metadata["section_heading"] == "Features"


def test_markdown_loader_handles_content_before_first_heading(tmp_path):
    file_path = tmp_path / "guide.md"
    file_path.write_text(
        "This is introductory content.\n# Main Topic\nDetailed content.",
        encoding="utf-8",
    )

    documents = MarkdownLoader().load(file_path)

    assert len(documents) == 2
    assert documents[0].page_content == "This is introductory content."
    assert documents[0].metadata["section_heading"] == "General"
    assert documents[1].metadata["section_heading"] == "Main Topic"


def test_markdown_loader_ignores_empty_sections(tmp_path):
    file_path = tmp_path / "guide.md"
    file_path.write_text(
        "# Empty Section\n"
        "## Another Empty Section\n"
        "# Actual Content\nUseful information.",
        encoding="utf-8",
    )

    documents = MarkdownLoader().load(file_path)

    assert len(documents) == 1
    assert documents[0].page_content == "Useful information."
    assert documents[0].metadata["section_heading"] == "Actual Content"
