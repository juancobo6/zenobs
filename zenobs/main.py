"""Main entry point."""

import pathlib

from .vault_manager import VaultManager


def main() -> None:
    """Main entry point."""
    vault_path = pathlib.Path.cwd()
    vm = VaultManager(dir_path=vault_path)
    breakpoint()


if __name__ == "__main__":
    main()
