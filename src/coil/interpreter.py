"""The COIL interpreter, which doubles as the executable specification."""

import operator
from collections.abc import Callable

from coil.reader import Expression, Symbol, read

PRIMITIVES: dict[str, Callable[[int, int], int]] = {"+": operator.add}


class Interpreter:
    def run(self, source: str) -> str:
        """Return the printed value of the program's last expression."""
        return str(evaluate(read(source)))


def evaluate(expression: Expression) -> int:
    match expression:
        case int():
            return expression
        case [Symbol(name), left, right]:
            return PRIMITIVES[name](evaluate(left), evaluate(right))
        case _:
            raise ValueError(f"Cannot evaluate {expression}")
