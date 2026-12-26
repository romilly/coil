"""Runs the examples in the documentation that need a Pico."""

import pytest
from hamcrest import assert_that, equal_to

from tests.documentation import run_python_examples
from tests.test_compiled_on_pico import PROBES

pytestmark = pytest.mark.skipif(not PROBES, reason="No debug probe is connected")


@pytest.mark.parametrize("page", ["run-on-a-pico.md", "build-on-the-pico.md"])
def test_python_examples_print_what_the_page_says(page: str) -> None:
    printed, expected = run_python_examples(page)
    assert_that(printed, equal_to(expected))
