"""Small COIL programs with their expected output.

Every implementation of COIL must pass these tests.
"""

import pytest
from hamcrest import assert_that, equal_to

from coil.interpreter import Interpreter


def test_integer_evaluates_to_itself() -> None:
    assert_that(Interpreter().run("42"), equal_to("42"))


def test_addition_of_two_integers() -> None:
    assert_that(Interpreter().run("(+ 1 2)"), equal_to("3"))


def test_addition_wraps_past_the_largest_integer() -> None:
    assert_that(Interpreter().run("(+ 1073741823 1)"), equal_to("-1073741824"))


def test_program_prints_only_its_last_value() -> None:
    assert_that(Interpreter().run("1 2"), equal_to("2"))


def test_defined_name_can_be_used_later() -> None:
    assert_that(Interpreter().run("(def x 5) (+ x 1)"), equal_to("6"))


def test_if_chooses_the_second_branch_when_false() -> None:
    assert_that(Interpreter().run("(if false 1 2)"), equal_to("2"))


def test_zero_counts_as_true() -> None:
    assert_that(Interpreter().run("(if 0 1 2)"), equal_to("1"))


def test_true_prints_as_true() -> None:
    assert_that(Interpreter().run("true"), equal_to("true"))


def test_false_prints_as_false() -> None:
    assert_that(Interpreter().run("false"), equal_to("false"))


def test_function_uses_its_argument() -> None:
    assert_that(Interpreter().run("((fn [x] (+ x 1)) 5)"), equal_to("6"))


def test_function_remembers_the_names_around_it() -> None:
    assert_that(Interpreter().run("(((fn [x] (fn [y] (+ x y))) 1) 2)"), equal_to("3"))


def test_defn_defines_a_function() -> None:
    assert_that(Interpreter().run("(defn increment [x] (+ x 1)) (increment 5)"), equal_to("6"))


def test_equal_integers_are_equal() -> None:
    assert_that(Interpreter().run("(= 2 2)"), equal_to("true"))


def test_tail_calls_do_not_use_up_the_stack() -> None:
    assert_that(Interpreter().run("(defn countdown [n] (if (= n 0) n (countdown (+ n -1)))) (countdown 100000)"), equal_to("0"))


def test_zero_is_not_equal_to_false() -> None:
    assert_that(Interpreter().run("(= 0 false)"), equal_to("false"))


def test_deep_recursion_is_allowed() -> None:
    assert_that(Interpreter().run("(defn sum [n] (if (= n 0) 0 (+ n (sum (+ n -1))))) (sum 1000)"), equal_to("500500"))


def test_function_prints_without_its_details() -> None:
    assert_that(Interpreter().run("(fn [x] x)"), equal_to("<function>"))


def test_subtraction() -> None:
    assert_that(Interpreter().run("(- 2 5)"), equal_to("-3"))


def test_multiplication_wraps() -> None:
    assert_that(Interpreter().run("(* 1073741823 2)"), equal_to("-2"))


def test_quotient_rounds_towards_zero() -> None:
    assert_that(Interpreter().run("(quot -7 2)"), equal_to("-3"))


def test_remainder_has_the_sign_of_the_first_number() -> None:
    assert_that(Interpreter().run("(rem -7 2)"), equal_to("-1"))


def test_smaller_integer_is_less_than_a_larger_one() -> None:
    assert_that(Interpreter().run("(< -1 1)"), equal_to("true"))


def test_let_names_can_use_earlier_ones() -> None:
    assert_that(Interpreter().run("(let [x 1 y (+ x 1)] (+ x y))"), equal_to("3"))


def test_cond_uses_the_first_true_test() -> None:
    assert_that(Interpreter().run("(cond false 1 (= 2 2) 2 true 3)"), equal_to("2"))


def test_empty_program_prints_nothing() -> None:
    assert_that(Interpreter().run(""), equal_to(""))


@pytest.mark.parametrize(
    "source",
    [
        "missing",
        "(1 2)",
        "((fn [x] x))",
        "(-)",
        "(quot 1 0)",
        "(rem 1 0)",
        "(+ 1 2",
        ")",
        "missing 1",
        "(if true)",
        "(cond false)",
        "(nil)",
        "(+ nil 1)",
        "(quote a b)",
        "(first 5)",
        "(first 0)",
        "(rest 5)",
        "(cons 1 2)",
        "(concat '(1) 2)",
        "(empty? 5)",
    ],
)
def test_faulty_program_prints_error(source: str) -> None:
    assert_that(Interpreter().run(source), equal_to("error"))


def test_integer_too_large_for_31_bits_is_an_error() -> None:
    assert_that(Interpreter().run("1073741824"), equal_to("error"))


def test_arithmetic_on_true_is_an_error() -> None:
    assert_that(Interpreter().run("(+ true 1)"), equal_to("error"))


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("(+)", "0"),
        ("(+ 5)", "5"),
        ("(+ 1 2 3)", "6"),
        ("(- 5)", "-5"),
        ("(- 10 2 3)", "5"),
        ("(*)", "1"),
        ("(* 5)", "5"),
        ("(* 2 3 4)", "24"),
    ],
)
def test_arithmetic_takes_any_number_of_arguments(source: str, expected: str) -> None:
    assert_that(Interpreter().run(source), equal_to(expected))


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("(< 1)", "true"),
        ("(< 1 2 3)", "true"),
        ("(< 1 3 2)", "false"),
        ("(= 1)", "true"),
        ("(= 2 2 2)", "true"),
        ("(= 2 2 3)", "false"),
    ],
)
def test_comparisons_take_any_number_of_arguments(source: str, expected: str) -> None:
    assert_that(Interpreter().run(source), equal_to(expected))


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("(+ 1 2) ; a comment", "3"),
        ("1 ; one\n2", "2"),
        ("; only a comment", ""),
    ],
)
def test_comments_are_ignored(source: str, expected: str) -> None:
    assert_that(Interpreter().run(source), equal_to(expected))


def test_commas_count_as_spaces() -> None:
    assert_that(Interpreter().run("(+ 1,2)"), equal_to("3"))


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("1_000", "error"),
        ("010", "error"),
    ],
)
def test_malformed_integer_is_an_error(source: str, expected: str) -> None:
    assert_that(Interpreter().run(source), equal_to(expected))


def test_quoted_symbol_is_not_evaluated() -> None:
    assert_that(Interpreter().run("(quote a)"), equal_to("a"))


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("'a", "a"),
        ("(= 'a 'a)", "true"),
        ("(= 'a 'b)", "false"),
    ],
)
def test_apostrophe_is_short_for_quote(source: str, expected: str) -> None:
    assert_that(Interpreter().run(source), equal_to(expected))


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("'(a (b 1) true)", "(a (b 1) true)"),
        ("'()", "()"),
        ("''a", "(quote a)"),
        ("'[a b]", "(a b)"),
    ],
)
def test_quoted_list_prints_its_items(source: str, expected: str) -> None:
    assert_that(Interpreter().run(source), equal_to(expected))


def test_empty_list_needs_no_quote() -> None:
    assert_that(Interpreter().run("()"), equal_to("()"))


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("(cons 1 '(2 3))", "(1 2 3)"),
        ("(cons 'a '())", "(a)"),
    ],
)
def test_cons_adds_to_the_front_of_a_list(source: str, expected: str) -> None:
    assert_that(Interpreter().run(source), equal_to(expected))


def test_first_item_of_a_list() -> None:
    assert_that(Interpreter().run("(first '(1 2))"), equal_to("1"))


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("(rest '(1 2 3))", "(2 3)"),
        ("(rest '(1))", "()"),
        ("(rest '())", "()"),
    ],
)
def test_rest_of_a_list(source: str, expected: str) -> None:
    assert_that(Interpreter().run(source), equal_to(expected))


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("(list)", "()"),
        ("(list 1 (+ 1 1) 'a)", "(1 2 a)"),
    ],
)
def test_list_collects_its_arguments(source: str, expected: str) -> None:
    assert_that(Interpreter().run(source), equal_to(expected))


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("(concat)", "()"),
        ("(concat '(1) '() '(2 3))", "(1 2 3)"),
    ],
)
def test_concat_joins_lists(source: str, expected: str) -> None:
    assert_that(Interpreter().run(source), equal_to(expected))


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("(empty? '())", "true"),
        ("(empty? '(1))", "false"),
    ],
)
def test_empty_list_is_recognised(source: str, expected: str) -> None:
    assert_that(Interpreter().run(source), equal_to(expected))


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("(seq? '(1))", "true"),
        ("(seq? '())", "true"),
        ("(seq? 5)", "false"),
    ],
)
def test_list_is_a_seq(source: str, expected: str) -> None:
    assert_that(Interpreter().run(source), equal_to(expected))


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("(symbol? 'a)", "true"),
        ("(symbol? 5)", "false"),
        ("(symbol? 'true)", "false"),
    ],
)
def test_symbol_is_recognised(source: str, expected: str) -> None:
    assert_that(Interpreter().run(source), equal_to(expected))


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("(integer? 5)", "true"),
        ("(integer? 'a)", "false"),
        ("(integer? true)", "false"),
    ],
)
def test_integer_is_recognised(source: str, expected: str) -> None:
    assert_that(Interpreter().run(source), equal_to(expected))


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("(= '(1 (a)) (list 1 (list 'a)))", "true"),
        ("(= '(1 2) '(1))", "false"),
        ("(= '(0) '(false))", "false"),
    ],
)
def test_lists_are_equal_when_their_items_are(source: str, expected: str) -> None:
    assert_that(Interpreter().run(source), equal_to(expected))


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("(= (fn [x] x) (fn [x] x))", "false"),
        ("(let [f (fn [x] x)] (= f f))", "true"),
    ],
)
def test_function_equals_only_itself(source: str, expected: str) -> None:
    assert_that(Interpreter().run(source), equal_to(expected))


def test_recursive_function_measures_a_list() -> None:
    source = """
        (defn length [items]
          (if (empty? items)
            0
            (+ 1 (length (rest items)))))

        (length '(a b c))   ; 3
    """
    assert_that(Interpreter().run(source), equal_to("3"))


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("nil", "nil"),
        ("'nil", "nil"),
        ("(list nil 1)", "(nil 1)"),
        ("(symbol? 'nil)", "false"),
        ("(= nil nil)", "true"),
        ("(= nil false)", "false"),
        ("(= nil '())", "false"),
    ],
)
def test_nil_is_a_value_of_its_own(source: str, expected: str) -> None:
    assert_that(Interpreter().run(source), equal_to(expected))


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("(if nil 1 2)", "2"),
    ],
)
def test_nil_counts_as_false(source: str, expected: str) -> None:
    assert_that(Interpreter().run(source), equal_to(expected))


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("(if false 1)", "nil"),
        ("(if true 1)", "1"),
        ("(cond)", "nil"),
        ("(cond false 1)", "nil"),
    ],
)
def test_choice_without_a_match_is_nil(source: str, expected: str) -> None:
    assert_that(Interpreter().run(source), equal_to(expected))


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("(first '())", "nil"),
        ("(first nil)", "nil"),
        ("(rest nil)", "()"),
        ("(empty? nil)", "true"),
        ("(cons 1 nil)", "(1)"),
        ("(concat nil '(1) nil)", "(1)"),
        ("(seq? nil)", "false"),
    ],
)
def test_list_functions_treat_nil_as_empty(source: str, expected: str) -> None:
    assert_that(Interpreter().run(source), equal_to(expected))


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("((fn [x] 1 x) 5)", "5"),
        ("((fn []))", "nil"),
        ("(defn f [x] (def y x) (+ y 1)) (f 5)", "6"),
        ("((fn [n] (missing) n) 1)", "error"),
    ],
)
def test_function_body_may_hold_several_expressions(source: str, expected: str) -> None:
    assert_that(Interpreter().run(source), equal_to(expected))


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("(let [x 1] (def z 7) (+ x z))", "8"),
        ("(let [x 1])", "nil"),
    ],
)
def test_let_body_may_hold_several_expressions(source: str, expected: str) -> None:
    assert_that(Interpreter().run(source), equal_to(expected))
