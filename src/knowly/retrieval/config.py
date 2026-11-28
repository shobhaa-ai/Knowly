from dataclasses import dataclass


@dataclass(frozen=True)
class RetrievalConfig:

    top_k: int = 10
    max_distance: float | None = 0.45
    rerank_top_k: int = 5

    def __post_init__(self):

        if self.top_k < 1:
            raise ValueError("top_k must be greater than zero.")

        if self.max_distance is not None and self.max_distance < 0:
            raise ValueError("max_distance cannot be negative.")
        
        if self.rerank_top_k < 1:
            raise ValueError("rerank_top_k must be greater than zero.")