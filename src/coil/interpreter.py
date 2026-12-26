"""The COIL interpreter, which doubles as the executable specification."""

import sys
from collections.abc import Sequence

from coil.console import Console
from coil.ports.program_runner import ProgramRunner
from coil.primitives import PRIMITIVES, label_maker, on_integers
from coil.reader import Expression, Symbol, read_program
from coil.values import Function, Names, Primitive, Value, to_text

# COIL calls that are not tail calls use Python's stack. The usual limit is 1000.
sys.setrecursionlimit(100_000)


class Interpreter(ProgramRunner):
    """Remembers global names from one run to the next, which suits a notebook."""

    def __init__(self) -> None:
        self.console = Console()
        self.global_names: Names = PRIMITIVES | {
            "new-label": Primitive(label_maker()),
            "read-character": Primitive(self.console.read_character),
            "write-character": on_integers(self.console.write_character),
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
            match expression:
                case int() | None | []:
                    return expression
                case Symbol(name):
                    return self.look_up(name, local_names)
                case [Symbol("quote"), quoted]:
                    return quoted
                case [Symbol("declare"), *_]:
                    return None
                case [Symbol("def"), Symbol(name), value]:
                    return self.define(name, value, local_names)
                case [Symbol("defn"), Symbol(name), parameters, *body]:
                    function = (Symbol("fn"), parameters, *body)
                    return self.define(name, function, local_names)
                case [Symbol("fn"), [*parameters], *body]:
                    names = [name_of(parameter) for parameter in parameters]
                    return Function(names, tuple(body), local_names)
                case [Symbol("if"), test, when_true, when_false]:
                    expression = self.choose(test, when_true, when_false, local_names)
                case [Symbol("if"), test, when_true]:
                    expression = (Symbol("if"), test, when_true, None)
                case [Symbol("cond")]:
                    return None
                case [Symbol("cond"), test, result, *others]:
                    otherwise = (Symbol("cond"), *others)
                    expression = (Symbol("if"), test, result, otherwise)
                case [Symbol("do"), *body]:
                    expression = self.start_body(body, local_names)
                case [Symbol("let"), [*bindings], *body]:
                    local_names = self.bind(bindings, local_names)
                    expression = self.start_body(body, local_names)
                case [function, *arguments]:
                    callee = self.evaluate(function, local_names)
                    values = [self.evaluate(item, local_names) for item in arguments]
                    if not isinstance(callee, Function):
                        return call_primitive(callee, values)
                    local_names = callee.names_for_call(values)
                    expression = self.start_body(callee.body, local_names)
                case _:
                    raise ValueError(f"Cannot evaluate {expression}")

    def look_up(self, name: str, local_names: Names) -> Value:
        if name in local_names:
            return local_names[name]
        return self.global_names[name]

    def define(self, name: str, expression: Expression, local_names: Names) -> Value:
        self.global_names[name] = self.evaluate(expression, local_names)
        return self.global_names[name]

    def start_body(self, body: Sequence[Expression], local_names: Names) -> Expression:
        """Evaluate all but the last expression, which is left as a tail call."""
        if not body:
            return None
        for expression in body[:-1]:
            self.evaluate(expression, local_names)
        return body[-1]

    def bind(self, bindings: list[Expression], local_names: Names) -> Names:
        for name, value in zip(bindings[::2], bindings[1::2], strict=True):
            # Make a new dictionary, because a function may have kept the old one.
            new_name = {name_of(name): self.evaluate(value, local_names)}
            local_names = local_names | new_name
        return local_names

    def choose(
        self,
        test: Expression,
        when_true: Expression,
        when_false: Expression,
        local_names: Names,
    ) -> Expression:
        # Only false and nil count as false. Python would also treat 0 as false.
        result = self.evaluate(test, local_names)
        if result is False or result is None:
            return when_false
        return when_true


def call_primitive(callee: Value, arguments: list[Value]) -> Value:
    if isinstance(callee, Primitive):
        return callee.operation(*arguments)
    raise ValueError(f"Not a function: {callee}")


def name_of(parameter: Expression) -> str:
    if isinstance(parameter, Symbol):
        return parameter.name
    raise ValueError(f"Not a name: {parameter}")
