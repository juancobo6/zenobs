"""Project model."""

import datetime
import pathlib

from .note import Note


class Project(Note):
    """Represents a project note in the vault."""

    def __init__(self, note_path: pathlib.Path) -> None:
        """Initialize a project and load it from the filesystem onto the data model."""
        super().__init__(note_path=note_path)

        self.start: datetime.date | None = None
        self.end: datetime.date | None = None
        self.context: str | None = None

        self.load()

    def __repr__(self) -> str:
        """Return a string representation of the project."""
        return f"Project({self.filename})"

    def __str__(self) -> str:
        """Return a string representation of the project."""
        r = []
        r.append(f"- **Start:** {self.start}")
        r.append(f"- **End:** {self.end}")
        r.append(f"- **Context:** {self.context}")
        r.append(f"- **Content:** {self.content}")
        return "\n".join(r)

    def summary(self) -> str:
        """Return a summary of the project."""
        r = []
        r.append(f"- **Start:** {self.start}")
        r.append(f"- **End:** {self.end}")
        r.append(f"- **Context:** {self.context}")
        return "\n".join(r)
