"""Exercise the SSH client boundary with a synthetic transport in the devcontainer."""

import json
from pathlib import Path
from unittest.mock import Mock

import pytest

from soulkiller_text import placement_ssh
from soulkiller_text.extraction_cli import main
from soulkiller_text.model_completion import ModelCompletion
from soulkiller_text.saved_json import encode_saved
from soulkiller_text.worker_completion_type import CompletionClassifier
from soulkiller_text.worker_limits import PlacementTransportLimits

from .dialogue_fixtures import saved_dialogue


@pytest.fixture
def endpoint(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Create an independent ignored profile containing only test data."""
    saved_dialogue(tmp_path)
    monkeypatch.chdir(tmp_path)
    directory = tmp_path / placement_ssh.PROFILE_DIRECTORY
    directory.mkdir()
    (directory / "endpoint.json").write_text('{"host":"192.168.10.20","user":"trial","port":2222}')
    (directory / "identity").write_bytes(b"synthetic test marker")
    (directory / "known_hosts").write_bytes(
        b"soulkiller-placement ssh-ed25519 " + b"A" * 68 + b"\n"
    )
    return directory


def _args(query: str, question: str, language: str) -> list[str]:
    """Build the same explicit invocation a trial operator would use."""
    return [
        "ask",
        "--run-id",
        "example",
        "--profile",
        "inez",
        "--question",
        question,
        "--evidence-query",
        query,
        "--language",
        language,
        "--remote-ssh",
    ]


def _reply(citations: list[str], *, milliseconds: int = 100) -> bytes:
    """Return one independent canonical reply with synthetic runtime metrics."""
    return encode_saved(
        {
            "version": 1,
            "completion": {
                "status": "answer",
                "text": "Je garde une lampe bleue.",
                "citations": citations,
            },
            "metrics": {
                "startup_ms": milliseconds,
                "generation_ms": 200,
                "prompt_tokens": 200,
                "completion_tokens": 25,
                "memory_peak_bytes": 3_000_000_000,
            },
        }
    )


def test_ssh_trial_resolves_local_source_and_reclaims_identity(
    endpoint: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Check the isolated SSH invocation, one approved frame, and local citation output."""
    copies: list[Path] = []

    def transport(
        command: tuple[str, ...],
        request: bytes,
        limits: PlacementTransportLimits,
        classify: CompletionClassifier[ModelCompletion],
    ) -> ModelCompletion:
        """Inspect the transient credential and emulate a successfully verified session."""
        assert command[0:4] == ("/usr/bin/ssh", "-F", "/dev/null", "-T")
        for option in (
            "StrictHostKeyChecking=yes",
            "IdentityAgent=none",
            "ForwardAgent=no",
            "ControlPath=none",
            "ClearAllForwardings=yes",
        ):
            assert option in command
        assert command[-3:] == ("--", "192.168.10.20", "soulkiller-placement-worker-v1")
        key = Path(command[command.index("-i") + 1])
        assert key.read_bytes() == (endpoint / "identity").read_bytes()
        assert key.stat().st_mode & 0o777 == 0o600
        copies.append(key)
        assert set(json.loads(request)) == {"version", "messages", "citation_ids"}
        assert limits.wall_seconds == 180
        return classify(0, None, _reply(["S1"]), "")

    monkeypatch.setattr(placement_ssh, "run_command", transport)

    status = main(_args("lampe bleue", "Quelle lampe gardes-tu ?", "fr"))

    output = capsys.readouterr()
    assert status == 0
    assert "remote_qwen3_4b_trial" in output.out
    assert "PDF page 1" in output.out
    assert "Remote worker metrics:" in output.err
    assert len(copies) == 1
    assert not copies[0].exists()


@pytest.mark.parametrize(
    ("code", "reply", "category"),
    [
        (255, b"", "placement_ssh_failed"),
        (None, b"", "placement_ssh_timeout"),
        (0, _reply(["S1"], milliseconds=170001), "invalid_placement_ssh_reply"),
        (0, _reply(["S9"]), "invalid_model_citations"),
    ],
)
def test_ssh_trial_failure_omits_answer(
    endpoint: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    code: int | None,
    reply: bytes,
    category: str,
) -> None:
    """Reject failed identity/connection, timeout, invalid metrics and bogus citations."""
    transport = Mock(side_effect=lambda _c, _r, _l, classify: classify(code, None, reply, ""))
    monkeypatch.setattr(placement_ssh, "run_command", transport)

    status = main(_args("lampe bleue", "Quelle lampe gardes-tu ?", "fr"))

    output = capsys.readouterr()
    assert status == 1
    transport.assert_called_once()
    assert category in output.err
    assert output.out == ""


def test_no_match_does_not_read_endpoint_or_launch_ssh(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Abstain on no evidence with no configured endpoint and no SSH process."""
    saved_dialogue(tmp_path)
    monkeypatch.chdir(tmp_path)
    transport = Mock()
    monkeypatch.setattr(placement_ssh, "run_command", transport)

    status = main(_args("unmatched-comet", "What do you know about the comet?", "en"))

    assert status == 0
    assert "Backend: not_called" in capsys.readouterr().out
    transport.assert_not_called()


def test_public_destination_cannot_start_ssh(
    endpoint: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Fail closed on a fixture using a non-private destination."""
    (endpoint / "endpoint.json").write_text('{"host":"203.0.113.1","user":"trial","port":22}')
    transport = Mock()
    monkeypatch.setattr(placement_ssh, "run_command", transport)

    status = main(_args("lampe bleue", "Quelle lampe gardes-tu ?", "fr"))

    assert status == 1
    assert "invalid_placement_ssh_profile" in capsys.readouterr().err
    transport.assert_not_called()
