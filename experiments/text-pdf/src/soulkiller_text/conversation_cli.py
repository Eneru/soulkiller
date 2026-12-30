"""Explicit local statement input and manager operations for the Inez trial."""

import argparse
import json
from dataclasses import asdict
from pathlib import Path

from .conversation_memory import inspect_turn, say
from .dialogue_constants import PERSONA_ID


def memory_arguments(parser: argparse.ArgumentParser) -> None:
    """Expose stable turn IDs and separate statement input from questions."""
    actions = parser.add_subparsers(dest="memory_action", required=True)
    for action in ("say", "show", "forget"):
        command = actions.add_parser(action)
        command.add_argument("--profile", choices=(PERSONA_ID,), required=True)
        command.add_argument("--turn-id", required=True)
        if action == "say":
            command.add_argument("--speaker", required=True)
            command.add_argument("--text", required=True)


def memory_text(workspace: Path, args: argparse.Namespace) -> str:
    """Apply one local operation and serialize a receipt with escaped text."""
    turn, persona = args.turn_id, args.profile
    payload: dict[str, object] = {"persona": persona, "turn_id": turn}
    if args.memory_action == "say":
        payload["active"] = say(workspace, persona, turn, args.speaker, args.text)
    else:
        reference, active = inspect_turn(
            workspace, persona, turn, forget=args.memory_action == "forget"
        )
        payload["active"] = active
        if args.memory_action == "show":
            payload["origin"] = asdict(reference)
    return json.dumps(payload, ensure_ascii=True)
