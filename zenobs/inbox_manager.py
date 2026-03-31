"""Inbox template."""

import datetime
import functools
import pathlib
from typing import Any


class InboxEntry:
    """Inbox entry."""

    def __init__(self, content: str, completed: bool) -> None:
        """Initialize the inbox entry."""
        self.content: str = content
        self.completed: bool = completed

    def __repr__(self) -> str:
        """Return a string representation of the inbox entry."""
        return f"InboxEntry({self.content}, {self.completed})"

    def check(self) -> None:
        """Check the inbox entry."""
        self.completed = True


class InboxProject:
    """Inbox project."""

    def __init__(self, filename: str, entries: list[InboxEntry] | None = None) -> None:
        """Initialize the inbox project."""
        self.filename: str = filename
        self.entries: list[InboxEntry] = entries or []

    def __repr__(self) -> str:
        """Return a string representation of the inbox project."""
        return f"InboxProject({self.filename})"

    def __str__(self) -> str:
        """Return a string representation of the inbox project."""
        r = []
        r.append(f"# {self.filename}")
        for entry in self.entries:
            if not entry.completed:
                r.append(f"- {entry.content}")

        return "\n".join(r)

    def get(self, content: str) -> InboxEntry | None:
        """Get an entry from the inbox project by content."""
        return next((entry for entry in self.entries if entry.content == content), None)


def sync(method: Any) -> Any:
    """Sync the inbox project."""

    @functools.wraps(method)
    def wrapper(self: "InboxManager", *args: Any, **kwargs: Any) -> Any:
        self.load()
        try:
            return method(self, *args, **kwargs)
        finally:
            self.save()

    return wrapper


class InboxManager:
    """Inbox manager."""

    def __init__(
        self,
        dir_path: pathlib.Path,
        filename: str = datetime.date.today().strftime("%Y-%m-%d"),
        is_template: bool = False,
    ) -> None:
        """Initialize the inbox."""
        if is_template:
            self.file_path: pathlib.Path = dir_path / "inbox" / "template.md"  # pyright: ignore[reportRedeclaration]
            self.is_template: bool = True  # pyright: ignore[reportRedeclaration]

        else:
            self.file_path: pathlib.Path = dir_path / "inbox" / f"{filename}.md"
            self.template: InboxManager = InboxManager(
                dir_path=dir_path, is_template=True
            )
            self.is_template: bool = False

        self.projects: list[InboxProject] = []
        self.load()

        if not self.is_template:
            self.template.load()

    def __repr__(self) -> str:
        """Return a string representation of the inbox."""
        return f"InboxManager({self.file_path.name})"

    def load(self) -> None:
        """Load the inbox."""
        self.projects = []
        content = self.file_path.read_text(encoding="utf-8")

        parts = content.split("---")
        parts = [part.strip() for part in parts if part.strip()]

        for part in parts:
            project_link = part.split("\n")[0]
            project_filename = project_link.split("|")[1].split("]]")[0]
            project = InboxProject(filename=project_filename)

            entries = part.split("\n")[1:]
            for check_entry in entries:
                completed = False
                if check_entry.startswith("- [x]"):
                    completed = True

                entry = check_entry.replace("- [x] ", "").replace("- [ ] ", "").strip()
                project.entries.append(InboxEntry(content=entry, completed=completed))

            self.projects.append(project)

        if not self.is_template:
            self.template.load()

    def save(self) -> None:
        """Save the inbox."""
        content = ""
        for project in self.projects:
            content += f"[[{project.filename}/{project.filename}|{project.filename}]]\n"
            for entry in project.entries:
                content += f"- [{'x' if entry.completed else ' '}] {entry.content}\n"
            content += "\n"
            content += "---\n\n"
        self.file_path.write_text(content, encoding="utf-8")

        if not self.is_template:
            self.template.save()

    @sync
    def get(self, filename: str) -> InboxProject | None:
        """Get a project from the inbox by filename."""
        return next(
            (project for project in self.projects if project.filename == filename), None
        )

    @sync
    def add(self, filename: str) -> None:
        """Add a project to the inbox."""
        self.projects.append(InboxProject(filename=filename))

        if not self.is_template:
            self.template.add(filename)

    @sync
    def remove(self, filename: str) -> None:
        """Remove a project from the inbox."""
        self.projects = [
            project for project in self.projects if project.filename != filename
        ]

        if not self.is_template:
            self.template.remove(filename)

    @sync
    def check(self, project_filename: str, entry_content: str) -> None:
        """Check an entry in a project."""
        project = self.get(project_filename)

        if project is None:
            raise ValueError(f"Project {project_filename} not found")

        entry = project.get(entry_content)
        if entry is None:
            raise ValueError(f"Entry {entry_content} not found")

        entry.check()

    @sync
    def __str__(self) -> str:
        """Return a string representation of the inbox."""
        r = []
        for project in self.projects:
            r.append(str(project))

        if r == []:
            r.append("No projects in the inbox")
        return "\n\n---\n\n".join(r)
