"""The COIL interpreter, which doubles as the executable specification."""

from collections.abc import Callable
from dataclasses import dataclass

from coil.reader import Expression, Symbol, read_program

# One bit of each 32-bit word is a tag, which leaves 31 bits for the number.
SMALLEST_INTEGER = -(2**30)
INTEGER_COUNT = 2**31


@dataclass(frozen=True)
class Primitive:
    """A function that the runtime provides."""

    operation: Callable[..., "Value"]


type Value = int | bool | Primitive


class Interpreter:
    """Remembers global names from one run to the next, which suits a notebook."""

    def __init__(self) -> None:
        self.global_values: dict[str, Value] = {"+": Primitive(add)}

    def run(self, source: str) -> str:
        """Return the printed value of the program's last expression."""
        values = [self.evaluate(expression) for expression in read_program(source)]
        return to_text(values[-1])

    def evaluate(self, expression: Expression) -> Value:
        match expression:
            case int():
                return expression
            case Symbol(name):
                return self.global_values[name]
            case [Symbol("def"), Symbol(name), value]:
                return self.define(name, value)
            case [Symbol("if"), test, when_true, when_false]:
                return self.choose(test, when_true, when_false)
            case [function, *arguments]:
                return self.call(function, arguments)
            case _:
                raise ValueError(f"Cannot evaluate {expression}")

    def define(self, name: str, expression: Expression) -> Value:
        self.global_values[name] = self.evaluate(expression)
        return self.global_values[name]

    def choose(
        self, test: Expression, when_true: Expression, when_false: Expression
    ) -> Value:
        # Only false counts as false. Python would also treat 0 as false.
        chosen = when_false if self.evaluate(test) is False else when_true
        return self.evaluate(chosen)

    def call(self, function: Expression, arguments: list[Expression]) -> Value:
        callee = self.evaluate(function)
        values = [self.evaluate(argument) for argument in arguments]
        match callee:
            case Primitive(operation):
                return operation(*values)
            case _:
                raise ValueError(f"Not a function: {callee}")


def to_text(value: Value) -> str:
    if value is True:
        return "true"
    if value is False:
        return "false"
    return str(value)


def add(left: int, right: int) -> int:
    return wrap(left + right)


def wrap(number: int) -> int:
    """Wrap as compiled code does, where Python integers would keep growing."""
    return (number - SMALLEST_INTEGER) % INTEGER_COUNT + SMALLEST_INTEGER
