"""Context tools."""

from pydantic_ai import RunContext

from ..vault_manager import VaultManager


def vault_context(ctx: RunContext[VaultManager]) -> str:
    """Return a human-readable prompt string describing the whole vault.

    Returns:
        A string built from each project's string representation, separated by dividers.
    """
    vm = ctx.deps
    return str(vm)


def project_context(  # noqa: D417
    ctx: RunContext[VaultManager], *, project_filename: str
) -> str:
    """Return a human-readable prompt string for a single project.

    Args:
        project_filename: Stem of the project note used to resolve its project manager.

    Returns:
        The project manager's string representation for use as context.

    Raises:
        ValueError: If no project exists for ``project_filename``.
    """
    vm = ctx.deps
    pm = vm.get(project_filename)

    if pm is None:
        raise ValueError(f"Project manager {project_filename} not found")

    return str(pm)


def inbox_context(ctx: RunContext[VaultManager]) -> str:
    """Return a human-readable prompt string describing the inbox."""
    vm = ctx.deps
    return str(vm.inbox)
