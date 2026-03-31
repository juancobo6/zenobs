"""Vault manager meeting tools."""

import datetime

from pydantic_ai import RunContext

from ..notes import Meeting
from ..vault_manager import VaultManager


def add_meeting(  # noqa: D417
    ctx: RunContext[VaultManager],
    *,
    project_filename: str,
    filename: str,
    content: str | None = None,
    date: datetime.date | None = None,
    people: list[str] | None = None,
) -> None:
    """Create a new meeting note under a project.

    Args:
        project_filename: Stem of the project note used to look up its project manager.
        filename: Note stem (becomes ``<name>.md``). Use a readable title: spaces,
            normal capitalization (e.g. ``Q1 Roadmap Review``), not snake_case or
            all-lowercase.
        content: Optional markdown body stored in the meeting note.
        date: Optional date the meeting took place; stored on the meeting model.
        people: Optional list of people names or wiki links associated with the meeting.

    Raises:
        ValueError: If no project exists for ``project_filename``.
    """
    vm = ctx.deps
    pm = vm.get(project_filename)

    if pm is None:
        raise ValueError(f"Project manager {project_filename} not found")

    pm.add(Meeting, filename=filename, content=content, date=date, people=people)


def update_meeting(  # noqa: D417
    ctx: RunContext[VaultManager],
    *,
    project_filename: str,
    filename: str,
    content: str | None = None,
    date: datetime.date | None = None,
    people: list[str] | None = None,
) -> None:
    """Update fields on an existing meeting note.

    Values are merged into the meeting model via the project manager update path.

    Args:
        project_filename: Stem of the project note used to look up its project manager.
        filename: Stem of the meeting note to update (same readable-title style as
            when creating).
        content: Markdown body for the meeting, or ``None``.
        date: Meeting date, or ``None``.
        people: List of people names or links, or ``None``.

    Raises:
        ValueError: If no project exists for ``project_filename``.
    """
    vm = ctx.deps
    pm = vm.get(project_filename)

    if pm is None:
        raise ValueError(f"Project manager {project_filename} not found")

    pm.update(Meeting, filename=filename, content=content, date=date, people=people)


def delete_meeting(  # noqa: D417
    ctx: RunContext[VaultManager],
    *,
    project_filename: str,
    filename: str,
) -> None:
    """Delete a meeting note from a project.

    Args:
        project_filename: Stem of the project note used to look up its project manager.
        filename: Stem of the meeting note file to remove (must match the note's
            title-style name).

    Raises:
        ValueError: If no project exists for ``project_filename``.
    """
    vm = ctx.deps
    pm = vm.get(project_filename)

    if pm is None:
        raise ValueError(f"Project manager {project_filename} not found")

    pm.delete(Meeting, filename=filename)
