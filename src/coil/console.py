"""The text that a program writes."""


class Console:
    def __init__(self) -> None:
        self.written = ""

    def start(self) -> None:
        """Forget the text of any earlier run."""
        self.written = ""

    def write_character(self, code: int) -> None:
        self.written += chr(code)
