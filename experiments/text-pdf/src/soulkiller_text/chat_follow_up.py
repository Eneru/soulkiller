"""Recognize bounded city follow-ups without carrying answer text across turns."""

import re

from .answer_result import AnswerResult

_CITY_FOLLOW_UP = {
    "en": re.compile(r"(?:and )?(?:which|what) city was that[?!.]*", re.IGNORECASE),
    "fr": re.compile(r"(?:et )?c['\u2019]était dans quelle ville\s*[?!.]*", re.IGNORECASE),
}
_NAME = r"[^\W\d_]+(?:[-\u2019'][^\W\d_]+)*"
_MOVE_TOPIC = {
    "en": re.compile(rf"where did {_NAME} move(?: to)?\s*\?", re.IGNORECASE),
    "fr": re.compile(rf"où {_NAME} a-t-(?:il|elle) déménagé\s*\?", re.IGNORECASE),
}


def is_city_follow_up(question: str, language: str) -> bool:
    """Recognize only the supported referring forms so standalone queries pass through."""
    return _CITY_FOLLOW_UP[language].fullmatch(question) is not None


def move_topic(question: str, language: str, result: AnswerResult) -> str | None:
    """Keep the original single-subject move question after an unambiguous supported turn."""
    if result.status == "answer" and len(result.citations) == 1:
        if _MOVE_TOPIC[language].fullmatch(question) is not None:
            return question
    return None
