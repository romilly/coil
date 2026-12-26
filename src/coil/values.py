"""The values that COIL programs work with, and how they are printed."""

from collections.abc import Callable
from dataclasses import dataclass

from coil.mistakes import Mistake
from coil.reader import Expression, Symbol


@dataclass(frozen=True, eq=False)
class Primitive:
    """A function that the runtime provides."""

    operation: Callable[..., "Value"]


@dataclass(frozen=True, eq=False)
class Function:
    """A function written in COIL."""

    parameters: list[str]
    body: tuple[Expression, ...]
    names_around_it: "Names"

    def names_for_call(self, arguments: list["Value"]) -> "Names":
        expected = len(self.parameters)
        if len(arguments) != expected:
            plural = "" if expected == 1 else "s"
            raise Mistake(
                f"expected {expected} argument{plural}, but was given {len(arguments)}"
            )
        own_names = dict(zip(self.parameters, arguments, strict=True))
        return self.names_around_it | own_names


type Value = int | bool | None | Symbol | Primitive | Function | tuple[Value, ...]
type Names = dict[str, Value]


def to_text(value: Value) -> str:
    if value is None:
        return "nil"
    if value is True:
        return "true"
    if value is False:
        return "false"
    if isinstance(value, Function | Primitive):
        return "<function>"
    if isinstance(value, tuple):
        return "(" + " ".join(to_text(item) for item in value) + ")"
    if isinstance(value, Symbol):
        return value.name
    return str(value)
