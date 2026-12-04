from langchain_core.documents import Document

from knowly.ingestion.normalizer import normalize_documents, normalize_text


def test_normalize_text_converts_line_endings():
    text = "First line\r\nSecond line\rThird line"

    result = normalize_text(text)

    assert result == "First line\nSecond line\nThird line"


def test_normalize_text_removes_null_characters():
    text = "Hello\x00World"

    result = normalize_text(text)

    assert result == "HelloWorld"


def test_normalize_text_collapses_excessive_spaces_and_tabs():
    text = "Hello    world\t\tPython"

    result = normalize_text(text)

    assert result == "Hello world Python"


def test_normalize_text_limits_excessive_blank_lines():
    text = "First\n\n\n\nSecond"

    result = normalize_text(text)

    assert result == "First\n\nSecond"


def test_normalize_text_strips_leading_and_trailing_whitespace():
    text = "  Hello World  \n"

    result = normalize_text(text)

    assert result == "Hello World"


def test_normalize_documents_removes_empty_documents():
    documents = [
        Document(page_content="Useful content", metadata={"source": "a.txt"}),
        Document(page_content="   \n  ", metadata={"source": "b.txt"}),
    ]

    result = normalize_documents(documents)

    assert len(result) == 1
    assert result[0].page_content == "Useful content"


def test_normalize_documents_preserves_metadata():
    documents = [
        Document(
            page_content="  Hello   World  ",
            metadata={"source": "example.txt", "page": 1},
        )
    ]

    result = normalize_documents(documents)

    assert result[0].page_content == "Hello World"
    assert result[0].metadata == {
        "source": "example.txt",
        "page": 1,
    }


def test_normalize_documents_does_not_modify_original_document():
    original = Document(
        page_content="  Hello   World  ",
        metadata={"source": "example.txt"},
    )

    normalize_documents([original])

    assert original.page_content == "  Hello   World  "
