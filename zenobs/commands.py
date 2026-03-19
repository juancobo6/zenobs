"""CLI for the Zenobs project manager."""

from __future__ import annotations

import argparse
import datetime
import pathlib
import sys
from typing import Any

from .models import Meeting, Note, People, Task
from .project_manager import ProjectManager

NOTE_TYPES: dict[str, type[Note]] = {
    "task": Task,
    "people": People,
    "meeting": Meeting,
}


def _parse_date(value: str) -> datetime.date:
    return datetime.date.fromisoformat(value)


def _parse_optional_date(
    value: str | datetime.date | None,
) -> datetime.date | None:
    if value is None:
        return None
    if isinstance(value, datetime.date):
        return value
    return _parse_date(value)


def _parse_participants(value: str | None) -> list[str] | None:
    if value is None:
        return None
    parts = [p.strip() for p in value.split(",") if p.strip()]
    return parts or None


def _task_fields(
    args: argparse.Namespace,
    *,
    for_update: bool,
) -> dict[str, Any]:
    keys = ("content", "due", "status")
    if not for_update:
        return {k: v for k in keys if (v := getattr(args, k, None)) is not None}
    out: dict[str, Any] = {}
    for k in keys:
        if k not in args:
            continue
        v = getattr(args, k)
        if k == "due" and isinstance(v, str):
            v = _parse_optional_date(v)
        out[k] = v
    return out


def _people_fields(args: argparse.Namespace, *, for_update: bool) -> dict[str, Any]:
    if not for_update:
        return {"content": args.content, "external": args.external}

    out: dict[str, Any] = {}
    if "content" in args:
        out["content"] = args.content
    if "people_external" in args:
        out["external"] = args.people_external
    return out


def _meeting_fields(
    args: argparse.Namespace,
    *,
    for_update: bool,
) -> dict[str, Any]:
    if not for_update:
        return {
            "content": args.content,
            "date": _parse_optional_date(args.date),
            "people": _parse_participants(args.people),
        }
    out: dict[str, Any] = {}
    if "content" in args:
        out["content"] = args.content
    if "date" in args:
        out["date"] = args.date
    if "people" in args:
        out["people"] = _parse_participants(args.people)
    return out


def _add_task_parser(p: Any) -> None:
    sp = p.add_parser("task", help="Add a task note")
    sp.add_argument("filename", help="Note name (without .md)")
    sp.add_argument("--content", "-c", default=None)
    sp.add_argument("--due", "-d", type=_parse_date, default=None)
    sp.add_argument(
        "--status",
        "-s",
        choices=["todo", "in_progress", "completed"],
        default=None,
    )


def _add_people_parser(p: Any) -> None:
    sp = p.add_parser("people", help="Add a people note")
    sp.add_argument("filename", help="Note name (without .md)")
    sp.add_argument("--content", "-c", default=None)
    g = sp.add_mutually_exclusive_group()
    g.add_argument(
        "--external",
        action="store_true",
        help="Mark as external (default: internal)",
    )
    g.add_argument("--internal", action="store_true", help="Mark as internal")


def _add_meeting_parser(p: Any) -> None:
    sp = p.add_parser("meeting", help="Add a meeting note")
    sp.add_argument("filename", help="Note name (without .md)")
    sp.add_argument("--content", "-c", default=None)
    sp.add_argument("--date", type=_parse_date, default=None)
    sp.add_argument(
        "--people",
        "-p",
        default=None,
        metavar="NAMES",
        help="Comma-separated participant names",
    )


def _update_task_parser(p: Any) -> None:
    sp = p.add_parser("task", help="Update a task note")
    sp.add_argument("filename", help="Note name (without .md)")
    sp.add_argument("--content", "-c", default=argparse.SUPPRESS)
    sp.add_argument("--due", "-d", default=argparse.SUPPRESS)
    sp.add_argument(
        "--status",
        "-s",
        choices=["todo", "in_progress", "completed"],
        default=argparse.SUPPRESS,
    )


def _update_people_parser(p: Any) -> None:
    sp = p.add_parser("people", help="Update a people note")
    sp.add_argument("filename", help="Note name (without .md)")
    sp.add_argument("--content", "-c", default=argparse.SUPPRESS)
    g = sp.add_mutually_exclusive_group()
    g.add_argument(
        "--external",
        dest="people_external",
        action="store_const",
        const=True,
        default=argparse.SUPPRESS,
    )
    g.add_argument(
        "--internal",
        dest="people_external",
        action="store_const",
        const=False,
        default=argparse.SUPPRESS,
    )


def _update_meeting_parser(p: Any) -> None:
    sp = p.add_parser("meeting", help="Update a meeting note")
    sp.add_argument("filename", help="Note name (without .md)")
    sp.add_argument("--content", "-c", default=argparse.SUPPRESS)
    sp.add_argument("--date", type=_parse_date, default=argparse.SUPPRESS)
    sp.add_argument(
        "--people",
        "-p",
        default=argparse.SUPPRESS,
        metavar="NAMES",
        help="Comma-separated participant names",
    )


def _delete_parser(p: Any) -> None:
    for name, help_text in (
        ("task", "Delete a task note"),
        ("people", "Delete a people note"),
        ("meeting", "Delete a meeting note"),
    ):
        sp = p.add_parser(name, help=help_text)
        sp.add_argument("filename", help="Note name (without .md)")


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="zenobs",
        description="Manage Obsidian-style project notes (tasks, people, meetings).",
    )
    parser.add_argument(
        "--project",
        "-P",
        type=pathlib.Path,
        default=pathlib.Path.cwd(),
        metavar="DIR",
        help=(
            "Project directory containing the vault notes (default: current directory)"
        ),
    )

    sub = parser.add_subparsers(dest="command", required=True)

    add = sub.add_parser("add", help="Create a note")
    add_sub = add.add_subparsers(dest="note_kind", required=True)
    _add_task_parser(add_sub)
    _add_people_parser(add_sub)
    _add_meeting_parser(add_sub)

    update = sub.add_parser("update", help="Update fields on an existing note")
    update_sub = update.add_subparsers(dest="note_kind", required=True)
    _update_task_parser(update_sub)
    _update_people_parser(update_sub)
    _update_meeting_parser(update_sub)

    delete = sub.add_parser("delete", help="Remove a note from the project")
    delete_sub = delete.add_subparsers(dest="note_kind", required=True)
    _delete_parser(delete_sub)

    sub.add_parser("print", help="Print a summary of the project")

    return parser


def main(argv: list[str] | None = None) -> None:
    """Main entry point."""
    parser = _build_parser()
    args = parser.parse_args(argv)
    pm = ProjectManager(dir_path=args.project.resolve())

    try:
        if args.command == "print":
            print(pm)  # noqa: T201
            return

        note_type = NOTE_TYPES[args.note_kind]

        if args.command == "add":
            if args.note_kind == "task":
                fields = _task_fields(args, for_update=False)
            elif args.note_kind == "people":
                fields = _people_fields(args, for_update=False)
            else:
                fields = _meeting_fields(args, for_update=False)

            pm.add(note_type=note_type, filename=args.filename, **fields)

        elif args.command == "update":
            if args.note_kind == "task":
                fields = _task_fields(args, for_update=True)
            elif args.note_kind == "people":
                fields = _people_fields(args, for_update=True)
            else:
                fields = _meeting_fields(args, for_update=True)

            pm.update(note_type=note_type, filename=args.filename, **fields)

        elif args.command == "delete":
            pm.delete(note_type=note_type, filename=args.filename)

    except ValueError as e:
        print(e, file=sys.stderr)  # noqa: T201
        sys.exit(1)


if __name__ == "__main__":
    main()
