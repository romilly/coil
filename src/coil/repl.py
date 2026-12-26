"""A prompt for trying out COIL: it reads an expression, prints its value, and repeats."""

from collections.abc import Callable

from coil.interpreter import Interpreter
from coil.mistakes import Mistake
from coil.reader import is_unfinished, read_program
from coil.values import to_text

PROMPT = "coil> "
# This is the same width, so that the lines of a function stay lined up.
CARRY_ON = "  ... "
WELCOME = "COIL. Type an expression, or press Ctrl-D to leave."


def repl(
    read_line: Callable[[str], str] = input,
    write_line: Callable[[str], None] = print,
) -> None:
    """Run until the end of the input. The tests replace the keyboard and screen."""
    interpreter = Interpreter()
    write_line(WELCOME)
    while True:
        try:
            source = read_entry(read_line)
        except EOFError:
            # Leave the terminal's own prompt at the start of a line.
            write_line("")
            return
        try:
            for expression in read_program(source):
                write_line(to_text(interpreter.evaluate(expression, {})))
        except Mistake as mistake:
            write_line(f"error: {mistake}")
        except RecursionError:
            write_line("error: too many calls inside one another")


def read_entry(read_line: Callable[[str], str]) -> str:
    """Read lines until every bracket is closed. An empty line abandons the entry."""
    source = read_line(PROMPT)
    while is_unfinished(source):
        line = read_line(CARRY_ON)
        if not line.strip():
            return ""
        source += "\n" + line
    return source
