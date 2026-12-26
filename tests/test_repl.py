import pytest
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


@pytest.mark.parametrize(
    ("entry", "explanation"),
    [
        ("squar", "squar has no value"),
        ("(first 5)", "5 is not a list"),
        ("(first (fn [x] x))", "<function> is not a list"),
        ("(+ 1 'a)", "a is not an integer"),
        ("(1 2)", "1 is not a function"),
        ("(symbol-to-characters 5)", "5 is not a symbol"),
        ("(characters-to-symbol '(a))", "a is not a character code"),
        ("(write-character -1)", "-1 is not a character code"),
        ("(quot 1 0)", "a number cannot be divided by 0"),
        ("(rem 1 0)", "a number cannot be divided by 0"),
        ("(quot 1)", "wrong number of arguments for quot"),
        ("(empty?)", "wrong number of arguments for empty?"),
        ("((fn [x] x) 1 2)", "expected 1 argument, but was given 2"),
        ("(defn add [x y] (+ x y)) (add 1)", "expected 2 arguments, but was given 1"),
        (")", "a closing bracket is out of place"),
        ("(1 ]", "a closing bracket is out of place"),
        ("010", "010 is not a well-formed integer"),
        ("1073741824", "1073741824 does not fit in 31 bits"),
        ("(if true)", "badly formed if"),
        ("(let [x] 1)", "badly formed let"),
        ("(let 5 1)", "badly formed let"),
        ("(cond false)", "badly formed cond"),
        ("(def x)", "badly formed def"),
        ("(def 5 5)", "5 is not a name"),
        ("(fn 5 5)", "badly formed fn"),
        # The mistake is in the inner expression, not in the if around it.
        ("(if true (first 5))", "5 is not a list"),
        ("(defn forever [n] (+ 1 (forever n))) (forever 1)", "too many calls inside one another"),
    ],
)
def test_mistake_is_explained(entry: str, explanation: str) -> None:
    assert_that(screen_after(entry)[-1], equal_to(f"error: {explanation}"))


def test_repl_carries_on_after_a_mistake() -> None:
    screen = screen_after("(def x 5)", "(first x)", "(+ x 1)")
    assert_that(screen[-1], equal_to("6"))


def test_nothing_after_a_mistake_is_evaluated() -> None:
    assert_that(screen_after("1 (first 5) 2")[1:], equal_to(["1", "error: 5 is not a list"]))
