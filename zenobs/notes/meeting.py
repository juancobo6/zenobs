"""Meeting model."""

import datetime
import pathlib

from .note import Note


class Meeting(Note):
    """Represents a meeting in the vault."""

    def __init__(self, note_path: pathlib.Path) -> None:
        """Initialize a meeting and load it from the filesystem onto the data model."""
        super().__init__(note_path=note_path)

        self.people: list[str] | None = None
        self.date: datetime.date | None = None

        self.load()

    def __repr__(self) -> str:
        """Return a string representation of the meeting."""
        return f"Meeting({self.filename})"

    def __str__(self) -> str:
        """Return a string representation of the meeting."""
        r = []
        r.append(f"### {self.filename}")
        r.append(f"- **People:** {self.people}")
        r.append(f"- **Date:** {self.date}")
        r.append(f"- **Content:** {self.content}")
        return "\n".join(r)
