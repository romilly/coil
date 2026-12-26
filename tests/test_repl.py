import subprocess
import sys
from _thread import interrupt_main
from threading import Timer

import pytest
from hamcrest import assert_that, equal_to

from tests.repl_session import CONTROL_C, screen_after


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


def test_written_text_comes_before_the_value() -> None:
    screen = screen_after("(write-character 72) (write-character 105)", "7")
    assert_that(screen[1:], equal_to(["H", "nil", "i", "nil", "coil> 7", "7"]))


def test_new_line_at_the_end_of_written_text_is_not_doubled() -> None:
    screen = screen_after("(do (write-character 65) (write-character 10) 5)")
    assert_that(screen[1:], equal_to(["A", "5"]))


def test_text_written_before_a_mistake_is_shown() -> None:
    screen = screen_after("(do (write-character 65) (first 5))")
    assert_that(screen[1:], equal_to(["A", "error: 5 is not a list"]))


def test_control_c_abandons_what_was_typed() -> None:
    screen = screen_after("(+ 1", CONTROL_C, "5")
    assert_that(screen, equal_to(["coil> (+ 1", "  ... ^C", "", "coil> 5", "5"]))


def test_control_c_stops_a_program_that_never_ends() -> None:
    Timer(0.2, interrupt_main).start()
    screen = screen_after("(defn loop [] (loop))", "(loop)", "5")
    assert_that(screen[3:], equal_to(["", "stopped", "coil> 5", "5"]))


def test_repl_runs_as_a_command() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "coil"],
        input="(+ 1 2)\n",
        capture_output=True,
        text=True,
        timeout=30,
    )
    # The terminal would show what was typed, so it is not in the output.
    assert_that(result.stdout.splitlines()[1:], equal_to(["coil> 3", "coil> "]))
