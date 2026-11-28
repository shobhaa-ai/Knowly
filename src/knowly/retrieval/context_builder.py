from src.knowly.retrieval.schemas import RetrievedChunk


def build_context(
    chunks: list[RetrievedChunk],
) -> str:

    if not chunks:
        return ""

    context_parts = []

    for index, chunk in enumerate(chunks, start=1):

        section = chunk.metadata.get(
            "section_heading",
            "General Information",
        )

        context_parts.append(
            f"""
            Source {index}
            Section: {section}
            Content:
            {chunk.content.strip()}
            """
                    )

    return "\n".join(context_parts).strip()