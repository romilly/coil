"""Small COIL programs with their expected output.

Every implementation of COIL must pass these tests.
"""

from hamcrest import assert_that, equal_to

from coil.interpreter import Interpreter


def test_integer_evaluates_to_itself() -> None:
    assert_that(Interpreter().run("42"), equal_to("42"))


def test_addition_of_two_integers() -> None:
    assert_that(Interpreter().run("(+ 1 2)"), equal_to("3"))
