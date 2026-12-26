"""The COIL interpreter, which doubles as the executable specification."""

from collections.abc import Callable

from coil.reader import Expression, Symbol, read_program

# One bit of each 32-bit word is a tag, which leaves 31 bits for the number.
SMALLEST_INTEGER = -(2**30)
INTEGER_COUNT = 2**31


class Interpreter:
    def run(self, source: str) -> str:
        """Return the printed value of the program's last expression."""
        values = [evaluate(expression) for expression in read_program(source)]
        return str(values[-1])


def evaluate(expression: Expression) -> int:
    match expression:
        case int():
            return expression
        case [Symbol(name), left, right]:
            return PRIMITIVES[name](evaluate(left), evaluate(right))
        case _:
            raise ValueError(f"Cannot evaluate {expression}")


def add(left: int, right: int) -> int:
    return wrap(left + right)


def wrap(number: int) -> int:
    """Wrap as compiled code does, where Python integers would keep growing."""
    return (number - SMALLEST_INTEGER) % INTEGER_COUNT + SMALLEST_INTEGER


PRIMITIVES: dict[str, Callable[[int, int], int]] = {"+": add}
