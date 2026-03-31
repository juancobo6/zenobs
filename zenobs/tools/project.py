"""Vault manager project tools."""

import datetime

from pydantic_ai import RunContext

from ..vault_manager import VaultManager


def add_project(  # noqa: D417
    ctx: RunContext[VaultManager],
    *,
    filename: str,
) -> None:
    """Add a new top-level project directory and project manager to the vault.

    Args:
        filename: Name of the project folder (and project note stem) to create under the
            vault root.
    """
    vm = ctx.deps
    vm.add(filename)


def update_project(  # noqa: D417
    ctx: RunContext[VaultManager],
    *,
    project_filename: str,
    content: str | None = None,
    start: datetime.date | None = None,
    end: datetime.date | None = None,
    context: str | None = None,
) -> None:
    """Update metadata and body on an existing project note.

    Values are merged into the project model via the vault update path.

    Args:
        project_filename: Stem of the project note whose project manager should be
            updated.
        content: Markdown body for the project note, or ``None``.
        start: Project start date, or ``None``.
        end: Project end date, or ``None``.
        context: Short context string used in summaries, or ``None``.

    Raises:
        ValueError: If no project exists for ``project_filename``.
    """
    vm = ctx.deps
    vm.update(project_filename, content=content, start=start, end=end, context=context)
