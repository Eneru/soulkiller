"""Conservative bilingual term matching over bounded synthetic excerpts."""

import re
import unicodedata
from collections.abc import Iterator

from .fixture_run import FixtureRun
from .run_status import RunStatus
from .search_constants import CONTEXT_CODE_POINTS, DEFAULT_SEARCH_LIMIT
from .search_report import SearchReport
from .source_search import collect_evidence

WORD = re.compile(r"(?:[^\W_][\u0300-\u036f]*)+")
QUERY_WORDS = frozenset(
    """
    a an are about can color colour do does how is keep me of the tell what which you your
    as au aux ce cette comment conserve conserves couleur d dans de des du en est
    garde gardes l la le les quelle quelles quel quels que qui ta te ton tu
    """.split()
)
ALIASES = {"éclairage": "lampe", "lamp": "lampe", "lighting": "lampe"}


def _term(word: str) -> str:
    """Normalize accents and case while preserving the original offsets for citation."""
    normalized = unicodedata.normalize("NFC", word.casefold())
    return ALIASES.get(normalized, normalized)


def _spans(text: str, terms: frozenset[str]) -> Iterator[tuple[int, int]]:
    """Keep ordered, distinct excerpts containing all the question's content terms."""
    previous_end = 0
    for match in WORD.finditer(text):
        start, end = match.span()
        excerpt_start = max(0, start - CONTEXT_CODE_POINTS)
        if end <= previous_end or _term(match.group()) not in terms:
            continue
        excerpt_end = min(len(text), end + CONTEXT_CODE_POINTS)
        excerpt = text[excerpt_start:excerpt_end]
        if terms <= {_term(word) for word in WORD.findall(excerpt)}:
            yield start, end
            previous_end = excerpt_end


def automatic_evidence(
    status: RunStatus, rows: tuple[FixtureRun, ...], question: str
) -> SearchReport:
    """Search only the eligible saved rows and disclose any overflow at the dialogue cap."""
    terms = frozenset(_term(word) for word in WORD.findall(question)) - QUERY_WORDS

    def spans(text: str) -> Iterator[tuple[int, int]]:
        """Return no candidates when the question has no searchable terms."""
        return _spans(text, terms) if terms else iter(())

    return collect_evidence(
        status,
        tuple(row.specification for row in rows),
        rows,
        question,
        DEFAULT_SEARCH_LIMIT,
        spans,
    )
