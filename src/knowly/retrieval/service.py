from src.knowly.retrieval.config import RetrievalConfig
from src.knowly.retrieval.schemas import RetrievedChunk
from src.knowly.vectorstore.search import semantic_search
from src.knowly.retrieval.reranker import rerank_chunks


def retrieve_context(
    query: str,
    config: RetrievalConfig | None = None,
    where: dict | None = None,
) -> list[RetrievedChunk]:

    if not query.strip():
        raise ValueError("Query cannot be empty.")

    config = config or RetrievalConfig()

    # Stage 1: Retrieve candidates using embeddings
    matches = semantic_search(
        query=query,
        top_k=config.top_k,
        where=where,
    )

    # Apply distance filtering
    relevant_matches = [
        match
        for match in matches
        if (
            config.max_distance is None
            or match["distance"] <= config.max_distance
        )
    ]

    if not relevant_matches:
        return []

    chunks = [
        RetrievedChunk(
            content=match["content"],
            metadata=match["metadata"],
            distance=match["distance"],
        )
        for match in relevant_matches
    ]

    # Stage 2: Rerank candidates using Cross-Encoder
    reranked_chunks = rerank_chunks(
        query=query,
        chunks=chunks,
        top_k=config.rerank_top_k,
    )

    return reranked_chunks