from hamcrest import assert_that, equal_to

from coil.interpreter import Interpreter


def test_interpreter_remembers_definitions_between_runs() -> None:
    interpreter = Interpreter()
    interpreter.run("(def x 5)")
    assert_that(interpreter.run("(+ x 1)"), equal_to("6"))


def test_each_interpreter_starts_afresh() -> None:
    Interpreter().run("(def x 5)")
    assert_that(Interpreter().run("x"), equal_to("error"))
