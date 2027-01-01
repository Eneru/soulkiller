"""Own a confined Linux directory and lock for a short memory operation."""

import os
from collections.abc import Iterator
from contextlib import contextmanager
from fcntl import LOCK_EX, LOCK_NB, flock
from pathlib import Path

from .confined_files import _directory_flags
from .dialogue_error import DialogueError
from .run_store_paths import _workspace, validate_name

MEMORY_NAMESPACE = "conversation-memory-v1"
STYLE_NAMESPACE = "style-memory-v1"


def _open_child(parent: int, name: str, *, create: bool) -> int:
    """Open one directory relative to its parent without following symlinks."""
    if create:
        try:
            os.mkdir(name, 0o700, dir_fd=parent)
        except FileExistsError:
            pass
        else:
            os.fsync(parent)
    return os.open(name, _directory_flags(), dir_fd=parent)


@contextmanager
def memory_directory(
    workspace: Path, persona: str, *, create: bool = False, style: bool = False
) -> Iterator[int | None]:
    """Lock one confined persona namespace; closing its directory fd releases the Linux flock."""
    validate_name(persona)
    namespace = STYLE_NAMESPACE if style else MEMORY_NAMESPACE
    try:
        with _workspace(workspace) as anchor:
            current = os.dup(anchor)
            try:
                for part in (".soulkiller-local", namespace, persona):
                    try:
                        child = _open_child(current, part, create=create)
                    except FileNotFoundError:
                        yield None
                        return
                    previous, current = current, child
                    os.close(previous)
                flock(current, LOCK_EX | LOCK_NB)
                yield current
            finally:
                os.close(current)
    except BlockingIOError:
        raise DialogueError("conversation_memory_busy") from None
    except OSError:
        raise DialogueError("conversation_memory_storage_failed") from None
