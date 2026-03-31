"""Task model."""

import datetime
import pathlib
from typing import Literal

from .note import Note


class Task(Note):
    """Represents a task in the vault."""

    def __init__(self, note_path: pathlib.Path) -> None:
        """Initialize a task and load it from the filesystem onto the data model."""
        super().__init__(note_path=note_path)

        self.due: datetime.date | None = None
        self.status: Literal["todo", "in_progress", "completed"] | None = None

    def __repr__(self) -> str:
        """Return a string representation of the task."""
        return f"Task({self.filename})"

    def __str__(self) -> str:
        """Return a string representation of the task."""
        r = []
        r.append(f"### {self.filename}")
        r.append(f"- **Due:** {self.due}")
        r.append(f"- **Status:** {self.status}")
        r.append(f"- **Content:** {self.content}")
        return "\n".join(r)
