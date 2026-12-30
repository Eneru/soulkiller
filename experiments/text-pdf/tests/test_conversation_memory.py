"""Exercise memory across process restarts and check its saved scope and failure paths."""

import json
import os
import subprocess
import sys
from pathlib import Path
from unittest.mock import Mock

import pytest

from soulkiller_text import extraction_cli
from soulkiller_text.conversation_memory import active_memories, say
from soulkiller_text.dialogue_error import DialogueError

from .dialogue_fixtures import completion, saved_dialogue

SAY = [
    "memory",
    "say",
    "--profile",
    "inez",
    "--turn-id",
    "move-001",
    "--speaker",
    "Corin",
    "--text",
    "I moved to Lyon.",
]
ASK = [
    "ask",
    "--run-id",
    "example",
    "--profile",
    "inez",
    "--speaker",
    "Mara",
    "--question",
    "Where did Corin move?",
    "--language",
    "en",
    "--json",
]


def _process(workspace: Path, args: list[str]) -> dict[str, object]:
    """Start an independent Python process and decode its safe JSON receipt."""
    source = Path(__file__).resolve().parents[1] / "src"
    result = subprocess.run(
        [sys.executable, "-m", "soulkiller_text", *args],
        cwd=workspace,
        env={**os.environ, "PYTHONPATH": str(source)},
        check=True,
        capture_output=True,
        timeout=15,
    )
    output: dict[str, object] = json.loads(result.stdout)
    return output


def test_recall_after_restart_resolves_corin_statement(tmp_path: Path) -> None:
    """Let Mara recall Corin's explicit statement across independent CLI processes."""
    saved_dialogue(tmp_path)
    assert _process(tmp_path, SAY)["active"] is True

    report = _process(tmp_path, [*ASK, "--demo-case", "corin-move"])

    assert report["status"] == "answer"
    assert report["text"] == "Corin told me he moved to Lyon. [S1]"
    assert report["sources"] == [
        {
            "persona": "inez",
            "turn_id": "move-001",
            "speaker": "Corin",
            "statement": "I moved to Lyon.",
            "kind": "conversation",
        }
    ]
    assert len(active_memories(tmp_path, "inez")) == 1
    assert active_memories(tmp_path, "other-persona") == ()


def test_replaying_deleted_turn_preserves_origin_without_recall(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Replay the same turn after restart and ensure no removed evidence reaches inference."""
    saved_dialogue(tmp_path)
    _process(tmp_path, SAY)
    receipt = _process(tmp_path, ["memory", "forget", "--profile", "inez", "--turn-id", "move-001"])
    assert receipt["active"] is False
    backend = Mock()
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(extraction_cli, "local_completion", backend)

    replay = _process(tmp_path, SAY)
    result = extraction_cli.main([*ASK, "--local-model-4b"])

    assert replay["active"] is False
    assert result == 0
    report = json.loads(capsys.readouterr().out)
    assert report["backend"] == "not_called"
    assert report["sources"] == []
    backend.assert_not_called()
    original = _process(tmp_path, ["memory", "show", "--profile", "inez", "--turn-id", "move-001"])
    assert original == {
        "persona": "inez",
        "turn_id": "move-001",
        "active": False,
        "origin": {
            "persona": "inez",
            "turn_id": "move-001",
            "speaker": "Corin",
            "statement": "I moved to Lyon.",
            "kind": "conversation",
        },
    }


def test_changed_replay_cannot_replace_the_original(tmp_path: Path) -> None:
    """Reject duplicate turn identifiers carrying different content."""
    say(tmp_path, "inez", "move-001", "Corin", "I moved to Lyon.")

    with pytest.raises(DialogueError, match="conversation_turn_conflict"):
        say(tmp_path, "inez", "move-001", "Corin", "I moved to Lille.")

    assert active_memories(tmp_path, "inez")[0].statement == "I moved to Lyon."


def test_storage_symlink_cannot_escape_workspace(tmp_path: Path) -> None:
    """Reject a substituted local namespace before publishing any statements."""
    workspace = tmp_path / "workspace"
    workspace.mkdir()
    target = tmp_path / "outside"
    target.mkdir()
    (workspace / ".soulkiller-local").symlink_to(target, target_is_directory=True)

    with pytest.raises(DialogueError, match="conversation_memory_storage_failed"):
        say(workspace, "inez", "move-001", "Corin", "I moved to Lyon.")

    assert list(target.iterdir()) == []


@pytest.mark.parametrize("text", ["   ", "a" * 241, "line\nnext"])
def test_invalid_statement_creates_no_memory_directory(tmp_path: Path, text: str) -> None:
    """Reject blank, oversized and control-bearing statements before writing."""
    with pytest.raises(DialogueError, match="invalid_conversation_text"):
        say(tmp_path, "inez", "turn", "Corin", text)

    assert not (tmp_path / ".soulkiller-local").exists()


def test_generated_claim_and_question_never_enter_memory(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Only explicit statement input writes memories, even when generation invents a claim."""
    saved_dialogue(tmp_path)
    say(tmp_path, "inez", "move-001", "Corin", "I moved to Lyon.")
    before = active_memories(tmp_path, "inez")
    backend = Mock(
        return_value=completion(
            {
                "status": "answer",
                "text": "Corin told me he moved to Mars.",
                "citations": ["S1"],
            }
        )
    )
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(extraction_cli, "local_completion", backend)

    status = extraction_cli.main([*ASK, "--local-model-4b"])

    assert status == 0
    backend.assert_called_once()
    messages, ids = backend.call_args.args
    assert ids == ("S1",)
    assert json.loads(messages[1]["content"])["evidence"] == [
        {
            "id": "S1",
            "kind": "conversation",
            "speaker": "Corin",
            "text": "I moved to Lyon.",
        }
    ]
    assert "Mars" in capsys.readouterr().out
    assert active_memories(tmp_path, "inez") == before
