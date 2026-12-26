"""A prompt for trying out COIL: it reads an expression, prints its value, and repeats."""

from collections.abc import Callable

from coil.interpreter import Interpreter
from coil.mistakes import Mistake
from coil.reader import Expression, is_unfinished, read_program
from coil.values import Value, to_text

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
            respond(interpreter, read_entry(read_line), write_line)
        except EOFError:
            # Leave the terminal's own prompt at the start of a line.
            write_line("")
            return
        except KeyboardInterrupt:
            write_line("")


def respond(
    interpreter: Interpreter, source: str, write_line: Callable[[str], None]
) -> None:
    """Print the value of each expression, or explain what is wrong with one."""
    try:
        for expression in read_program(source):
            write_line(to_text(evaluate(interpreter, expression, write_line)))
    except Mistake as mistake:
        write_line(f"error: {mistake}")
    except RecursionError:
        write_line("error: too many calls inside one another")
    except KeyboardInterrupt:
        # The terminal has just shown ^C, so begin a new line.
        write_line("")
        write_line("stopped")


def evaluate(
    interpreter: Interpreter, expression: Expression, write_line: Callable[[str], None]
) -> Value:
    """Find the value of an expression, and print any text that it writes."""
    interpreter.console.start("")
    try:
        return interpreter.evaluate(expression, {})
    finally:
        written = interpreter.console.written_text()
        if written:
            write_line(written.removesuffix("\n"))


def read_entry(read_line: Callable[[str], str]) -> str:
    """Read lines until every bracket is closed. An empty line abandons the entry."""
    source = read_line(PROMPT)
    while is_unfinished(source):
        line = read_line(CARRY_ON)
        if not line.strip():
            return ""
        source += "\n" + line
    return source
