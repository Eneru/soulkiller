"""Opt-in OpenSSH transport for the reviewed synthetic placement prompts."""

import ipaddress
import re
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from .confined_files import corpus_descriptor, read_confined
from .corpus_error import CorpusError
from .dialogue import Messages
from .dialogue_error import DialogueError
from .local_model_constants import CONTEXT_TOKENS, MEMORY_BYTES, OUTPUT_TOKENS
from .model_completion import ModelCompletion
from .placement_protocol import FRAME_BYTES, VERSION, request_frame
from .saved_json import decode_saved, encode_saved
from .supervise import run_command
from .worker_cleanup_error import WorkerCleanupError
from .worker_limits import PlacementTransportLimits
from .worker_outcome import WorkerOutcome

PROFILE_DIRECTORY = ".soulkiller-local/placement-ssh"
INVALID_PROFILE = "invalid_placement_ssh_profile"
INVALID_REPLY = "invalid_placement_ssh_reply"
SSH_EXECUTABLE = "/usr/bin/ssh"
HOST_ALIAS = "soulkiller-placement"
REMOTE_COMMAND = "soulkiller-placement-worker-v1"
BACKEND = "remote_qwen3_4b_trial"
PRIVATE_NETWORKS = tuple(
    ipaddress.ip_network(cidr) for cidr in ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16")
)
METRIC_BOUNDS = {
    "startup_ms": (0, 170_000),
    "generation_ms": (0, 170_000),
    "prompt_tokens": (1, CONTEXT_TOKENS - OUTPUT_TOKENS),
    "completion_tokens": (1, OUTPUT_TOKENS),
    # Linux charge batching can report a peak slightly above memory.max.
    "memory_peak_bytes": (1, MEMORY_BYTES * 2),
}


def _endpoint(raw: bytes) -> tuple[str, str, str]:
    """Accept an exact private IPv4 destination with a bounded port and account."""
    fields = decode_saved(raw)
    if set(fields) != {"host", "user", "port"}:
        raise ValueError(INVALID_PROFILE)
    host, user, port = fields["host"], fields["user"], fields["port"]
    if (
        not isinstance(host, str)
        or not isinstance(user, str)
        or not re.fullmatch(r"[a-z_][a-z0-9_-]{0,31}", user)
        or type(port) is not int
        or not 1 <= port <= 65535
    ):
        raise ValueError(INVALID_PROFILE)
    address = ipaddress.IPv4Address(host)
    if not any(address in network for network in PRIVATE_NETWORKS):
        raise ValueError(INVALID_PROFILE)
    return str(address), user, str(port)


def _command(host: str, user: str, port: str, files: Path) -> tuple[str, ...]:
    """Construct one shell-free invocation with exact host-key and identity files."""
    return (
        SSH_EXECUTABLE,
        "-F",
        "/dev/null",
        "-T",
        "-o",
        "BatchMode=yes",
        "-o",
        "StrictHostKeyChecking=yes",
        "-o",
        f"HostKeyAlias={HOST_ALIAS}",
        "-o",
        "HostKeyAlgorithms=ssh-ed25519",
        "-o",
        f"UserKnownHostsFile={files / 'known_hosts'}",
        "-o",
        "GlobalKnownHostsFile=/dev/null",
        "-o",
        "UpdateHostKeys=no",
        "-o",
        "IdentityAgent=none",
        "-o",
        "IdentitiesOnly=yes",
        "-o",
        "PreferredAuthentications=publickey",
        "-o",
        "ClearAllForwardings=yes",
        "-o",
        "ForwardAgent=no",
        "-o",
        "ForwardX11=no",
        "-o",
        "ControlMaster=no",
        "-o",
        "ControlPath=none",
        "-o",
        "ConnectionAttempts=1",
        "-o",
        "ConnectTimeout=5",
        "-o",
        "LogLevel=ERROR",
        "-i",
        str(files / "identity"),
        "-p",
        port,
        "-l",
        user,
        "--",
        host,
        REMOTE_COMMAND,
    )


def _read_completion(frame: bytes) -> ModelCompletion:
    """Require one canonical reply with bounded numbers before returning model prose."""
    try:
        if not 0 < len(frame) <= FRAME_BYTES:
            raise ValueError(INVALID_REPLY)
        fields = decode_saved(frame)
        version, metrics, completion = (
            fields.get("version"),
            fields.get("metrics"),
            fields.get("completion"),
        )
        if (
            set(fields) != {"version", "metrics", "completion"}
            or type(version) is not int
            or version != VERSION
            or not isinstance(completion, dict)
            or not isinstance(metrics, dict)
            or set(metrics) != set(METRIC_BOUNDS)
            or encode_saved(fields) != frame
        ):
            raise ValueError(INVALID_REPLY)
        for name, (minimum, maximum) in METRIC_BOUNDS.items():
            value = metrics[name]
            if type(value) is not int or not minimum <= value <= maximum:
                raise ValueError(INVALID_REPLY)
    except ValueError:
        raise DialogueError(INVALID_REPLY) from None
    print("Remote worker metrics:", encode_saved(metrics).decode(), file=sys.stderr)
    return ModelCompletion(encode_saved(completion), "stop", False, BACKEND)


def _classify(
    code: int | None, failure: WorkerOutcome | None, response: bytes, _digest: str
) -> ModelCompletion:
    """Suppress SSH diagnostics and never accept a reply from an unsuccessful session."""
    if failure is WorkerOutcome.TIMEOUT or (failure is None and code is None):
        raise DialogueError("placement_ssh_timeout")
    if failure is not None or code != 0:
        raise DialogueError("placement_ssh_failed")
    return _read_completion(response)


def ssh_completion(
    messages: Messages, ids: tuple[str, ...], *, workspace: Path, expected: str | None
) -> ModelCompletion:
    """Check outbound bytes first, then acquire and clean up dedicated SSH material."""
    frame = request_frame(messages, ids, expected)
    try:
        with corpus_descriptor(workspace, PROFILE_DIRECTORY) as profile:
            host, user, port = _endpoint(read_confined(profile, "endpoint.json", 4096))
            identity = read_confined(profile, "identity", 16384)
            known_hosts = read_confined(profile, "known_hosts", 1024)
        pin = rb"soulkiller-placement ssh-ed25519 [A-Za-z0-9+/]{68}\n"
        if re.fullmatch(pin, known_hosts) is None:
            raise ValueError(INVALID_PROFILE)
        with TemporaryDirectory(prefix="soulkiller-placement-") as directory:
            files = Path(directory)
            # The private directory prevents access before the mode is set.
            (files / "identity").write_bytes(identity)
            (files / "identity").chmod(0o600)
            (files / "known_hosts").write_bytes(known_hosts)
            command = _command(host, user, port, files)
            return run_command(command, frame, PlacementTransportLimits(), _classify)
    except DialogueError:
        raise
    except (CorpusError, OSError, ValueError):
        raise DialogueError(INVALID_PROFILE) from None
    except WorkerCleanupError:
        raise DialogueError("placement_ssh_cleanup_failed") from None
