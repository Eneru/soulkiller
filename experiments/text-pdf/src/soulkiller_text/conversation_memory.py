"""Create-only transcript statements and durable suppression markers."""

import os
import re
import unicodedata
from pathlib import Path

from .conversation_reference import ConversationReference
from .dialogue_error import DialogueError
from .memory_directory import memory_directory
from .run_store_frames import encode_frame
from .run_store_io import publish_record, read_payload
from .saved_json import decode_saved, encode_saved

MAX_TURNS = 128
MAX_DIRECTORY_ENTRIES = 3 * MAX_TURNS
MAX_STATEMENT = 240
MAX_LABEL = 40
TURN_ID = re.compile(r"[a-z0-9][a-z0-9_-]{0,39}")
TURN_PREFIX = "turn-"
FORGOT_PREFIX = "forgot-"
FORGOT_MARKER = b"forgotten-v1"


def validate_label(value: str, maximum: int = MAX_LABEL) -> None:
    """Reject blank, oversized and control-bearing speaker labels or statements."""
    if (
        not value.strip()
        or len(value) > maximum
        or any(unicodedata.category(char).startswith("C") for char in value)
    ):
        raise DialogueError("invalid_conversation_text")


def _turn_name(turn_id: str) -> str:
    """Keep operator-provided turn IDs within a single bounded filename."""
    if TURN_ID.fullmatch(turn_id) is None:
        raise DialogueError("invalid_conversation_turn")
    return TURN_PREFIX + turn_id


def _present(root: int, name: str) -> bool:
    """Distinguish a missing leaf from a corrupt or unavailable stored record."""
    try:
        os.stat(name, dir_fd=root, follow_symlinks=False)
    except FileNotFoundError:
        return False
    return True


def _read_turn(root: int, persona: str, turn_id: str) -> ConversationReference:
    """Decode and validate the statement associated with this stable turn ID."""
    fields = decode_saved(read_payload(root, _turn_name(turn_id)))
    speaker, statement = fields.get("speaker"), fields.get("statement")
    if (
        set(fields) != {"speaker", "statement"}
        or not isinstance(speaker, str)
        or not isinstance(statement, str)
    ):
        raise DialogueError("invalid_conversation_record")
    validate_label(speaker)
    validate_label(statement, MAX_STATEMENT)
    return ConversationReference(persona, turn_id, speaker, statement)


def _forgotten(root: int, turn_id: str) -> bool:
    """Fail closed on a malformed marker instead of resurfacing a forgotten turn."""
    name = FORGOT_PREFIX + turn_id
    if not _present(root, name):
        return False
    if read_payload(root, name) != FORGOT_MARKER:
        raise DialogueError("invalid_conversation_record")
    return True


def _turn_ids(root: int) -> list[str]:
    """Bound directory traversal, including scratch entries left after interrupted writes."""
    turns = []
    with os.scandir(root) as entries:
        for index, entry in enumerate(entries, start=1):
            if index > MAX_DIRECTORY_ENTRIES:
                raise DialogueError("conversation_memory_limit")
            if entry.name.startswith(TURN_PREFIX):
                turn = entry.name[len(TURN_PREFIX) :]
                _turn_name(turn)
                turns.append(turn)
    if len(turns) > MAX_TURNS:
        raise DialogueError("conversation_memory_limit")
    return sorted(turns)


def _store_turn(
    root: int, reference: ConversationReference, *, single_active: bool
) -> tuple[ConversationReference, bool]:
    """Resolve replay or record a new turn while the caller owns the directory lock."""
    turn = reference.turn_id
    name = _turn_name(turn)
    if _present(root, name):
        previous = _read_turn(root, reference.persona, turn)
        if previous != reference:
            raise DialogueError("conversation_turn_conflict")
        return previous, not _forgotten(root, turn)
    if _forgotten(root, turn):
        raise DialogueError("invalid_conversation_record")
    turns = _turn_ids(root)
    if single_active:
        for existing in turns:
            if not _forgotten(root, existing):
                return _read_turn(root, reference.persona, existing), True
    if len(turns) >= MAX_TURNS:
        raise DialogueError("conversation_memory_limit")
    payload = encode_saved({"speaker": reference.speaker, "statement": reference.statement})
    publish_record(root, name, encode_frame(payload))
    return reference, True


def capture_turn(
    workspace: Path, reference: ConversationReference, *, style: bool = False
) -> tuple[ConversationReference, bool]:
    """Validate and atomically capture a statement or the sole active style request."""
    _turn_name(reference.turn_id)
    validate_label(reference.speaker)
    validate_label(reference.statement, MAX_STATEMENT)
    with memory_directory(workspace, reference.persona, create=True, style=style) as root:
        if root is None:
            raise DialogueError("conversation_memory_storage_failed")
        return _store_turn(root, reference, single_active=style)


def say(workspace: Path, persona: str, turn: str, speaker: str, statement: str) -> bool:
    """Save a statement and report whether it is active after replay checks."""
    _, active = capture_turn(workspace, ConversationReference(persona, turn, speaker, statement))
    return active


def inspect_turn(
    workspace: Path, persona: str, turn: str, *, forget: bool = False, style: bool = False
) -> tuple[ConversationReference, bool]:
    """Read an original turn or publish its durable suppression marker, idempotently."""
    name = _turn_name(turn)
    with memory_directory(workspace, persona, style=style) as root:
        if root is None or not _present(root, name):
            raise DialogueError("conversation_turn_unavailable")
        reference = _read_turn(root, persona, turn)
        active = not _forgotten(root, turn)
        if forget and active:
            publish_record(root, FORGOT_PREFIX + turn, encode_frame(FORGOT_MARKER))
        return reference, active and not forget


def active_memories(
    workspace: Path, persona: str, *, style: bool = False
) -> tuple[ConversationReference, ...]:
    """Read a consistent bounded snapshot with every suppressed turn excluded."""
    with memory_directory(workspace, persona, style=style) as root:
        if root is None:
            return ()
        return tuple(
            _read_turn(root, persona, turn)
            for turn in _turn_ids(root)
            if not _forgotten(root, turn)
        )
