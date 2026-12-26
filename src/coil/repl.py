"""A prompt for trying out COIL: it reads an expression, prints its value, and repeats."""

from collections.abc import Callable

from coil.interpreter import Interpreter
from coil.reader import read_program
from coil.values import to_text

PROMPT = "coil> "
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
            source = read_line(PROMPT)
        except EOFError:
            # Leave the terminal's own prompt at the start of a line.
            write_line("")
            return
        for expression in read_program(source):
            write_line(to_text(interpreter.evaluate(expression, {})))
