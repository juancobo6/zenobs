"""People model."""

import pathlib

from .note import Note


class People(Note):
    """Represents people in the vault."""

    def __init__(self, note_path: pathlib.Path) -> None:
        """Initialize a people and load it from the filesystem onto the data model."""
        super().__init__(note_path=note_path)

        self.external: bool | None = None

    def __repr__(self) -> str:
        """Return a string representation of the people."""
        return f"People({self.filename})"

    def __str__(self) -> str:
        """Return a string representation of the people."""
        r = []
        r.append(f"### {self.filename}")
        r.append(f"- **External:** {self.external}")
        r.append(f"- **Content:** {self.content}")
        return "\n".join(r)
