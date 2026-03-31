"""Vault manager people tools."""

from pydantic_ai import RunContext

from ..vault_manager import VaultManager


def add_people(  # noqa: D417
    ctx: RunContext[VaultManager],
    *,
    filename: str,
    content: str | None = None,
    external: bool | None = None,
) -> None:
    """Create a new person note in the vault.

    Args:
        filename: Stem of the person note file to create.
        content: Optional markdown body stored in the person note.
        external: Whether this person is external to your organization, or ``None``.
    """
    vm = ctx.deps
    vm.add_people(filename=filename, content=content, external=external)


def update_people(  # noqa: D417
    ctx: RunContext[VaultManager],
    *,
    filename: str,
    content: str | None = None,
    external: bool | None = None,
) -> None:
    """Update fields on an existing person note.

    Values are merged into the person model via the vault manager update path.

    Args:
        filename: Stem of the person note to update.
        content: Markdown body for the person note, or ``None``.
        external: Whether the person is external, or ``None``.
    """
    vm = ctx.deps
    vm.update_people(filename=filename, content=content, external=external)


def delete_people(  # noqa: D417
    ctx: RunContext[VaultManager],
    *,
    filename: str,
) -> None:
    """Delete a person note from the vault.

    Args:
        filename: Stem of the person note file to remove.
    """
    vm = ctx.deps
    vm.delete_people(filename=filename)
