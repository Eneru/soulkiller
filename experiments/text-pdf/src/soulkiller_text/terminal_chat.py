"""Answer local terminal questions with at most one supported topic in memory."""

from collections.abc import Callable

from .answer_display import render_answer
from .answer_result import AnswerResult
from .chat_follow_up import is_city_follow_up, move_topic
from .corpus_error import CorpusError
from .dialogue_constants import NO_BACKEND
from .dialogue_error import DialogueError
from .run_store_error import RunStoreError


def _clarification(language: str) -> AnswerResult:
    """Ask for the subject without retrieving evidence or invoking inference."""
    text = (
        "De quel déménagement parles-tu ?"
        if language == "fr"
        else "Whose move are you asking about?"
    )
    return AnswerResult("uncertain", text, (), (), NO_BACKEND)


def chat_loop(
    answer: Callable[[str], AnswerResult],
    report_error: Callable[[Exception], None],
    language: str,
) -> None:
    """Reuse a compatible question as a topic and clear it on unsupported turns."""
    topic: str | None = None
    while True:
        try:
            question = input("Inez> ").strip()
        except EOFError:
            print()
            return
        if question == "/quit":
            return
        if not question:
            continue
        effective_question = topic if is_city_follow_up(question, language) else question
        topic = None
        try:
            result = (
                _clarification(language)
                if effective_question is None
                else answer(effective_question)
            )
        except (CorpusError, RunStoreError, DialogueError, ValueError) as error:
            report_error(error)
            continue
        if effective_question is not None:
            topic = move_topic(effective_question, language, result)
        print(render_answer(result, as_json=False), flush=True)
