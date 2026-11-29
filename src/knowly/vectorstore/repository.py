from src.knowly.vectorstore.client import get_chunks_collection


def upsert_chunks(
    chunks: list,
    embeddings: list[list[float]],
):

    if len(chunks) != len(embeddings):
        raise ValueError(
            "Number of chunks and embeddings must match."
        )

    if not chunks:
        return 0

    collection = get_chunks_collection()

    ids = []
    documents = []
    metadatas = []

    for chunk in chunks:

        metadata = {
            "document_id": chunk.document_id,
            "chunk_index": chunk.chunk_index,
            "chunking_strategy": chunk.chunking_strategy,
            "char_count": chunk.char_count,
            "content_hash": chunk.content_hash,
        }

        if chunk.section_heading is not None:
            metadata["section_heading"] = chunk.section_heading

        if chunk.page_number is not None:
            metadata["page_number"] = chunk.page_number

        ids.append(chunk.id)
        documents.append(chunk.content)
        metadatas.append(metadata)

    collection.upsert(
        ids=ids,
        embeddings=embeddings,
        documents=documents,
        metadatas=metadatas,
    )

    return len(ids)

def delete_stale_document_vectors(
    document_id: str,
    current_chunk_ids: list[str],
):
    collection = get_chunks_collection()

    # Fetch IDs of all vectors currently stored for this document
    existing = collection.get(
        where={"document_id": document_id},
        include=[],
    )

    current_ids = set(current_chunk_ids)

    stale_ids = [
        vector_id
        for vector_id in existing["ids"]
        if vector_id not in current_ids
    ]

    if stale_ids:
        collection.delete(ids=stale_ids)

    return len(stale_ids)

def delete_document_vectors(document_id: str) -> int:
    collection = get_chunks_collection()

    # Find existing vectors for this document.
    existing = collection.get(
        where={"document_id": document_id},
        include=[],
    )

    vector_ids = existing["ids"]

    if vector_ids:
        collection.delete(ids=vector_ids)

    return len(vector_ids)