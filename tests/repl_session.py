"""Stands in for someone at a terminal who is using the REPL."""

from coil.repl import repl

CONTROL_C = "^C"


class Session:
    """Types some lines, and keeps everything that would be on the screen."""

    def __init__(self, typed: list[str]) -> None:
        self.typed = iter(typed)
        self.screen: list[str] = []

    def read_line(self, prompt: str) -> str:
        line = next(self.typed, None)
        if line is None:
            raise EOFError
        self.screen.append(prompt + line)
        if line == CONTROL_C:
            raise KeyboardInterrupt
        return line

    def write_line(self, line: str) -> None:
        self.screen.append(line)


def screen_after(*typed: str) -> list[str]:
    """Return the lines on the screen, leaving out the welcome and the goodbye."""
    session = Session(list(typed))
    repl(session.read_line, session.write_line)
    return session.screen[1:-1]
