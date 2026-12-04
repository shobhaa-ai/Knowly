from knowly.generation.prompts import rag_prompt
from knowly.generation.schemas import GenerationResponse
from knowly.llm.groq_provider import get_chat_model
from knowly.retrieval.config import RetrievalConfig
from knowly.retrieval.context_builder import build_context
from knowly.retrieval.service import retrieve_context


def generate_answer(
    question: str,
    config: RetrievalConfig | None = None,
) -> GenerationResponse:

    # Step 1: Retrieve relevant chunks
    chunks = retrieve_context(
        query=question,
        config=config,
    )

    # Step 2: Handle empty context
    if not chunks:
        return GenerationResponse(
            answer=(
                "I couldn't find sufficient information "
                "to answer this question in the available documents."
            ),
            sources=[],
            has_context=False,
        )

    # Step 3: Build context
    context = build_context(chunks)

    # Step 4: Prepare prompt
    prompt = rag_prompt.invoke(
        {
            "context": context,
            "question": question,
        }
    )

    # Step 5: Generate answer
    model = get_chat_model()
    response = model.invoke(prompt)

    # Step 6: Prepare sources
    sources = [
        {
            "source": f"Source {index}",
            "document_id": chunk.metadata.get("document_id"),
            "chunk_index": chunk.metadata.get("chunk_index"),
            "section_heading": chunk.metadata.get("section_heading"),
            "page_number": chunk.metadata.get("page_number"),
            "content": chunk.content,
            "distance": chunk.distance,
            "rerank_score": chunk.rerank_score,
        }
        for index, chunk in enumerate(chunks, start=1)
    ]

    return GenerationResponse(
        answer=response.content,
        sources=sources,
        has_context=True,
    )
