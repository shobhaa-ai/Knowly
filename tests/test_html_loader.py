from knowly.ingestion.loaders.html_loader import HTMLLoader


def test_html_loader_extracts_sections(tmp_path):
    file_path = tmp_path / "guide.html"
    file_path.write_text(
        """
        <h1>Introduction</h1>
        <p>Knowly is a RAG application.</p>
        <h2>Features</h2>
        <p>It supports document search.</p>
        """,
        encoding="utf-8",
    )

    documents = HTMLLoader().load(file_path)

    assert len(documents) == 2
    assert documents[0].page_content == "Knowly is a RAG application."
    assert documents[1].page_content == "It supports document search."


def test_html_loader_preserves_heading_metadata(tmp_path):
    file_path = tmp_path / "guide.html"
    file_path.write_text(
        """
        <h1>Introduction</h1>
        <p>Welcome.</p>
        <h2>Features</h2>
        <p>Search and retrieval.</p>
        """,
        encoding="utf-8",
    )

    documents = HTMLLoader().load(file_path)

    assert documents[0].metadata["section_heading"] == "Introduction"
    assert documents[1].metadata["section_heading"] == "Features"


def test_html_loader_removes_non_content_elements(tmp_path):
    file_path = tmp_path / "guide.html"
    file_path.write_text(
        """
        <h1>Guide</h1>
        <p>Useful content.</p>
        <script>secret_script()</script>
        <style>.hidden { display: none; }</style>
        <noscript>Fallback content.</noscript>
        """,
        encoding="utf-8",
    )

    documents = HTMLLoader().load(file_path)

    assert len(documents) == 1
    assert "Useful content." in documents[0].page_content
    assert "secret_script" not in documents[0].page_content
    assert "Fallback content" not in documents[0].page_content


def test_html_loader_handles_content_before_first_heading(tmp_path):
    file_path = tmp_path / "guide.html"
    file_path.write_text(
        """
        <p>Introductory content.</p>
        <h1>Main Topic</h1>
        <p>Detailed content.</p>
        """,
        encoding="utf-8",
    )

    documents = HTMLLoader().load(file_path)

    assert len(documents) == 2
    assert documents[0].page_content == "Introductory content."
    assert documents[0].metadata["section_heading"] == "General"
    assert documents[1].metadata["section_heading"] == "Main Topic"
