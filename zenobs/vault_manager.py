"""Vault manager."""

import functools
import pathlib
from typing import Any

from .inbox_manager import InboxManager
from .project_manager import ProjectManager


def sync(method: Any) -> Any:
    """Ensure load() runs before and save() runs after the method."""

    @functools.wraps(method)
    def wrapper(self: "VaultManager", *args: Any, **kwargs: Any) -> Any:
        self.load()
        try:
            return method(self, *args, **kwargs)
        finally:
            self.save()

    return wrapper


class VaultManager:
    """Represents a vault in the filesystem."""

    DIR_IGNORE = ["Inbox", ".obsidian"]

    def __init__(self, dir_path: pathlib.Path) -> None:
        """Initialize a vault and load it from the filesystem onto the data model."""
        self.dir_path: pathlib.Path = dir_path
        self.projects: list[ProjectManager] = []
        self.inbox: InboxManager = InboxManager(dir_path=self.dir_path)

        for project_dir in self.dir_path.glob("*/"):
            if project_dir.is_dir() and project_dir.stem not in self.DIR_IGNORE:
                self.projects.append(ProjectManager(dir_path=project_dir))

    def load(self) -> None:
        """Load a vault from the filesystem onto the data model."""
        for project in self.projects:
            project.load()

    def save(self) -> None:
        """Save a vault to the filesystem."""
        for project in self.projects:
            project.save()

    def __repr__(self) -> str:
        """Return a string representation of the vault."""
        return f"VaultManager({self.dir_path.name})"

    @sync
    def get(self, filename: str) -> ProjectManager | None:
        """Get a project from the vault by filename."""
        return next(
            (project for project in self.projects if project.filename == filename), None
        )

    @sync
    def add(self, filename: str) -> None:
        """Add a project to the vault by filename."""
        self.projects.append(ProjectManager(dir_path=self.dir_path / filename))
        self.inbox.add(filename)

    @sync
    def update(self, filename: str, **kwargs: Any) -> None:
        """Update a project in the vault by filename."""
        project = self.get(filename)
        if project is None:
            raise ValueError(f"Project manager {filename} not found")
        project.update_project(**kwargs)

    @sync
    def __str__(self) -> str:
        """Return a prompt for the vault."""
        r = []
        if self.projects == []:
            r.append("No projects in the vault")
        else:
            [r.append(str(project)) for project in self.projects]
        return "\n\n---\n\n".join(r)

    @sync
    def summary(self) -> str:
        """Return a prompt for the vault."""
        r = []
        [r.append(project.summary()) for project in self.projects]
        return "\n\n".join(r)
