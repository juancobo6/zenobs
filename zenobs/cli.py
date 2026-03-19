"""Interactive CLI for the Zenobs project manager."""

from __future__ import annotations

import datetime
from pathlib import Path
from typing import Annotated, Any, Literal

import questionary
import typer
from typer import Option

from .commands import NOTE_TYPES, _parse_participants
from .project_manager import ProjectManager

app = typer.Typer(
    help="Interactive menu for Obsidian-style project notes (tasks, people, meetings).",
    add_completion=False,
)

_KEEP = object()


def _blank_to_none(value: str | None) -> str | None:
    if value is None:
        return None
    stripped = value.strip()
    return stripped if stripped else None


def _prompt_date_optional(message: str) -> datetime.date | None | Literal[False]:
    """Return a date, None if skipped, or False if the user cancelled."""
    while True:
        raw = questionary.text(
            f"{message} (YYYY-MM-DD, leave empty to skip)",
            default="",
        ).ask()
        if raw is None:
            return False
        raw = raw.strip()
        if not raw:
            return None
        try:
            return datetime.date.fromisoformat(raw)
        except ValueError:
            typer.secho(
                ("Invalid date. Use ISO format, e.g. 2025-03-19."), fg=typer.colors.RED
            )


def _select_note_kind() -> Literal["task", "people", "meeting"] | None:
    choice = questionary.select(
        "Note type",
        choices=[
            questionary.Choice("Task", value="task"),
            questionary.Choice("People / contact", value="people"),
            questionary.Choice("Meeting", value="meeting"),
        ],
    ).ask()
    return choice  # type: ignore[return-value]


def _select_existing_filename(
    pm: ProjectManager,
    note_kind: Literal["task", "people", "meeting"],
) -> str | None | Literal[False]:
    note_type = NOTE_TYPES[note_kind]
    if note_type.__name__ == "Task":
        names = sorted(t.filename for t in pm.tasks)
        label = "tasks"
    elif note_type.__name__ == "People":
        names = sorted(p.filename for p in pm.people)
        label = "people"
    else:
        names = sorted(m.filename for m in pm.meetings)
        label = "meetings"

    if not names:
        typer.secho(f"No {label} in this project yet.", fg=typer.colors.YELLOW)
        return None

    picked = questionary.select(
        f"Choose a note ({label})",
        choices=names,
    ).ask()
    if picked is None:
        return False
    return picked


def _prompt_add_task() -> dict[str, Any] | None | Literal[False]:
    name = questionary.text(
        "Note name (filename without .md)",
        validate=lambda t: bool(t and str(t).strip()) or "Name is required",
    ).ask()
    if name is None:
        return False
    filename = name.strip()

    content_raw = questionary.text("Content (optional)", default="").ask()
    if content_raw is None:
        return False
    content = _blank_to_none(content_raw)

    due_raw = _prompt_date_optional("Due date")
    if due_raw is False:
        return False
    due: datetime.date | None = due_raw

    status = questionary.select(
        "Status (optional)",
        choices=[
            questionary.Choice("Skip", value="skip"),
            questionary.Choice("Todo", value="todo"),
            questionary.Choice("In progress", value="in_progress"),
            questionary.Choice("Completed", value="completed"),
        ],
    ).ask()
    if status is None:
        return False

    fields: dict[str, Any] = {}
    if content is not None:
        fields["content"] = content
    if due is not None:
        fields["due"] = due
    if status != "skip":
        fields["status"] = status
    return {"filename": filename, "fields": fields}


def _prompt_add_people() -> dict[str, Any] | None | Literal[False]:
    name = questionary.text(
        "Note name (filename without .md)",
        validate=lambda t: bool(t and str(t).strip()) or "Name is required",
    ).ask()
    if name is None:
        return False
    filename = name.strip()

    content_raw = questionary.text("Content (optional)", default="").ask()
    if content_raw is None:
        return False
    content = _blank_to_none(content_raw)

    scope = questionary.select(
        "Visibility",
        choices=[
            questionary.Choice("Internal (default)", value=False),
            questionary.Choice("External", value=True),
        ],
    ).ask()
    if scope is None:
        return False

    fields: dict[str, Any] = {"external": scope}
    if content is not None:
        fields["content"] = content
    return {"filename": filename, "fields": fields}


def _prompt_add_meeting() -> dict[str, Any] | None | Literal[False]:
    name = questionary.text(
        "Note name (filename without .md)",
        validate=lambda t: bool(t and str(t).strip()) or "Name is required",
    ).ask()
    if name is None:
        return False
    filename = name.strip()

    content_raw = questionary.text("Content (optional)", default="").ask()
    if content_raw is None:
        return False
    content = _blank_to_none(content_raw)

    date_raw = _prompt_date_optional("Meeting date")
    if date_raw is False:
        return False
    meeting_date: datetime.date | None = date_raw

    people_raw = questionary.text(
        "Participants (comma-separated, optional)",
        default="",
    ).ask()
    if people_raw is None:
        return False
    people = _parse_participants(_blank_to_none(people_raw))

    fields: dict[str, Any] = {}
    if content is not None:
        fields["content"] = content
    if meeting_date is not None:
        fields["date"] = meeting_date
    if people is not None:
        fields["people"] = people
    return {"filename": filename, "fields": fields}


def _prompt_update_task(filename: str) -> dict[str, Any] | None | Literal[False]:
    content_raw = questionary.text(
        "New content (leave empty to keep existing)",
        default="",
    ).ask()
    if content_raw is None:
        return False
    content = _blank_to_none(content_raw)

    due_raw = _prompt_date_optional("New due date")
    if due_raw is False:
        return False

    status = questionary.select(
        "Status",
        choices=[
            questionary.Choice("Keep unchanged", value=_KEEP),
            questionary.Choice("Todo", value="todo"),
            questionary.Choice("In progress", value="in_progress"),
            questionary.Choice("Completed", value="completed"),
        ],
    ).ask()
    if status is None:
        return False

    fields: dict[str, Any] = {}
    if content is not None:
        fields["content"] = content
    if due_raw is not None:
        fields["due"] = due_raw
    if status is not _KEEP:
        fields["status"] = status
    return {"filename": filename, "fields": fields}


def _prompt_update_people(filename: str) -> dict[str, Any] | None | Literal[False]:
    content_raw = questionary.text(
        "New content (leave empty to keep existing)",
        default="",
    ).ask()
    if content_raw is None:
        return False
    content = _blank_to_none(content_raw)

    scope = questionary.select(
        "Visibility",
        choices=[
            questionary.Choice("Keep unchanged", value=_KEEP),
            questionary.Choice("Internal", value=False),
            questionary.Choice("External", value=True),
        ],
    ).ask()
    if scope is None:
        return False

    fields: dict[str, Any] = {}
    if content is not None:
        fields["content"] = content
    if scope is not _KEEP:
        fields["external"] = scope
    return {"filename": filename, "fields": fields}


def _prompt_update_meeting(filename: str) -> dict[str, Any] | None | Literal[False]:
    content_raw = questionary.text(
        "New content (leave empty to keep existing)",
        default="",
    ).ask()
    if content_raw is None:
        return False
    content = _blank_to_none(content_raw)

    date_raw = _prompt_date_optional("New meeting date")
    if date_raw is False:
        return False

    people_raw = questionary.text(
        "Participants (comma-separated; leave empty to keep existing)",
        default="",
    ).ask()
    if people_raw is None:
        return False
    people = _parse_participants(_blank_to_none(people_raw))

    fields: dict[str, Any] = {}
    if content is not None:
        fields["content"] = content
    if date_raw is not None:
        fields["date"] = date_raw
    if people is not None:
        fields["people"] = people
    return {"filename": filename, "fields": fields}


def _run_add(
    pm: ProjectManager, note_kind: Literal["task", "people", "meeting"]
) -> None:
    note_type = NOTE_TYPES[note_kind]
    if note_kind == "task":
        data = _prompt_add_task()
    elif note_kind == "people":
        data = _prompt_add_people()
    else:
        data = _prompt_add_meeting()

    if data is False or data is None:
        return

    try:
        pm.add(note_type=note_type, filename=data["filename"], **data["fields"])
    except ValueError as e:
        typer.secho(str(e), fg=typer.colors.RED, err=True)
        return
    typer.secho("Created.", fg=typer.colors.GREEN)


def _run_update(
    pm: ProjectManager, note_kind: Literal["task", "people", "meeting"]
) -> None:
    note_type = NOTE_TYPES[note_kind]
    filename = _select_existing_filename(pm, note_kind)
    if filename is False or filename is None:
        return

    if note_kind == "task":
        data = _prompt_update_task(filename)
    elif note_kind == "people":
        data = _prompt_update_people(filename)
    else:
        data = _prompt_update_meeting(filename)

    if data is False or data is None:
        return
    if not data["fields"]:
        typer.secho("No changes entered.", fg=typer.colors.YELLOW)
        return

    try:
        pm.update(note_type=note_type, filename=data["filename"], **data["fields"])
    except ValueError as e:
        typer.secho(str(e), fg=typer.colors.RED, err=True)
        return
    typer.secho("Updated.", fg=typer.colors.GREEN)


def _run_delete(
    pm: ProjectManager, note_kind: Literal["task", "people", "meeting"]
) -> None:
    note_type = NOTE_TYPES[note_kind]
    filename = _select_existing_filename(pm, note_kind)
    if filename is False or filename is None:
        return

    confirm = questionary.confirm(
        f"Delete '{filename}' permanently?",
        default=False,
    ).ask()
    if confirm is None or not confirm:
        return

    try:
        pm.delete(note_type=note_type, filename=filename)
    except ValueError as e:
        typer.secho(str(e), fg=typer.colors.RED, err=True)
        return
    typer.secho("Deleted.", fg=typer.colors.GREEN)


def interactive_loop(project: Path) -> None:
    """Interactive loop for the project manager."""
    pm = ProjectManager(dir_path=project.resolve())

    while True:
        pm.load()
        action = questionary.select(
            "Zenobs — what would you like to do?",
            choices=[
                questionary.Choice("Show project summary", value="print"),
                questionary.Choice("Add a note", value="add"),
                questionary.Choice("Update a note", value="update"),
                questionary.Choice("Delete a note", value="delete"),
                questionary.Separator(),
                questionary.Choice("Exit", value="exit"),
            ],
        ).ask()

        if action is None or action == "exit":
            typer.echo("Goodbye.")
            return

        if action == "print":
            typer.echo(str(pm))
            continue

        kind = _select_note_kind()
        if kind is None:
            continue

        if action == "add":
            _run_add(pm, kind)
        elif action == "update":
            _run_update(pm, kind)
        else:
            _run_delete(pm, kind)


@app.callback(invoke_without_command=True)
def _cli(
    ctx: typer.Context,
    project: Annotated[
        Path | None,
        Option(
            "--project",
            "-P",
            exists=True,
            file_okay=False,
            dir_okay=True,
            resolve_path=True,
            help=(
                "Project directory containing the vault notes "
                "(default: current directory)"
            ),
        ),
    ] = None,
) -> None:
    """Launch the interactive menu (same capabilities as `zo`, with guided prompts)."""
    if project is None:
        project = Path.cwd()

    if ctx.invoked_subcommand is not None:
        return
    try:
        interactive_loop(project)
    except KeyboardInterrupt:
        typer.echo("\nInterrupted.", err=True)
        raise typer.Exit(130) from None


def main() -> None:
    """Main entry point."""
    app()


if __name__ == "__main__":
    app()
