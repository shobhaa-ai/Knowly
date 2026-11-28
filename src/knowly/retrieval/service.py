from src.knowly.retrieval.config import RetrievalConfig
from src.knowly.retrieval.schemas import RetrievedChunk
from src.knowly.vectorstore.search import semantic_search


def retrieve_context(
    query: str,
    config: RetrievalConfig | None = None,
    where: dict | None = None,
) -> list[RetrievedChunk]:

    if not query.strip():
        raise ValueError("Query cannot be empty.")

    config = config or RetrievalConfig()

    matches = semantic_search(
        query=query,
        top_k=config.top_k,
        where=where,
    )

    # Filter results using the configured distance threshold
    relevant_matches = [
        match
        for match in matches
        if (
            config.max_distance is None
            or match["distance"] <= config.max_distance
        )
    ]

    return [
        RetrievedChunk(
            content=match["content"],
            metadata=match["metadata"],
            distance=match["distance"],
        )
        for match in relevant_matches
    ]