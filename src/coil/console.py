"""The text that a program reads and writes."""

from collections.abc import Iterator

from coil.primitives import character_of


class Console:
    def __init__(self) -> None:
        self.start("")

    def start(self, input_text: str) -> None:
        """Begin a new run, forgetting the text of any earlier one."""
        self.unread: Iterator[str] = iter(input_text)
        self.written: list[str] = []

    def read_character(self) -> int | None:
        character = next(self.unread, None)
        return None if character is None else ord(character)

    def write_character(self, code: int) -> None:
        self.written.append(character_of(code))

    def written_text(self) -> str:
        return "".join(self.written)
