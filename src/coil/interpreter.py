"""The COIL interpreter, which doubles as the executable specification."""

import sys
from collections.abc import Callable, Sequence
from dataclasses import dataclass

from coil.console import Console
from coil.mistakes import Mistake
from coil.ports.program_runner import ProgramRunner
from coil.primitives import PRIMITIVES, label_maker, on_integers
from coil.reader import Expression, Symbol, read_program
from coil.values import Function, Names, Primitive, Value, to_text

# COIL calls that are not tail calls use Python's stack. The usual limit is 1000.
sys.setrecursionlimit(100_000)


@dataclass(slots=True)
class TailCall:
    """An expression still to be evaluated, whose value is the final result."""

    expression: Expression
    local_names: Names


type Arguments = Sequence[Expression]
type Form = Callable[[Arguments, Names], Value | TailCall]


class Interpreter(ProgramRunner):
    """Remembers global names from one run to the next, which suits a notebook."""

    def __init__(self) -> None:
        self.console = Console()
        self.global_names: Names = PRIMITIVES | {
            "new-label": Primitive(label_maker()),
            "read-character": Primitive(self.console.read_character),
            "write-character": on_integers(self.console.write_character),
        }
        self.special_forms: dict[str, Form] = {
            "quote": self.quote,
            "declare": self.declare,
            "def": self.define,
            "defn": self.define_function,
            "fn": self.make_function,
            "if": self.choose,
            "cond": self.choose_clause,
            "do": self.run_body,
            "let": self.let,
        }

    def run(self, source: str, input_text: str = "") -> str:
        try:
            return self.run_unguarded(source, input_text)
        except Exception:
            # Every faulty program prints the same line, as compiled code does.
            return self.console.written_text() + "error"

    def run_unguarded(self, source: str, input_text: str = "") -> str:
        """Like run, but a faulty program raises an exception that explains why."""
        self.console.start(input_text)
        values = [self.evaluate(expression, {}) for expression in read_program(source)]
        last_value = to_text(values[-1]) if values else ""
        return self.console.written_text() or last_value

    def evaluate(self, expression: Expression, local_names: Names) -> Value:
        # A tail call goes round this loop, so it does not use up Python's stack.
        while True:
            if isinstance(expression, Symbol):
                return self.look_up(expression.name, local_names)
            if not isinstance(expression, tuple) or not expression:
                return expression
            result = self.evaluate_list(expression, local_names)
            if not isinstance(result, TailCall):
                return result
            expression = result.expression
            local_names = result.local_names

    def look_up(self, name: str, local_names: Names) -> Value:
        if name in local_names:
            return local_names[name]
        if name in self.global_names:
            return self.global_names[name]
        raise Mistake(f"{name} has no value")

    def evaluate_list(
        self, items: tuple[Expression, ...], local_names: Names
    ) -> Value | TailCall:
        first = items[0]
        if isinstance(first, Symbol) and first.name in self.special_forms:
            return self.evaluate_form(first.name, items[1:], local_names)
        callee, *arguments = [self.evaluate(item, local_names) for item in items]
        if isinstance(callee, Function):
            return self.run_body(callee.body, callee.names_for_call(arguments))
        if isinstance(callee, Primitive):
            try:
                return callee.operation(*arguments)
            except TypeError:
                # Primitives check the kinds of their arguments, but leave their
                # number to Python.
                name = to_text(first) if isinstance(first, Symbol) else "a primitive"
                raise Mistake(f"wrong number of arguments for {name}") from None
        raise Mistake(f"{to_text(callee)} is not a function")

    def evaluate_form(
        self, name: str, arguments: Arguments, local_names: Names
    ) -> Value | TailCall:
        try:
            return self.special_forms[name](arguments, local_names)
        except ValueError:
            # Python could not split the arguments into the parts that the form needs.
            raise Mistake(f"badly formed {name}") from None

    def run_body(self, body: Arguments, local_names: Names) -> TailCall:
        """Evaluate all but the last expression, which is left as a tail call."""
        if not body:
            return TailCall(None, local_names)
        for expression in body[:-1]:
            self.evaluate(expression, local_names)
        return TailCall(body[-1], local_names)

    def quote(self, arguments: Arguments, local_names: Names) -> Value:
        [quoted] = arguments
        return quoted

    def declare(self, arguments: Arguments, local_names: Names) -> Value:
        """Do nothing. Clojure needs this before a function is used, but COIL does not."""
        return None

    def define(self, arguments: Arguments, local_names: Names) -> Value:
        [name, expression] = arguments
        value = self.evaluate(expression, local_names)
        self.global_names[name_of(name)] = value
        return value

    def define_function(self, arguments: Arguments, local_names: Names) -> Value:
        name, *parameters_and_body = arguments
        return self.define([name, (Symbol("fn"), *parameters_and_body)], local_names)

    def make_function(self, arguments: Arguments, local_names: Names) -> Value:
        parameters, *body = arguments
        return Function(names_of(parameters), tuple(body), local_names)

    def choose(self, arguments: Arguments, local_names: Names) -> TailCall:
        test, when_true, *when_false = arguments
        if len(when_false) > 1:
            raise Mistake("badly formed if")
        if self.is_true(test, local_names):
            return TailCall(when_true, local_names)
        return self.run_body(when_false, local_names)

    def choose_clause(
        self, clauses: Arguments, local_names: Names
    ) -> Value | TailCall:
        for test, result in zip(clauses[::2], clauses[1::2], strict=True):
            if self.is_true(test, local_names):
                return TailCall(result, local_names)
        return None

    def is_true(self, test: Expression, local_names: Names) -> bool:
        # Only false and nil count as false. Python would also treat 0 as false.
        value = self.evaluate(test, local_names)
        return value is not False and value is not None

    def let(self, arguments: Arguments, local_names: Names) -> TailCall:
        bindings, *body = arguments
        if not isinstance(bindings, tuple):
            raise Mistake("badly formed let")
        for name, value in zip(bindings[::2], bindings[1::2], strict=True):
            # Make a new dictionary, because a function may have kept the old one.
            new_name = {name_of(name): self.evaluate(value, local_names)}
            local_names = local_names | new_name
        return self.run_body(body, local_names)


def names_of(parameters: Expression) -> list[str]:
    if isinstance(parameters, tuple):
        return [name_of(parameter) for parameter in parameters]
    raise Mistake("badly formed fn")


def name_of(expression: Expression) -> str:
    if isinstance(expression, Symbol):
        return expression.name
    raise Mistake(f"{to_text(expression)} is not a name")
