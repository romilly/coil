"""The functions that the runtime provides."""

from coil.values import Names, Primitive, Value

# One bit of each 32-bit word is a tag, which leaves 31 bits for the number.
SMALLEST_INTEGER = -(2**30)
INTEGER_COUNT = 2**31


def add(left: int, right: int) -> int:
    return wrap(left + right)


def subtract(left: int, right: int) -> int:
    return wrap(left - right)


def multiply(left: int, right: int) -> int:
    return wrap(left * right)


def equal(left: Value, right: Value) -> bool:
    # Python treats True as 1 and False as 0, so compare the types as well.
    return type(left) is type(right) and left == right


def wrap(number: int) -> int:
    """Wrap as compiled code does, where Python integers would keep growing."""
    return (number - SMALLEST_INTEGER) % INTEGER_COUNT + SMALLEST_INTEGER


PRIMITIVES: Names = {
    "+": Primitive(add),
    "-": Primitive(subtract),
    "*": Primitive(multiply),
    "=": Primitive(equal),
}
