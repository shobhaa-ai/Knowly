from functools import lru_cache

from sentence_transformers import CrossEncoder

from src.knowly.retrieval.schemas import RetrievedChunk


MODEL_NAME = "cross-encoder/ms-marco-MiniLM-L-6-v2"


@lru_cache(maxsize=1)
def get_reranker():
    return CrossEncoder(MODEL_NAME)


def rerank_chunks(
    query: str,
    chunks: list[RetrievedChunk],
    top_k: int = 5,
) -> list[RetrievedChunk]:

    if not chunks:
        return []

    if top_k < 1:
        raise ValueError("top_k must be greater than zero.")

    reranker = get_reranker()

    # Create query-document pairs
    pairs = [
        (query, chunk.content)
        for chunk in chunks
    ]

    scores = reranker.predict(pairs)

    # Rank chunks by Cross-Encoder score
    ranked_chunks = sorted(
        zip(chunks, scores),
        key=lambda item: float(item[1]),
        reverse=True
    )

    return [
        RetrievedChunk(
            content=chunk.content,
            metadata=chunk.metadata,
            distance=chunk.distance,
            rerank_score=float(score),
        )
        for chunk, score in ranked_chunks[:top_k]
    ]