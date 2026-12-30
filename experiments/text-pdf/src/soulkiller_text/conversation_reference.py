"""A resolvable local statement kept apart from imported document excerpts."""

from dataclasses import dataclass


@dataclass(frozen=True)
class ConversationReference:
    """The persona and turn ID resolve the exact text submitted by the named speaker."""

    persona: str
    turn_id: str
    speaker: str
    statement: str
    kind: str = "conversation"
