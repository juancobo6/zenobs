"""Main entry point."""

import pathlib

from .project_manager import ProjectManager

if __name__ == "__main__":
    pm = ProjectManager(dir_path=pathlib.Path("zenobs-vault/Another project"))
