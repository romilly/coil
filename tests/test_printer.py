import pytest
from hamcrest import assert_that, equal_to

from coil.adapters.program_builder import PRINTER
from coil.interpreter import Interpreter


@pytest.mark.parametrize(
    ("expression", "expected"),
    [
        ("0", "0"),
        ("-7", "-7"),
        ("1073741823", "1073741823"),
        ("-1073741824", "-1073741824"),
        ("nil", "nil"),
        ("true", "true"),
        ("false", "false"),
        ("'->x*", "->x*"),
        ("'()", "()"),
        ("'(1 (b -20) () nil)", "(1 (b -20) () nil)"),
        ("+", "<function>"),
        ("(fn [x] x)", "<function>"),
    ],
)
def test_printer_writes_value(expression: str, expected: str) -> None:
    program = f"{PRINTER.read_text()} (write-value {expression})"
    assert_that(Interpreter().run(program), equal_to(expected))
