"""Match a question against locally active, explicitly attributed statements."""

from itertools import islice
from pathlib import Path

from .automatic_evidence import QUERY_WORDS, WORD
from .conversation_memory import active_memories
from .conversation_reference import ConversationReference
from .search_constants import DEFAULT_SEARCH_LIMIT

MEMORY_QUERY_WORDS = QUERY_WORDS | {
    "did",
    "where",
    "when",
    "to",
    "ou",
    "où",
    "quand",
    "a",
    "t",
    "il",
}
MEMORY_ALIASES = {"moved": "move", "déménagé": "move", "déménager": "move"}


def _terms(text: str) -> set[str]:
    """Normalize the small demonstrator vocabulary without rewriting stored quotations."""
    words = WORD.findall(text.casefold())
    return {MEMORY_ALIASES.get(word, word) for word in words}


def matching_memories(
    workspace: Path, persona: str, question: str
) -> tuple[ConversationReference, ...]:
    """Keep ordered active statements matching every substantive term, with one overflow slot."""
    terms = _terms(question) - MEMORY_QUERY_WORDS
    if not terms:
        return ()
    matches = (
        entry
        for entry in active_memories(workspace, persona)
        if terms <= _terms(f"{entry.speaker} {entry.statement}")
    )
    return tuple(islice(matches, DEFAULT_SEARCH_LIMIT + 1))
