from knowly.embeddings.sentence_transformer import (
    get_embedding_provider,
)
from knowly.vectorstore.client import (
    get_chunks_collection,
)


def semantic_search(
    query: str,
    top_k: int = 5,
    where: dict | None = None,
):

    if not query.strip():
        raise ValueError("Query cannot be empty.")

    if top_k < 1:
        raise ValueError("top_k must be greater than zero.")

    embedding_provider = get_embedding_provider()

    query_embedding = embedding_provider.embed_query(query)

    collection = get_chunks_collection()

    search_params = {
        "query_embeddings": [query_embedding],
        "n_results": top_k,
        "include": [
            "documents",
            "metadatas",
            "distances",
        ],
    }

    if where is not None:
        search_params["where"] = where

    results = collection.query(**search_params)

    documents = (results.get("documents") or [[]])[0] or []
    metadatas = (results.get("metadatas") or [[]])[0] or []
    distances = (results.get("distances") or [[]])[0] or []

    matches = []

    for index, content in enumerate(documents):
        matches.append(
            {
                "content": content,
                "metadata": metadatas[index],
                "distance": distances[index],
            }
        )

    return matches
