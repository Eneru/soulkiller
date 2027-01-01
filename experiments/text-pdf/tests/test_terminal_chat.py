"""Exercise the local terminal command with injected model responses."""

import sys
from io import StringIO
from pathlib import Path
from unittest.mock import Mock

import pytest

from soulkiller_text import extraction_cli
from soulkiller_text.conversation_memory import active_memories, inspect_turn, say
from soulkiller_text.manual_cli_constants import CANCELLED

from .dialogue_fixtures import completion, saved_dialogue

CHAT = [
    "chat",
    "--run-id",
    "example",
    "--profile",
    "inez",
    "--speaker",
    "Mara",
    "--language",
    "en",
    "--local-model-4b",
]


@pytest.fixture
def local_backend(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Mock:
    """Prepare a fresh saved corpus and replace the offline model with a recording backend."""
    saved_dialogue(tmp_path)
    monkeypatch.chdir(tmp_path)
    backend = Mock()
    monkeypatch.setattr(extraction_cli, "local_completion", backend)
    return backend


def test_three_questions_share_one_session(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    local_backend: Mock,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Show document and memory citations, then abstain without a third model call."""
    say(tmp_path, "inez", "move-001", "Corin", "I moved to Lyon.")
    before = active_memories(tmp_path, "inez")
    local_backend.side_effect = [
        completion({"status": "answer", "text": "I collect paper stars.", "citations": ["S1"]}),
        completion({"status": "answer", "text": "Corin moved to Lyon.", "citations": ["S1"]}),
    ]
    monkeypatch.setattr(
        sys,
        "stdin",
        StringIO(
            "What do you collect?\nWhere did Corin move?\nWhat is your date of birth?\n/quit\n"
        ),
    )

    status = extraction_cli.main(CHAT)

    assert status == 0
    assert local_backend.call_count == 2
    output = capsys.readouterr().out
    assert "I collect paper stars. [S1]\n" in output
    assert "[S1] inez-en" in output
    assert "Corin said: “I moved to Lyon.” [S1]\n" in output
    assert "[S1] Conversation inez, turn move-001" in output
    assert "Backend: not_called\nAnswer status: uncertain" in output
    assert active_memories(tmp_path, "inez") == before


def test_failed_turn_recovers_then_exits_at_eof(
    monkeypatch: pytest.MonkeyPatch,
    local_backend: Mock,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Report a bad citation, skip empty input and answer the next valid question."""
    local_backend.side_effect = [
        completion({"status": "answer", "text": "Untrusted prose.", "citations": ["S2"]}),
        completion({"status": "answer", "text": "I collect paper stars.", "citations": ["S1"]}),
    ]
    monkeypatch.setattr(sys, "stdin", StringIO("What do you collect?\n\nWhat do you collect?\n"))

    status = extraction_cli.main(CHAT)

    assert status == 0
    captured = capsys.readouterr()
    assert "Dialogue failed: invalid_model_citations" in captured.err
    assert "Untrusted prose." not in captured.out
    assert "I collect paper stars. [S1]" in captured.out
    assert local_backend.call_count == 2


def test_interrupt_cancels_the_session(
    monkeypatch: pytest.MonkeyPatch,
    local_backend: Mock,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Return CLI cancellation if the operator interrupts the question prompt."""
    monkeypatch.setattr("builtins.input", Mock(side_effect=KeyboardInterrupt))

    status = extraction_cli.main(CHAT)

    assert status == CANCELLED
    assert "Chat interrupted." in capsys.readouterr().err
    local_backend.assert_not_called()


def test_invalid_speaker_fails_before_reading_input(
    monkeypatch: pytest.MonkeyPatch, local_backend: Mock
) -> None:
    """Reject an invalid speaker label before opening an interactive session."""
    read = Mock()
    monkeypatch.setattr("builtins.input", read)
    args = [*CHAT[:6], " ", *CHAT[7:]]

    with pytest.raises(SystemExit) as failure:
        extraction_cli.main(args)

    assert failure.value.code == 2
    read.assert_not_called()
    local_backend.assert_not_called()


@pytest.mark.parametrize(
    ("language", "first", "follow_up", "attribution"),
    [
        ("en", "Where did Corin move?", "And which city was that?", "Corin said:"),
        ("fr", "Où Corin a-t-il déménagé ?", "Et c\u2019était dans quelle ville ?", "Corin a dit:"),
    ],
)
def test_city_follow_up_reuses_topic_and_retrieves_again(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    local_backend: Mock,
    capsys: pytest.CaptureFixture[str],
    language: str,
    first: str,
    follow_up: str,
    attribution: str,
) -> None:
    """Resolve the same moving topic in either language without carrying generated text."""
    say(tmp_path, "inez", "move-001", "Corin", "I moved to Lyon.")
    local_backend.return_value = completion(
        {"status": "answer", "text": "Corin moved to Lyon.", "citations": ["S1"]}
    )
    monkeypatch.setattr(sys, "stdin", StringIO(f"{first}\n{follow_up}\n/quit\n"))
    args = [*CHAT[:-2], language, CHAT[-1]]

    status = extraction_cli.main(args)

    assert status == 0
    assert local_backend.call_count == 2
    for call in local_backend.call_args_list:
        messages, ids = call.args
        assert first in messages[1]["content"]
        assert ids == ("S1",)
    output = capsys.readouterr().out
    assert output.count(f"{attribution} “I moved to Lyon.” [S1]") == 2
    assert output.count("[S1] Conversation inez, turn move-001") == 2


def test_new_session_asks_for_clarification(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    local_backend: Mock,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """An available memory does not resolve a reference without a session topic."""
    say(tmp_path, "inez", "move-001", "Corin", "I moved to Lyon.")
    monkeypatch.setattr(sys, "stdin", StringIO("And which city was that?\n/quit\n"))

    status = extraction_cli.main(CHAT)

    assert status == 0
    assert "Whose move are you asking about?" in capsys.readouterr().out
    local_backend.assert_not_called()


def test_conflicting_move_does_not_establish_a_topic(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    local_backend: Mock,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Clarify a reference after incompatible accounts instead of choosing one."""
    say(tmp_path, "inez", "move-001", "Corin", "I moved to Lyon.")
    say(tmp_path, "inez", "move-002", "Corin", "I moved to Lille.")
    local_backend.return_value = completion(
        {"status": "conflict", "text": "The sources disagree.", "citations": ["S1", "S2"]}
    )
    turns = "Where did Corin move?\nAnd which city was that?\n/quit\n"
    monkeypatch.setattr(sys, "stdin", StringIO(turns))

    status = extraction_cli.main(CHAT)

    assert status == 0
    output = capsys.readouterr().out
    assert "Answer status: conflict" in output
    assert "Whose move are you asking about?" in output
    local_backend.assert_called_once()


def test_removing_support_before_follow_up_causes_abstention(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    local_backend: Mock,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Recheck active memory after the first answer and suppress a removed turn."""
    say(tmp_path, "inez", "move-001", "Corin", "I moved to Lyon.")
    local_backend.return_value = completion(
        {"status": "answer", "text": "Corin moved to Lyon.", "citations": ["S1"]}
    )
    questions = iter(["Where did Corin move?", "And which city was that?", "/quit"])

    def read_question(prompt: str) -> str:
        """Remove the memory immediately before supplying the referring turn."""
        question = next(questions)
        if question.startswith("And"):
            inspect_turn(tmp_path, "inez", "move-001", forget=True)
        return question

    monkeypatch.setattr("builtins.input", read_question)

    status = extraction_cli.main(CHAT)

    assert status == 0
    output = capsys.readouterr().out
    assert output.count("[S1] Conversation inez, turn move-001") == 1
    assert "I do not know: no matching passage was retrieved." in output
    local_backend.assert_called_once()


def test_say_makes_statement_available_to_the_next_question(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    local_backend: Mock,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Capture literal text under the session speaker, then recall it with one generation."""
    statement = "I moved to Lyon.  "
    monkeypatch.setattr(
        sys, "stdin", StringIO(f"/say move-chat {statement}\nWhere did Mara move?\n/quit\n")
    )
    local_backend.return_value = completion(
        {"status": "answer", "text": "Mara moved to Lyon.", "citations": ["S1"]}
    )

    status = extraction_cli.main(CHAT)

    assert status == 0
    local_backend.assert_called_once()
    output = capsys.readouterr().out
    assert '"turn_id": "move-chat", "active": true' in output
    assert "Mara said: “I moved to Lyon.  ” [S1]" in output
    assert "[S1] Conversation inez, turn move-chat" in output
    assert active_memories(tmp_path, "inez")[0].statement == statement


def test_say_reports_bad_input_and_preserves_a_conflicting_origin(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    local_backend: Mock,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Reject malformed input and a conflicting replay, then accept the next command."""
    say(tmp_path, "inez", "move-chat", "Mara", "I moved to Lyon.")
    before = active_memories(tmp_path, "inez")
    monkeypatch.setattr(
        sys,
        "stdin",
        StringIO(
            "/say move-chat\n/say move-chat I moved to Paris.\n"
            "/say move-chat I moved to Lyon.\n/quit\n"
        ),
    )

    status = extraction_cli.main(CHAT)

    assert status == 0
    captured = capsys.readouterr()
    assert "invalid_chat_statement" in captured.err
    assert "conversation_turn_conflict" in captured.err
    assert '"active": true' in captured.out
    assert active_memories(tmp_path, "inez") == before
    local_backend.assert_not_called()


def test_say_replay_keeps_a_removed_turn_inactive(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    local_backend: Mock,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Confirm existing suppression also applies to the chat command."""
    say(tmp_path, "inez", "move-chat", "Mara", "I moved to Lyon.")
    original, _ = inspect_turn(tmp_path, "inez", "move-chat", forget=True)
    monkeypatch.setattr(
        sys, "stdin", StringIO("/say move-chat I moved to Lyon.\nWhere did Mara move?\n/quit\n")
    )

    status = extraction_cli.main(CHAT)

    assert status == 0
    output = capsys.readouterr().out
    assert '"active": false' in output
    assert "Backend: not_called" in output
    assert "I moved to Lyon." not in output
    assert inspect_turn(tmp_path, "inez", "move-chat") == (original, False)
    local_backend.assert_not_called()
