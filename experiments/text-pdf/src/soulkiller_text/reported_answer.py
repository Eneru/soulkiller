"""Render cited evidence as reported speech when the backend received memories."""

from .answer_result import AnswerSource
from .conversation_reference import ConversationReference


def _render_source(citation: str, source: AnswerSource, language: str) -> str:
    """Quote saved evidence with a localized speaker or document label and its validated ID."""
    if isinstance(source, ConversationReference):
        verb = "a dit" if language == "fr" else "said"
        return f"{source.speaker} {verb}: “{source.statement}” [{citation}]"
    return f"Document: “{source.excerpt}” [{citation}]"


def render_reported_answer(
    status: str, citations: tuple[str, ...], sources: dict[str, AnswerSource], language: str
) -> str:
    """Replace free-form prose with cited quotes, retaining uncertainty and unresolved conflict."""
    lines = []
    if status == "uncertain":
        lines.append("Je ne sais pas." if language == "fr" else "I do not know.")
    if status == "conflict":
        lines.append(
            "Les sources se contredisent." if language == "fr" else "The sources disagree."
        )
    lines.extend(_render_source(citation, sources[citation], language) for citation in citations)
    return "\n".join(lines)
