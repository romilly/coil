"""The COIL interpreter, which doubles as the executable specification."""


class Interpreter:
    def run(self, source: str) -> str:
        """Return the printed value of the program's last expression."""
        return str(int(source))
