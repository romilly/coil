import pytest
from hamcrest import assert_that, equal_to

from coil.interpreter import Interpreter
from tests.shared_programs import PROGRAMS


@pytest.mark.parametrize(("source", "expected"), PROGRAMS.items())
def test_interpreter_gives_expected_output(source: str, expected: str) -> None:
    assert_that(Interpreter().run(source), equal_to(expected))
