"""Base note model."""

import pathlib

import yaml


class Note:
    """Base model for any type of note."""

    def __init__(self, note_path: pathlib.Path) -> None:
        """Initialize a note and load it from the filesystem onto the data model."""
        if not note_path.exists():
            note_path.parent.mkdir(parents=True, exist_ok=True)
            note_path.touch()

        self.dir_path: pathlib.Path = note_path.parent
        self.filename: str = note_path.stem
        self.content: str | None = None

    def load(self) -> None:
        """Load a note from the filesystem onto the data model."""
        note_path = self.dir_path / f"{self.filename}.md"

        text = note_path.read_text(encoding="utf-8")
        if text.startswith("---"):
            _, rest = text.split("---", 1)
            if "---" in rest:
                yaml_str, content = rest.split("---", 1)
                props = yaml.safe_load(yaml_str.strip()) or {}
                content = content.strip()
            else:
                props = {}
                content = rest.strip()
        else:
            props = {}
            content = text.strip()

        props["dir_path"] = note_path.parent
        props["filename"] = note_path.stem
        props["content"] = content

        self.__dict__.update(props)

    def save(self, project_link: str | None = None) -> None:
        """Save a note to the filesystem."""
        properties = self.__dict__.copy()
        for non_property in ["dir_path", "filename", "content"]:
            properties.pop(non_property)

        if project_link:
            properties["project"] = project_link

        text = f"---\n{yaml.dump(properties)}---\n{self.content or ''}"

        file_path = self.dir_path / f"{self.filename}.md"
        file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.write_text(text, encoding="utf-8")
