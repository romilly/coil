"""The functions that the runtime provides."""

from collections.abc import Callable

from coil.integers import wrap
from coil.values import Names, Primitive, Value


def add(left: int, right: int) -> int:
    return wrap(left + right)


def subtract(left: int, right: int) -> int:
    return wrap(left - right)


def multiply(left: int, right: int) -> int:
    return wrap(left * right)


def quotient(left: int, right: int) -> int:
    # Python rounds down, but Clojure and RISC-V round towards zero.
    size = abs(left) // abs(right)
    return wrap(size if (left < 0) == (right < 0) else -size)


def remainder(left: int, right: int) -> int:
    size = abs(left) % abs(right)
    return -size if left < 0 else size


def is_less(left: int, right: int) -> bool:
    return left < right


def equal(left: Value, right: Value) -> bool:
    # Python treats True as 1 and False as 0, so compare the types as well.
    return type(left) is type(right) and left == right


def on_integers(operation: Callable[[int, int], Value]) -> Primitive:
    """Make a primitive that refuses anything but two integers."""

    def checked_operation(left: Value, right: Value) -> Value:
        # Python would accept true and false, because it counts them as integers.
        if type(left) is not int or type(right) is not int:
            raise ValueError(f"Not integers: {left} and {right}")
        return operation(left, right)

    return Primitive(checked_operation)


PRIMITIVES: Names = {
    "+": on_integers(add),
    "-": on_integers(subtract),
    "*": on_integers(multiply),
    "quot": on_integers(quotient),
    "rem": on_integers(remainder),
    "<": on_integers(is_less),
    "=": Primitive(equal),
}
