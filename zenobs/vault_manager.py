"""Vault manager."""

import functools
import pathlib
from typing import Any

from .inbox_manager import InboxManager
from .notes import People
from .project_manager import ProjectManager, _omit_none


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

    DIR_IGNORE = ["Inbox", "inbox", ".obsidian", "People"]

    def __init__(self, dir_path: pathlib.Path) -> None:
        """Initialize a vault and load it from the filesystem onto the data model."""
        self.dir_path: pathlib.Path = dir_path
        self.projects: list[ProjectManager] = []
        people_dir = self.dir_path / "People"
        people_dir.mkdir(parents=True, exist_ok=True)
        self.people: list[People] = [
            People(note_path=people_path) for people_path in people_dir.glob("*.md")
        ]
        self.inbox: InboxManager = InboxManager(dir_path=self.dir_path)

        for project_dir in self.dir_path.glob("*/"):
            if project_dir.is_dir() and project_dir.stem not in self.DIR_IGNORE:
                self.projects.append(ProjectManager(dir_path=project_dir))

    def load(self) -> None:
        """Load a vault from the filesystem onto the data model."""
        for project in self.projects:
            project.load()
        for person in self.people:
            person.load()

    def save(self) -> None:
        """Save a vault to the filesystem."""
        for project in self.projects:
            project.save()
        for person in self.people:
            person.save()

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
    def get_people(self, filename: str) -> People | None:
        """Get a person in the vault by filename."""
        return next(
            (person for person in self.people if person.filename == filename),
            None,
        )

    @sync
    def add_people(self, filename: str, **kwargs: Any) -> None:
        """Add a person to the vault by filename."""
        if self.get_people(filename):
            raise ValueError(
                f"People {filename} already exists in vault {self.dir_path.name}"
            )

        person = People(note_path=self.dir_path / "People" / f"{filename}.md")
        person.__dict__.update(kwargs)
        self.people.append(person)

    @sync
    def update_people(self, filename: str, **kwargs: Any) -> None:
        """Update a person in the vault by filename."""
        person = self.get_people(filename)
        if person is None:
            raise ValueError(
                f"People {filename} not found in vault {self.dir_path.name}"
            )
        person.__dict__.update(_omit_none(kwargs))

    @sync
    def delete_people(self, filename: str) -> None:
        """Delete a person in the vault by filename."""
        person = self.get_people(filename)
        if person is None:
            raise ValueError(
                f"People {filename} not found in vault {self.dir_path.name}"
            )

        file_path = self.dir_path / "People" / f"{filename}.md"
        if file_path.exists():
            file_path.unlink()
        self.people.remove(person)

    @sync
    def __str__(self) -> str:
        """Return a prompt for the vault."""
        r = []
        if self.projects == [] and self.people == []:
            r.append("No projects in the vault")
        else:
            r.append("# People")
            [r.append(str(person)) for person in self.people]
            r.append("\n")
            [r.append(str(project)) for project in self.projects]
        return "\n\n---\n\n".join(r)

    @sync
    def summary(self) -> str:
        """Return a prompt for the vault."""
        r = []
        [r.append(project.summary()) for project in self.projects]
        return "\n\n".join(r)
