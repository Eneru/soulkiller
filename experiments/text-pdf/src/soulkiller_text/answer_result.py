"""An answer observation separated from locally retained source evidence."""

from dataclasses import dataclass

from .conversation_reference import ConversationReference
from .source_match import SourceMatch

type AnswerSource = SourceMatch | ConversationReference


@dataclass(frozen=True)
class AnswerResult:
    """Citation IDs index the immutable supplied source tuple, never model-supplied paths."""

    status: str
    text: str
    citations: tuple[str, ...]
    sources: tuple[AnswerSource, ...]
    backend: str
