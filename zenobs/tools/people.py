"""Vault manager people tools."""

from pydantic_ai import RunContext

from ..notes import People
from ..vault_manager import VaultManager


def add_person(  # noqa: D417
    ctx: RunContext[VaultManager],
    *,
    project_filename: str,
    filename: str,
    content: str | None = None,
    external: bool | None = None,
) -> None:
    """Create a new person note under a project.

    Args:
        project_filename: Stem of the project note used to look up its project manager.
        filename: Stem of the person note file to create.
        content: Optional markdown body stored in the person note.
        external: Whether this person is external to your organization, or ``None``.

    Raises:
        ValueError: If no project exists for ``project_filename``.
    """
    vm = ctx.deps
    pm = vm.get(project_filename)

    if pm is None:
        raise ValueError(f"Project manager {project_filename} not found")

    pm.add(People, filename=filename, content=content, external=external)


def update_person(  # noqa: D417
    ctx: RunContext[VaultManager],
    *,
    project_filename: str,
    filename: str,
    content: str | None = None,
    external: bool | None = None,
) -> None:
    """Update fields on an existing person note.

    Values are merged into the person model via the project manager update path.

    Args:
        project_filename: Stem of the project note used to look up its project manager.
        filename: Stem of the person note to update.
        content: Markdown body for the person note, or ``None``.
        external: Whether the person is external, or ``None``.

    Raises:
        ValueError: If no project exists for ``project_filename``.
    """
    vm = ctx.deps
    pm = vm.get(project_filename)

    if pm is None:
        raise ValueError(f"Project manager {project_filename} not found")

    pm.update(People, filename=filename, content=content, external=external)


def delete_person(  # noqa: D417
    ctx: RunContext[VaultManager],
    *,
    project_filename: str,
    filename: str,
) -> None:
    """Delete a person note from a project.

    Args:
        project_filename: Stem of the project note used to look up its project manager.
        filename: Stem of the person note file to remove.

    Raises:
        ValueError: If no project exists for ``project_filename``.
    """
    vm = ctx.deps
    pm = vm.get(project_filename)

    if pm is None:
        raise ValueError(f"Project manager {project_filename} not found")

    pm.delete(People, filename=filename)
