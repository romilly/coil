"""Checks the expected output of the shared programs against real Clojure."""

import json
import shutil
import subprocess
from pathlib import Path

import pytest
from hamcrest import assert_that, equal_to

from coil.adapters.program_builder import COMPILER
from coil.interpreter import Interpreter
from tests.shared_programs import PROGRAMS, RUNS, UNREADABLE

RUNNER = Path(__file__).parent / "run_programs.clj"

# What Clojure prints for the programs where COIL differs on purpose.
KNOWN_DIFFERENCES: dict[str, str] = {
    # COIL integers have 31 bits, and Clojure's have 64.
    "1073741824": "1073741824",
    "-1073741825": "-1073741825",
    "(+ 1073741823 1)": "1073741824",
    "(* 1073741823 2)": "2147483646",
    "(quot -1073741824 -1)": "1073741824",
    "(bit-shift-left 1 30)": "1073741824",
    "(bit-shift-left 1 31)": "2147483648",
    # COIL leaves out octal integers.
    "010": "8",
    # COIL has no vectors, so square brackets make a list.
    "'[a b]": "[a b]",
    # Clojure gives an empty program the value nil.
    "": "nil",
    "; only a comment": "nil",
    # Tail calls use up the stack in Clojure, unless they are written with recur.
    "(defn countdown [n] (if (= n 0) n (countdown (+ n -1)))) (countdown 100000)": "error",
    "(defn down [n] (let [m (- n 1)] (cond (= n 0) 0 true (down m)))) (down 100000)": "error",
    "(declare b) (defn a [n] (b n 1)) (defn b [n m] (if (= n 0) m (a (- n m)))) (a 100000)": "error",
}


# The compiler is a COIL program too. Its input is the program to compile.
# Loading it takes Clojure a while, so compile all the readable programs as one.
READABLE = "\n".join(source for source in PROGRAMS if source not in UNREADABLE)
TO_COMPILE = [READABLE, *UNREADABLE]
COMPILER_RUNS = [(COMPILER.read_text(), source) for source in TO_COMPILE]


@pytest.fixture(scope="module")
def clojure_output() -> dict[tuple[str, str], str]:
    """Run everything at once, because Clojure is slow to start."""
    if shutil.which("clojure") is None:
        pytest.skip("Clojure is not installed")
    runs = [*RUNS, *COMPILER_RUNS]
    result = subprocess.run(
        ["clojure", str(RUNNER)],
        input="".join(json.dumps(run) + "\n" for run in runs),
        capture_output=True,
        text=True,
        check=True,
        timeout=60,
    )
    outputs = [json.loads(line) for line in result.stdout.splitlines()]
    return dict(zip(runs, outputs, strict=True))


@pytest.mark.parametrize(("source", "input_text"), RUNS)
def test_clojure_agrees(
    source: str, input_text: str, clojure_output: dict[tuple[str, str], str]
) -> None:
    expected = KNOWN_DIFFERENCES.get(source, RUNS[source, input_text])
    assert_that(clojure_output[source, input_text], equal_to(expected))


@pytest.mark.parametrize("source", TO_COMPILE, ids=["readable", *UNREADABLE])
def test_compiler_writes_the_same_assembly_under_clojure(
    source: str, clojure_output: dict[tuple[str, str], str]
) -> None:
    assembly = clojure_output[COMPILER.read_text(), source]
    expected = Interpreter().run(COMPILER.read_text(), source)
    assert_that(assembly, equal_to(expected))
