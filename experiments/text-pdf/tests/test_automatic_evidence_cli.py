"""Acceptance cases for asking Inez with only a question and an answer backend."""

import json
from dataclasses import replace
from pathlib import Path
from unittest.mock import Mock

import pytest

from soulkiller_text import extraction_cli
from soulkiller_text.fixture_run import FixtureRun
from soulkiller_text.pdf_page import PdfPage
from soulkiller_text.pdf_worker_result import PdfWorkerResult

from .dialogue_fixtures import completion, saved_dialogue


def _ask(question: str, language: str, backend: str = "--local-model-4b") -> list[str]:
    """Build the standard CLI arguments with no literal evidence expression."""
    return [
        "ask",
        "--run-id",
        "example",
        "--profile",
        "inez",
        "--question",
        question,
        "--language",
        language,
        "--json",
        backend,
    ]


def _single_lamp(row: FixtureRun) -> FixtureRun:
    """Replace the conflict page with unrelated synthetic text for the one-lamp case."""
    if isinstance(row.result, PdfWorkerResult):
        pages = (row.result.pages[0], PdfPage(2, "Un carnet est sur la table."))
        return replace(row, result=replace(row.result, pages=pages))
    return row


def test_rephrased_question_finds_blue_lamp_page(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Resolve the synonym to one exact page and pass only its excerpt to generation."""
    saved_dialogue(tmp_path, change=_single_lamp)
    monkeypatch.chdir(tmp_path)
    backend = Mock(
        return_value=completion(
            {
                "status": "answer",
                "text": "Je garde une lampe bleue.",
                "citations": ["S1"],
            }
        )
    )
    monkeypatch.setattr(extraction_cli, "local_completion", backend)

    status = extraction_cli.main(_ask("Quel éclairage conserves-tu ?", "fr"))

    assert status == 0
    backend.assert_called_once()
    messages, ids = backend.call_args.args
    prompt = json.loads(messages[1]["content"])
    assert ids == ("S1",)
    assert [entry["text"] for entry in prompt["evidence"]] == ["Je garde une lampe bleue."]
    report = json.loads(capsys.readouterr().out)
    assert report["status"] == "answer"
    assert report["citations"] == ["S1"]
    assert report["sources"][0]["page_number"] == 1
    assert report["sources"][0]["excerpt"] == "Je garde une lampe bleue."


def test_conflict_question_preserves_both_pages(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Pass both conflicting observations to the backend and resolve their citations locally."""
    saved_dialogue(tmp_path)
    monkeypatch.chdir(tmp_path)
    answer = "Mes sources divergent sur la couleur de ma lampe."
    backend = Mock(
        return_value=completion(
            {
                "status": "conflict",
                "text": answer,
                "citations": ["S1", "S2"],
            }
        )
    )
    monkeypatch.setattr(extraction_cli, "local_completion", backend)

    status = extraction_cli.main(_ask("De quelle couleur est ta lampe ?", "fr"))

    assert status == 0
    backend.assert_called_once()
    messages, ids = backend.call_args.args
    prompt = json.loads(messages[1]["content"])
    assert ids == ("S1", "S2")
    excerpts = ["Je garde une lampe bleue.", "Je garde une lampe rouge."]
    assert [entry["text"] for entry in prompt["evidence"]] == excerpts
    report = json.loads(capsys.readouterr().out)
    assert report["status"] == "conflict"
    assert report["text"] == answer + " [S1] [S2]"
    assert [source["page_number"] for source in report["sources"]] == [1, 2]
    assert [source["excerpt"] for source in report["sources"]] == excerpts


def test_out_of_corpus_question_abstains_without_inference(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Refuse to infer a birth date from unrelated eligible evidence."""
    saved_dialogue(tmp_path)
    monkeypatch.chdir(tmp_path)
    backend = Mock()
    monkeypatch.setattr(extraction_cli, "local_completion", backend)

    status = extraction_cli.main(_ask("What is your date of birth?", "en"))

    assert status == 0
    backend.assert_not_called()
    report = json.loads(capsys.readouterr().out)
    assert report["status"] == "uncertain"
    assert report["backend"] == "not_called"
    assert report["text"].startswith("I do not know")
    assert report["citations"] == report["sources"] == []


@pytest.mark.parametrize("backend", ["--remote-ssh", "--simulate-remote"])
def test_placement_modes_still_require_literal_query(
    capsys: pytest.CaptureFixture[str],
    backend: str,
) -> None:
    """Keep automatic requests outside the explicit placement trial protocol."""
    with pytest.raises(SystemExit) as failure:
        extraction_cli.main(_ask("De quelle couleur est ta lampe ?", "fr", backend))

    assert failure.value.code == 2
    assert "--evidence-query is required" in capsys.readouterr().err
