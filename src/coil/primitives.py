"""The functions that the runtime provides."""

from collections.abc import Callable
from itertools import chain, count, pairwise
from math import prod
from sys import maxunicode

from coil.integers import wrap
from coil.mistakes import Mistake
from coil.reader import Symbol
from coil.values import Names, Primitive, Value, to_text

type Items = tuple[Value, ...]


def add(*numbers: int) -> int:
    return wrap(sum(numbers))


def subtract(first: int, *others: int) -> int:
    """Subtract the others from the first, or negate a number on its own."""
    return wrap(first - sum(others)) if others else wrap(-first)


def multiply(*numbers: int) -> int:
    return wrap(prod(numbers))


def quotient(left: int, right: int) -> int:
    check_divisor(right)
    # Python rounds down, but Clojure and RISC-V round towards zero.
    size = abs(left) // abs(right)
    return wrap(size if (left < 0) == (right < 0) else -size)


def remainder(left: int, right: int) -> int:
    check_divisor(right)
    size = abs(left) % abs(right)
    return -size if left < 0 else size


def check_divisor(number: int) -> None:
    if number == 0:
        raise Mistake("a number cannot be divided by 0")


def bit_and(first: int, second: int, *others: int) -> int:
    result = first & second
    for other in others:
        result &= other
    return result


def bit_or(first: int, second: int, *others: int) -> int:
    result = first | second
    for other in others:
        result |= other
    return result


def shift_left(number: int, amount: int) -> int:
    return wrap(number << shift_amount(amount))


def shift_right(number: int, amount: int) -> int:
    return number >> shift_amount(amount)


def shift_amount(amount: int) -> int:
    """As in Clojure, only the lowest 6 bits count."""
    return amount % 64


def is_less(first: int, *others: int) -> bool:
    """Say whether each number is less than the next one."""
    return all(left < right for left, right in pairwise((first, *others)))


def equal(first: Value, *others: Value) -> bool:
    return all(is_same(first, other) for other in others)


def is_same(left: Value, right: Value) -> bool:
    if isinstance(left, tuple) and isinstance(right, tuple):
        return len(left) == len(right) and all(map(is_same, left, right))
    # Python treats True as 1 and False as 0, so compare the types as well.
    return type(left) is type(right) and left == right


def items_of(value: Value) -> Items:
    """Return the items of a list. As in Clojure, nil counts as an empty list."""
    if value is None:
        return ()
    if isinstance(value, tuple):
        return value
    raise Mistake(f"{to_text(value)} is not a list")


def cons(item: Value, items: Value) -> Items:
    return (item, *items_of(items))


def first(items: Value) -> Value:
    return next(iter(items_of(items)), None)


def rest(items: Value) -> Items:
    return items_of(items)[1:]


def make_list(*items: Value) -> Items:
    return items


def concat(*lists: Value) -> Items:
    return tuple(chain.from_iterable(map(items_of, lists)))


def is_empty(items: Value) -> bool:
    return len(items_of(items)) == 0


def is_list(value: Value) -> bool:
    return isinstance(value, tuple)


def is_symbol(value: Value) -> bool:
    return isinstance(value, Symbol)


def is_integer(value: Value) -> bool:
    # Python counts true and false as integers, but COIL does not.
    return type(value) is int


def symbol_to_characters(symbol: Value) -> Items:
    if isinstance(symbol, Symbol):
        return tuple(ord(character) for character in symbol.name)
    raise Mistake(f"{to_text(symbol)} is not a symbol")


def characters_to_symbol(codes: Value) -> Symbol:
    return Symbol("".join(character_of(code) for code in items_of(codes)))


def character_of(code: Value) -> str:
    if isinstance(code, int) and is_integer(code) and 0 <= code <= maxunicode:
        return chr(code)
    raise Mistake(f"{to_text(code)} is not a character code")


def label_maker() -> Callable[[], Symbol]:
    """Return a function that makes a different label on each call."""
    numbers = count(1)
    return lambda: Symbol(f"L{next(numbers)}")


def on_integers(operation: Callable[..., Value]) -> Primitive:
    """Make a primitive that refuses anything but integers."""

    def checked_operation(*values: Value) -> Value:
        for value in values:
            if not is_integer(value):
                raise Mistake(f"{to_text(value)} is not an integer")
        return operation(*values)

    return Primitive(checked_operation)


PRIMITIVES: Names = {
    "+": on_integers(add),
    "-": on_integers(subtract),
    "*": on_integers(multiply),
    "quot": on_integers(quotient),
    "rem": on_integers(remainder),
    "bit-and": on_integers(bit_and),
    "bit-or": on_integers(bit_or),
    "bit-shift-left": on_integers(shift_left),
    "bit-shift-right": on_integers(shift_right),
    "<": on_integers(is_less),
    "=": Primitive(equal),
    "cons": Primitive(cons),
    "first": Primitive(first),
    "rest": Primitive(rest),
    "list": Primitive(make_list),
    "concat": Primitive(concat),
    "empty?": Primitive(is_empty),
    "seq?": Primitive(is_list),
    "symbol?": Primitive(is_symbol),
    "integer?": Primitive(is_integer),
    "symbol-to-characters": Primitive(symbol_to_characters),
    "characters-to-symbol": Primitive(characters_to_symbol),
}
