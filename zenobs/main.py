"""Main entry point."""

import argparse
import pathlib

from .agent import cli, process_inbox
from .vault_manager import VaultManager


def main() -> None:
    """Main entry point."""
    parser = argparse.ArgumentParser(prog="zo", description="Zenobs CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser("chat", help="Interactive chat with the agent")
    subparsers.add_parser("inbox", help="Process the inbox with the agent")

    args = parser.parse_args()
    vm = VaultManager(dir_path=pathlib.Path.cwd())

    if args.command == "chat":
        cli(vm=vm)
    else:
        process_inbox(vm=vm)
