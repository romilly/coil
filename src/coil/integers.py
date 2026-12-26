"""The range of COIL integers.

One bit of each 32-bit word is a tag, which leaves 31 bits for the number.
"""

from coil.mistakes import Mistake

SMALLEST_INTEGER = -(2**30)
LARGEST_INTEGER = 2**30 - 1
INTEGER_COUNT = 2**31


def wrap(number: int) -> int:
    """Wrap as compiled code does, where Python integers would keep growing."""
    return (number - SMALLEST_INTEGER) % INTEGER_COUNT + SMALLEST_INTEGER


def check_range(number: int) -> int:
    if SMALLEST_INTEGER <= number <= LARGEST_INTEGER:
        return number
    raise Mistake(f"{number} does not fit in 31 bits")
