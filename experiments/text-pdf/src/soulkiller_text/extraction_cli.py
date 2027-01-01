"""Manual extraction and saved-reference commands for the synthetic extraction example."""

import argparse
import sys
from functools import partial
from pathlib import Path

from .answer_display import render_answer
from .answer_result import AnswerResult
from .conversation_cli import memory_arguments, memory_text, statement_text
from .conversation_memory import validate_label
from .corpus_error import CorpusError
from .corpus_fixture import CorpusFixture
from .dialogue import Model, StructuredModel, ask_saved, validate_question
from .dialogue_constants import DIALOGUE_CORPUS, PERSONA_ID
from .dialogue_error import DialogueError
from .extraction_display import render_saved, render_score
from .extraction_scoring import score_extraction
from .fixture_run import FixtureRun
from .local_model import local_completion
from .local_model_profiles import QWEN_1_7B, QWEN_4B
from .manual_cli_constants import CANCELLED, DEFAULT_CORPUS, FAILURE, SUCCESS
from .pdf_corpus_fixture import PdfCorpusFixture
from .placement_client import approved_prompt, simulate_completion
from .placement_ssh import ssh_completion
from .run_status import RunStatus
from .run_store_error import RunStoreError
from .saved_run import run_saved_corpus
from .saved_run_reader import read_saved_evaluation
from .scripted_model import DEMO_CASES, demo_completion
from .search_constants import DEFAULT_SEARCH_LIMIT
from .search_display import render_search
from .search_report import SearchReport
from .source_search import search_evidence, validate_search
from .style_cli import style_arguments, style_text
from .terminal_chat import chat_loop


def _ask_arguments(child: argparse.ArgumentParser) -> None:
    """Expose the approved fixed profile and explicit backend choice."""
    child.add_argument("--profile", choices=(PERSONA_ID,), required=True)
    child.add_argument("--question", required=True)
    child.add_argument("--speaker", help="Interlocutor label for local conversation recall.")
    child.add_argument("--evidence-query", help="Use an explicit literal evidence expression.")
    child.add_argument("--language", choices=("fr", "en"), required=True)
    backend = child.add_mutually_exclusive_group(required=True)
    backend.add_argument(
        "--demo-case",
        choices=DEMO_CASES,
        help="Explicit scripted response; no LLM is called.",
    )
    backend.add_argument(
        "--local-model", action="store_true", help="Run the baseline offline model."
    )
    backend.add_argument(
        "--local-model-structured",
        action="store_true",
        help="Run the offline 1.7B model with application-rendered citations.",
    )
    backend.add_argument(
        "--local-model-4b",
        action="store_true",
        help="Run the offline 4B candidate with application-rendered citations.",
    )

    backend.add_argument(
        "--remote-ssh", action="store_true", help="Run one approved synthetic SSH trial case."
    )
    backend.add_argument(
        "--simulate-remote", action="store_true", help="Run the synthetic placement worker."
    )


def _chat_arguments(child: argparse.ArgumentParser) -> None:
    """Require the saved run, interlocutor and explicit offline model for the session."""
    child.add_argument("--run-id", required=True)
    child.add_argument("--profile", choices=(PERSONA_ID,), required=True)
    child.add_argument("--speaker", required=True)
    child.add_argument("--language", choices=("fr", "en"), required=True)
    child.add_argument("--local-model-4b", action="store_true", required=True)
    child.set_defaults(corpus=DIALOGUE_CORPUS, evidence_query=None, json=False)


def _arguments(arguments: list[str] | None) -> argparse.Namespace:
    """Parse a small explicit interface; argparse handles usage errors before any writes."""
    parser = argparse.ArgumentParser(description="Run and inspect synthetic TXT/PDF extraction.")
    commands = parser.add_subparsers(dest="command", required=True)
    for command in ("run", "show", "score", "search", "ask"):
        child = commands.add_parser(command)
        child.add_argument("--run-id", required=True)
        child.add_argument("--corpus")
        if command != "run":
            child.add_argument("--json", action="store_true")
        if command == "search":
            child.description = (
                "Search a case-sensitive literal substring; no semantic query syntax."
            )
            child.add_argument("--query", required=True, help="Exact case, accents and whitespace.")
            child.add_argument("--limit", type=int, default=DEFAULT_SEARCH_LIMIT)
        if command == "ask":
            _ask_arguments(child)
    memory_arguments(commands.add_parser("memory", help="Manage local conversational statements."))
    style_arguments(commands.add_parser("style", help="Manage the local concise setting."))
    _chat_arguments(commands.add_parser("chat", help="Ask Inez several questions offline."))
    args = parser.parse_args(arguments)
    if args.command == "chat":
        try:
            validate_label(args.speaker)
        except ValueError as error:
            parser.error(str(error))
        return args
    if args.command in ("memory", "style"):
        return args
    if args.corpus is None:
        args.corpus = DIALOGUE_CORPUS if args.command == "ask" else DEFAULT_CORPUS
    if args.command == "ask":
        if args.evidence_query is None and (args.remote_ssh or args.simulate_remote):
            parser.error("--evidence-query is required for placement trial modes")
        if args.speaker is not None and (
            args.remote_ssh or args.simulate_remote or args.evidence_query is not None
        ):
            parser.error("--speaker requires local automatic evidence selection")
        try:
            if args.speaker is not None:
                validate_label(args.speaker)
            validate_question(args.profile, args.question, args.evidence_query, args.language)
        except ValueError as error:
            parser.error(str(error))
    if args.command == "search":
        try:
            validate_search(args.query, args.limit)
        except ValueError as error:
            parser.error(str(error))
    return args


def _render(
    args: argparse.Namespace,
    status: RunStatus | None,
    specifications: tuple[CorpusFixture | PdfCorpusFixture, ...],
    rows: tuple[FixtureRun | None, ...],
) -> str:
    """Dispatch presentation without side effects; all rows were validated before this phase."""
    if args.command == "score":
        return render_score(score_extraction(status, specifications, rows), as_json=args.json)
    if args.command == "search":
        report = search_evidence(status, specifications, rows, args.query, args.limit)
        return render_search(report, as_json=args.json)
    return render_saved(status, rows, as_json=getattr(args, "json", False))


def _announce_evidence(report: SearchReport) -> None:
    """Disclose complete eligible coverage before invoking the model, keeping stdout JSON clean."""
    print(
        f"Evidence: {len(report.coverage)} eligible documents; "
        f"{len(report.matches)} matching passages from the complete saved run.",
        file=sys.stderr,
        flush=True,
    )


def _ask_text(args: argparse.Namespace) -> str:
    """Choose the explicit collaborator and return safe text or JSON."""
    workspace = Path.cwd()
    profile = QWEN_4B if args.local_model_4b else QWEN_1_7B
    local = partial(local_completion, workspace=workspace, profile=profile)
    structured: StructuredModel | None = None
    model: Model | None = None
    if args.local_model:
        model = local
    elif args.local_model_structured or args.local_model_4b:
        structured = local
    elif args.simulate_remote or args.remote_ssh:
        expected = approved_prompt(args.corpus, args.language, args.evidence_query, args.question)
        if args.remote_ssh:
            structured = partial(ssh_completion, workspace=workspace, expected=expected)
        else:
            structured = partial(simulate_completion, expected=expected)
    else:
        model = partial(demo_completion, case=args.demo_case, language=args.language)
    result = _dialogue_answer(
        args,
        workspace,
        args.question,
        model,
        structured=structured,
        use_local_style=args.local_model or args.local_model_structured or args.local_model_4b,
    )

    return render_answer(result, as_json=args.json)


def _dialogue_answer(
    args: argparse.Namespace,
    workspace: Path,
    question: str,
    model: Model | None,
    *,
    structured: StructuredModel | None,
    use_local_style: bool,
) -> AnswerResult:
    """Retrieve and validate one answer with the same evidence rules in ask and chat."""
    return ask_saved(
        workspace,
        args.corpus,
        args.run_id,
        args.profile,
        question,
        args.evidence_query,
        args.language,
        model,
        structured_model=structured,
        on_evidence=_announce_evidence,
        include_memory=args.speaker is not None,
        use_local_style=use_local_style,
    )


def _report_failure(command: str, error: Exception) -> None:
    """Emit the existing redacted diagnostic for a command or a failed chat turn."""
    category = (
        error.category
        if isinstance(error, (CorpusError, RunStoreError, DialogueError))
        else "invalid_saved_run"
    )
    if str(error) == "offline_environment_required":
        category = "Offline container required: launch with --network none --memory 3g --cpus 2."
    label = {"ask": "Dialogue", "chat": "Dialogue", "memory": "Memory", "style": "Style"}.get(
        command, "Extraction"
    )
    if isinstance(error, DialogueError) and error.detail is not None:
        print(f"Citation check: {error.detail}.", file=sys.stderr)
    print(f"{label} failed: {category}", file=sys.stderr)


def _chat(args: argparse.Namespace) -> None:
    """Check that the run is complete before reading questions; inference starts on demand."""
    workspace = Path.cwd()
    status, _, _ = read_saved_evaluation(workspace, args.corpus, args.run_id)
    if status is not RunStatus.COMPLETE:
        raise DialogueError("incomplete_persona_run")
    local = partial(local_completion, workspace=workspace, profile=QWEN_4B)

    def answer(question: str) -> AnswerResult:
        """Retrieve fresh evidence for the resolved question and invoke the model if supported."""
        return _dialogue_answer(
            args, workspace, question, None, structured=local, use_local_style=True
        )

    chat_loop(
        answer,
        partial(_report_failure, "chat"),
        args.language,
        capture=partial(statement_text, workspace, args.profile, args.speaker),
    )


def main(arguments: list[str] | None = None) -> int:
    """Run the selected operation with safe failures and no raw source/path diagnostics."""
    args = _arguments(arguments)
    try:
        if args.command == "memory":
            print(memory_text(Path.cwd(), args))
            return SUCCESS
        if args.command == "style":
            print(style_text(Path.cwd(), args))
            return SUCCESS
        if args.command == "ask":
            print(_ask_text(args))
            return SUCCESS
        if args.command == "chat":
            _chat(args)
            return SUCCESS
        if args.command == "run":
            run_saved_corpus(Path.cwd(), args.corpus, args.run_id)
        status, specifications, rows = read_saved_evaluation(Path.cwd(), args.corpus, args.run_id)
        print(_render(args, status, specifications, rows))
        if args.command == "run":
            print(f"Saved under .soulkiller-local/evaluation/{args.run_id}/")
        if status is RunStatus.CANCELLED:
            return CANCELLED
        return SUCCESS if status is RunStatus.COMPLETE else FAILURE
    except (CorpusError, RunStoreError, DialogueError, ValueError) as error:
        _report_failure(args.command, error)
        return FAILURE
    except KeyboardInterrupt:
        message = (
            "Chat interrupted."
            if args.command == "chat"
            else ("Interrupted; use show to inspect any saved progress.")
        )
        print(message, file=sys.stderr)
        return CANCELLED
