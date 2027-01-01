"""Read independent Inez questions in one terminal session."""

from collections.abc import Callable

from .corpus_error import CorpusError
from .dialogue_error import DialogueError
from .run_store_error import RunStoreError


def chat_loop(answer: Callable[[str], str], report_error: Callable[[Exception], None]) -> None:
    """Read until quit or EOF; a failed turn leaves the next question available."""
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
        try:
            print(answer(question), flush=True)
        except (CorpusError, RunStoreError, DialogueError, ValueError) as error:
            report_error(error)
