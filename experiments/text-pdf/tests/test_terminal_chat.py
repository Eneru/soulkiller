"""Exercise the local terminal command with injected model responses."""

import sys
from io import StringIO
from pathlib import Path
from unittest.mock import Mock

import pytest

from soulkiller_text import extraction_cli
from soulkiller_text.conversation_memory import active_memories, say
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
