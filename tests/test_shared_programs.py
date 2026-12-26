import pytest
from hamcrest import assert_that, equal_to

from coil.interpreter import Interpreter
from tests.shared_programs import RUNS


@pytest.mark.parametrize(("source", "input_text"), RUNS)
def test_interpreter_gives_expected_output(source: str, input_text: str) -> None:
    output = Interpreter().run(source, input_text)
    assert_that(output, equal_to(RUNS[source, input_text]))
