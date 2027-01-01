"""Manage the single explicit concise setting in its own local namespace."""

import argparse
import json
from pathlib import Path

from .conversation_memory import capture_turn, inspect_turn
from .conversation_reference import ConversationReference
from .dialogue_constants import PERSONA_ID

SETTING = "concise"


def style_arguments(parser: argparse.ArgumentParser) -> None:
    """Parse explicit style operations, requiring the original request on enable."""
    actions = parser.add_subparsers(dest="style_action", required=True)
    for action in ("enable", "show", "forget"):
        command = actions.add_parser(action)
        command.add_argument("--profile", choices=(PERSONA_ID,), required=True)
        command.add_argument("--turn-id", required=True)
        if action == "enable":
            command.add_argument("--speaker", required=True)
            command.add_argument("--text", required=True)


def style_text(workspace: Path, args: argparse.Namespace) -> str:
    """Return the active or retained style origin, including the actual turn on a duplicate."""
    if args.style_action == "enable":
        requested = ConversationReference(args.profile, args.turn_id, args.speaker, args.text)
        reference, active = capture_turn(workspace, requested, style=True)
    else:
        reference, active = inspect_turn(
            workspace, args.profile, args.turn_id, forget=args.style_action == "forget", style=True
        )
    return json.dumps(
        {
            "setting": SETTING,
            "active": active,
            "persona": reference.persona,
            "turn_id": reference.turn_id,
            "speaker": reference.speaker,
            "request": reference.statement,
        },
        ensure_ascii=True,
    )
