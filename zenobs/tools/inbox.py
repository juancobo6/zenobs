"""Vault manager inbox tools."""

from pydantic_ai import RunContext

from ..vault_manager import VaultManager


def check_inbox_entry(  # noqa: D417
    ctx: RunContext[VaultManager],
    *,
    project_filename: str,
    entry_content: str,
) -> None:
    """Check an entry in the inbox.

    Args:
        project_filename: Stem of the project note used to look up its project manager.
        entry_content: Content of the entry to check.

    Raises:
        ValueError: If no project exists for ``project_filename``.
    """
    vm = ctx.deps
    vm.inbox.check(project_filename=project_filename, entry_content=entry_content)
