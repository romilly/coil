from hamcrest import assert_that, equal_to

from tests.repl_session import screen_after


def test_value_is_printed() -> None:
    assert_that(screen_after("(+ 1 2)"), equal_to(["coil> (+ 1 2)", "3"]))


def test_definitions_are_remembered() -> None:
    screen = screen_after("(defn square [n] (* n n))", "(square 7)")
    assert_that(screen[1::2], equal_to(["<function>", "49"]))


def test_each_expression_on_a_line_has_its_value_printed() -> None:
    assert_that(screen_after("1 (+ 1 1)")[1:], equal_to(["1", "2"]))


def test_empty_line_prints_nothing() -> None:
    assert_that(screen_after("", "; a comment"), equal_to(["coil> ", "coil> ; a comment"]))
