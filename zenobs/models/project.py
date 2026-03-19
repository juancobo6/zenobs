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
