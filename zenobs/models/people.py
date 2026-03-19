"""People model."""

import pathlib

from .note import Note


class People(Note):
    """Represents people in the vault."""

    def __init__(self, note_path: pathlib.Path) -> None:
        """Initialize a people and load it from the filesystem onto the data model."""
        super().__init__(note_path=note_path)

        self.external: bool | None = None
