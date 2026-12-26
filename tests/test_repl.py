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


def test_unfinished_expression_carries_on_over_several_lines() -> None:
    screen = screen_after("(defn square [n]", "  (* n n))", "(square 7)")
    assert_that(
        screen,
        equal_to(
            [
                "coil> (defn square [n]",
                "  ...   (* n n))",
                "<function>",
                "coil> (square 7)",
                "49",
            ]
        ),
    )


def test_quote_mark_at_the_end_of_a_line_is_unfinished() -> None:
    assert_that(screen_after("'", "a"), equal_to(["coil> '", "  ... a", "a"]))


def test_bracket_in_a_comment_does_not_count() -> None:
    screen = screen_after("(+ 1 ; add (", "2)")
    assert_that(screen[-1], equal_to("3"))


def test_empty_line_abandons_an_unfinished_expression() -> None:
    screen = screen_after("(+ 1", "", "5")
    assert_that(screen, equal_to(["coil> (+ 1", "  ... ", "coil> 5", "5"]))
