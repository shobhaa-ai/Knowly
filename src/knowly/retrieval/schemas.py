from dataclasses import dataclass
from typing import Any


@dataclass
class RetrievedChunk:

    content: str
    metadata: dict[str, Any]
    distance: float
    rerank_score: float | None = None