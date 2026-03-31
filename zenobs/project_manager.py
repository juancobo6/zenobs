"""Project manager."""

import functools
import pathlib
from typing import Any

from .notes import Meeting, Note, People, Project, Task


def sync(method: Any) -> Any:
    """Ensure load() runs before and save() runs after the method."""

    @functools.wraps(method)
    def wrapper(self: "ProjectManager", *args: Any, **kwargs: Any) -> Any:
        self.load()
        try:
            return method(self, *args, **kwargs)
        finally:
            self.save()

    return wrapper


class ProjectManager:
    """Represents a project in the vault."""

    def __init__(self, dir_path: pathlib.Path) -> None:
        """Initialize a project and load it from the filesystem onto the data model."""
        self.dir_path: pathlib.Path = dir_path
        self.filename: str = dir_path.stem

        project_path = dir_path / f"{self.filename}.md"
        self.project: Project = Project(note_path=project_path)

        task_dir = self.dir_path / "tasks"
        task_dir.mkdir(parents=True, exist_ok=True)
        self.tasks: list[Task] = [
            Task(note_path=task_path) for task_path in task_dir.glob("*.md")
        ]

        people_dir = self.dir_path / "people"
        people_dir.mkdir(parents=True, exist_ok=True)
        self.people: list[People] = [
            People(note_path=people_path) for people_path in people_dir.glob("*.md")
        ]

        meeting_dir = self.dir_path / "meetings"
        meeting_dir.mkdir(parents=True, exist_ok=True)
        self.meetings: list[Meeting] = [
            Meeting(note_path=meeting_path) for meeting_path in meeting_dir.glob("*.md")
        ]

    def load(self) -> None:
        """Load a project from the filesystem onto the data model."""
        self.project.load()
        [task.load() for task in self.tasks]
        [people.load() for people in self.people]
        [meeting.load() for meeting in self.meetings]

    def save(self) -> None:
        """Save a project to the filesystem."""
        project_link = f"[[{self.filename}/{self.filename}|{self.filename}]]"

        self.project.save()
        [people.save(project_link=project_link) for people in self.people]
        [meeting.save(project_link=project_link) for meeting in self.meetings]
        [task.save(project_link=project_link) for task in self.tasks]

    def __repr__(self) -> str:
        """Return a string representation of the project."""
        return f"ProjectManager({self.dir_path.name})"

    def _list(self, note_type: type[Note]) -> list:
        if note_type == Task:
            return self.tasks
        elif note_type == People:
            return self.people
        elif note_type == Meeting:
            return self.meetings
        else:
            raise ValueError(f"Invalid note type: {note_type}")

    def _path(self, filename: str, note_type: type[Note]) -> pathlib.Path:
        if note_type == Task:
            return self.dir_path / "tasks" / f"{filename}.md"
        elif note_type == People:
            return self.dir_path / "people" / f"{filename}.md"
        elif note_type == Meeting:
            return self.dir_path / "meetings" / f"{filename}.md"
        else:
            raise ValueError(f"Invalid note type: {note_type}")

    def _exists(self, note: Note) -> bool:
        """Check if a note already exists in the project."""
        return any(
            note.filename == actual.filename for actual in self._list(type(note))
        )

    @sync
    def get(self, note_type: type[Note], filename: str) -> Note | None:
        """Get a note from a list by filename."""
        return next((n for n in self._list(note_type) if n.filename == filename), None)

    @sync
    def add(self, note_type: type[Note], filename: str, **kwargs: Any) -> None:
        """Add a note to a list, raising if it already exists."""
        if self.get(note_type, filename):
            raise ValueError(
                f"{note_type.__name__} {filename} "
                f"already exists in project {self.filename}"
            )

        note = note_type(
            note_path=self._path(filename=filename, note_type=note_type),
        )
        note.__dict__.update(kwargs)
        self._list(note_type).append(note)

    @sync
    def update(self, note_type: type[Note], filename: str, **kwargs: Any) -> None:
        """Update a note by filename; attributes in kwargs are written to the note."""
        note = self.get(note_type, filename)
        if note is None:
            raise ValueError(
                f"{note_type.__name__} {filename} not found in project {self.filename}"
            )
        note.__dict__.update(kwargs)

    @sync
    def update_project(self, **kwargs: Any) -> None:
        """Update the project."""
        self.project.__dict__.update(kwargs)

    @sync
    def delete(self, note_type: type[Note], filename: str) -> None:
        """Remove a note by filename from the list and delete its file."""
        note = self.get(note_type, filename)
        if note is None:
            raise ValueError(
                f"{note_type.__name__} {filename} not found in project {self.filename}"
            )
        file_path = self._path(filename=filename, note_type=note_type)
        if file_path.exists():
            file_path.unlink()
        self._list(note_type).remove(note)

    @sync
    def __str__(self) -> str:
        """Return a prompt for the project."""
        r = []
        r.append(f"# Project: {self.filename}")
        r.append(str(self.project))
        r.append("\n")
        r.append("## Tasks")
        [r.append(str(task)) for task in self.tasks]
        r.append("\n")
        r.append("## People")
        [r.append(str(people)) for people in self.people]
        r.append("\n")
        r.append("## Meetings")
        [r.append(str(meeting)) for meeting in self.meetings]
        return "\n".join(r)

    @sync
    def summary(self) -> str:
        """Return a summary of the project."""
        r = []
        r.append(f"# Project: {self.filename}")
        r.append(self.project.summary())
        return "\n".join(r)
