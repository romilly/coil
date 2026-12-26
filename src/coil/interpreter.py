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


@dataclass(frozen=True)
class Function:
    """A function written in COIL."""

    parameters: list[str]
    body: Expression
    names_around_it: "Names"


type Value = int | bool | Primitive | Function
type Names = dict[str, Value]


class Interpreter:
    """Remembers global names from one run to the next, which suits a notebook."""

    def __init__(self) -> None:
        self.global_names: Names = {
            "+": Primitive(add),
            "=": Primitive(equal),
        }

    def run(self, source: str) -> str:
        """Return the printed value of the program's last expression."""
        values = [self.evaluate(expression, {}) for expression in read_program(source)]
        return to_text(values[-1])

    def evaluate(self, expression: Expression, local_names: Names) -> Value:
        match expression:
            case int():
                return expression
            case Symbol(name):
                return self.look_up(name, local_names)
            case [Symbol("def"), Symbol(name), value]:
                return self.define(name, value, local_names)
            case [Symbol("defn"), Symbol(name), parameters, body]:
                function = [Symbol("fn"), parameters, body]
                return self.define(name, function, local_names)
            case [Symbol("fn"), [*parameters], body]:
                names = [name_of(parameter) for parameter in parameters]
                return Function(names, body, local_names)
            case [Symbol("if"), test, when_true, when_false]:
                chosen = self.choose(test, when_true, when_false, local_names)
                return self.evaluate(chosen, local_names)
            case [function, *arguments]:
                callee = self.evaluate(function, local_names)
                values = [self.evaluate(argument, local_names) for argument in arguments]
                return self.call(callee, values)
            case _:
                raise ValueError(f"Cannot evaluate {expression}")

    def look_up(self, name: str, local_names: Names) -> Value:
        if name in local_names:
            return local_names[name]
        return self.global_names[name]

    def define(self, name: str, expression: Expression, local_names: Names) -> Value:
        self.global_names[name] = self.evaluate(expression, local_names)
        return self.global_names[name]

    def choose(
        self,
        test: Expression,
        when_true: Expression,
        when_false: Expression,
        local_names: Names,
    ) -> Expression:
        # Only false counts as false. Python would also treat 0 as false.
        if self.evaluate(test, local_names) is False:
            return when_false
        return when_true

    def call(self, callee: Value, arguments: list[Value]) -> Value:
        match callee:
            case Primitive(operation):
                return operation(*arguments)
            case Function(parameters, body, names_around_it):
                own_names = dict(zip(parameters, arguments, strict=True))
                return self.evaluate(body, names_around_it | own_names)
            case _:
                raise ValueError(f"Not a function: {callee}")


def name_of(parameter: Expression) -> str:
    if isinstance(parameter, Symbol):
        return parameter.name
    raise ValueError(f"Not a name: {parameter}")


def to_text(value: Value) -> str:
    if value is True:
        return "true"
    if value is False:
        return "false"
    return str(value)


def add(left: int, right: int) -> int:
    return wrap(left + right)


def equal(left: Value, right: Value) -> bool:
    return left == right


def wrap(number: int) -> int:
    """Wrap as compiled code does, where Python integers would keep growing."""
    return (number - SMALLEST_INTEGER) % INTEGER_COUNT + SMALLEST_INTEGER
