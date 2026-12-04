from dataclasses import dataclass, field
from typing import Any


@dataclass
class GenerationResponse:
    answer: str
    sources: list[dict[str, Any]] = field(default_factory=list)
    has_context: bool = True
