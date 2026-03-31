"""Vault manager task tools."""

import datetime
from typing import Literal

from pydantic_ai import RunContext

from ..notes import Task
from ..vault_manager import VaultManager


def add_task(  # noqa: D417
    ctx: RunContext[VaultManager],
    *,
    project_filename: str,
    filename: str,
    content: str | None = None,
    due: datetime.date | None = None,
    status: Literal["todo", "in_progress", "completed"] | None = None,
) -> None:
    """Create a new task note under a project.

    Args:
        project_filename: Stem of the project note used to look up its project manager.
        filename: Note stem (becomes ``<name>.md``). Use a readable task title: spaces,
            normal capitalization (e.g. ``Set up CI pipeline``), not snake_case or
            all-lowercase.
        content: Optional markdown body stored in the task note.
        due: Optional due date for the task.
        status: Task workflow state: ``todo``, ``in_progress``, or ``completed``;
            ``None`` if unset.

    Raises:
        ValueError: If no project exists for ``project_filename``.
    """
    vm = ctx.deps
    pm = vm.get(project_filename)

    if pm is None:
        raise ValueError(f"Project manager {project_filename} not found")

    pm.add(Task, filename=filename, content=content, due=due, status=status)


def update_task(  # noqa: D417
    ctx: RunContext[VaultManager],
    *,
    project_filename: str,
    filename: str,
    content: str | None = None,
    due: datetime.date | None = None,
    status: Literal["todo", "in_progress", "completed"] | None = None,
) -> None:
    """Update fields on an existing task note.

    Values are merged into the task model via the project manager update path.

    Args:
        project_filename: Stem of the project note used to look up its project manager.
        filename: Stem of the task note to update (same readable-title style as when
            creating).
        content: Markdown body for the task, or ``None``.
        due: Due date for the task, or ``None``.
        status: Task workflow state: ``todo``, ``in_progress``, or ``completed``;
            or ``None``.

    Raises:
        ValueError: If no project exists for ``project_filename``.
    """
    vm = ctx.deps
    pm = vm.get(project_filename)

    if pm is None:
        raise ValueError(f"Project manager {project_filename} not found")

    pm.update(Task, filename=filename, content=content, due=due, status=status)


def delete_task(  # noqa: D417
    ctx: RunContext[VaultManager],
    *,
    project_filename: str,
    filename: str,
) -> None:
    """Delete a task note from a project.

    Args:
        project_filename: Stem of the project note used to look up its project manager.
        filename: Stem of the task note file to remove (must match the note's
            title-style name).

    Raises:
        ValueError: If no project exists for ``project_filename``.
    """
    vm = ctx.deps
    pm = vm.get(project_filename)

    if pm is None:
        raise ValueError(f"Project manager {project_filename} not found")

    pm.delete(Task, filename=filename)
