"""Check the explicit style lifecycle and its effect on local model requests."""

import json
from pathlib import Path
from unittest.mock import Mock

import pytest

from soulkiller_text import extraction_cli

from .dialogue_fixtures import completion, run_dialogue_process, saved_dialogue

STYLE = ["style", "enable", "--profile", "inez", "--turn-id", "style-001"]
REQUEST = "Please keep replies concise. This original wording is provenance."
ENABLE = [*STYLE, "--speaker", "Mara", "--text", REQUEST]
ASK = [
    "ask",
    "--run-id",
    "example",
    "--profile",
    "inez",
    "--speaker",
    "Corin",
    "--question",
    "Je garde une lampe bleue ?",
    "--language",
    "fr",
    "--local-model-4b",
    "--json",
]
STYLE_INSTRUCTION = "Keep the reply concise"


@pytest.fixture
def model(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Mock:
    """Open independent synthetic evidence and replace local generation with a recorded reply."""
    saved_dialogue(tmp_path)
    backend = Mock(
        return_value=completion(
            {"status": "answer", "text": "Je garde une lampe bleue.", "citations": ["S1"]}
        )
    )
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(extraction_cli, "local_completion", backend)
    return backend


def test_style_applies_to_another_speaker_after_restart(
    tmp_path: Path, model: Mock, capsys: pytest.CaptureFixture[str]
) -> None:
    """Apply the fixed phrasing instruction while keeping provenance outside the prompt."""
    receipt = run_dialogue_process(tmp_path, ENABLE)

    status = extraction_cli.main(ASK)

    assert status == 0
    assert receipt["active"] is True
    assert receipt["speaker"] == "Mara"
    assert receipt["request"] == REQUEST
    messages, citations = model.call_args.args
    assert STYLE_INSTRUCTION in messages[0]["content"]
    assert REQUEST not in str(messages)
    assert citations == ("S1",)
    assert json.loads(capsys.readouterr().out)["text"] == "Je garde une lampe bleue. [S1]"


def test_replayed_style_stays_inactive(tmp_path: Path, model: Mock) -> None:
    """Preserve origin and omit the instruction after forget and replay across processes."""
    run_dialogue_process(tmp_path, ENABLE)
    removed = run_dialogue_process(tmp_path, ["style", "forget", *STYLE[2:]])

    replay = run_dialogue_process(tmp_path, ENABLE)
    status = extraction_cli.main(ASK)

    assert status == 0
    assert removed == replay
    assert replay["active"] is False
    assert replay["request"] == REQUEST
    messages, _ = model.call_args.args
    assert STYLE_INSTRUCTION not in messages[0]["content"]


def test_enable_keeps_the_existing_origin(tmp_path: Path) -> None:
    """A distinct request while active returns the original change and does not replace it."""
    original = run_dialogue_process(tmp_path, ENABLE)

    duplicate = run_dialogue_process(
        tmp_path, [*ENABLE[:5], "style-002", "--speaker", "Corin", "--text", "Be brief."]
    )

    assert duplicate == original
    assert run_dialogue_process(tmp_path, ["style", "show", *STYLE[2:]]) == original


def test_ordinary_statement_never_activates_style(tmp_path: Path, model: Mock) -> None:
    """The conversation memory namespace cannot enable a speaking style."""
    run_dialogue_process(tmp_path, ["memory", "say", *ENABLE[2:]])

    status = extraction_cli.main(ASK)

    assert status == 0
    messages, _ = model.call_args.args
    assert STYLE_INSTRUCTION not in messages[0]["content"]


def test_new_turn_can_enable_style_after_removal(tmp_path: Path) -> None:
    """A fresh explicit request can activate the setting after the old turn is suppressed."""
    run_dialogue_process(tmp_path, ENABLE)
    run_dialogue_process(tmp_path, ["style", "forget", *STYLE[2:]])

    receipt = run_dialogue_process(
        tmp_path, [*ENABLE[:5], "style-002", "--speaker", "Corin", "--text", "Be brief."]
    )

    assert receipt["active"] is True
    assert receipt["turn_id"] == "style-002"
    assert receipt["speaker"] == "Corin"
