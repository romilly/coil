"""The functions that the runtime provides."""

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


PRIMITIVES: Names = {
    "+": Primitive(add),
    "-": Primitive(subtract),
    "*": Primitive(multiply),
    "quot": Primitive(quotient),
    "rem": Primitive(remainder),
    "<": Primitive(is_less),
    "=": Primitive(equal),
}
