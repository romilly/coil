from collections.abc import Iterator
from concurrent.futures import Future, ProcessPoolExecutor
from contextlib import closing
from pathlib import Path

import pytest
from hamcrest import assert_that, equal_to

from coil.adapters.pico_runner import BOARD_FILES, RUNTIME_ADDRESS, PicoRunner
from coil.adapters.program_builder import (
    ASSEMBLER,
    COMPILER,
    PRINTER,
    Runtime,
    compile_to_assembly,
    join_printer,
    read_runtime,
    runtime_source,
)
from tests.shared_programs import RUNS, UNREADABLE

PROBES = list(Path("/dev/serial/by-id").glob("*Debugprobe*"))
pytestmark = pytest.mark.skipif(not PROBES, reason="No debug probe is connected")


@pytest.fixture(scope="module")
def runner() -> Iterator[PicoRunner]:
    """Share one runner, because connecting to the board is slow."""
    with closing(PicoRunner()) as pico_runner:
        yield pico_runner


@pytest.fixture(scope="module")
def assembly_of() -> Iterator[dict[str, Future[str]]]:
    """Compile the programs in other processes, while the board is running tests."""
    tools = [COMPILER.read_text(), ASSEMBLER.read_text()]
    sources = {*tools, *(source for source, _ in RUNS)}
    with ProcessPoolExecutor(max_workers=4) as pool:
        yield {source: pool.submit(compile_to_assembly, source) for source in sources}


@pytest.mark.parametrize(("source", "input_text"), RUNS)
def test_compiled_program_gives_expected_output(
    source: str,
    input_text: str,
    runner: PicoRunner,
    assembly_of: dict[str, Future[str]],
) -> None:
    if source in UNREADABLE:
        output = runner.run(source, input_text)
    else:
        output = runner.run_assembly(assembly_of[source].result(), input_text)
    assert_that(output, equal_to(RUNS[source, input_text]))


def test_every_word_of_the_psram_works(runner: PicoRunner) -> None:
    memory_test = (Path(__file__).parent / "data" / "memory_test.s").read_text()
    assert_that(runner.run_assembly(memory_test), equal_to("true"))


def test_heap_holds_more_than_sram_could(runner: PicoRunner) -> None:
    program = """
        (defn build [n items] (if (= n 0) items (build (- n 1) (cons n items))))
        (defn total [items sum]
          (if (empty? items) sum (total (rest items) (+ sum (first items)))))
        (total (build 40000 '()) 0)
    """
    assert_that(runner.run(program), equal_to("800020000"))


def test_compiler_on_the_pico_agrees_with_the_interpreter(
    runner: PicoRunner, assembly_of: dict[str, Future[str]]
) -> None:
    source = COMPILER.read_text()
    assembly_a = assembly_of[source].result()
    assembly_b = runner.run_assembly(assembly_a, source)
    # Comparing lines makes a difference easier to find in the test's report.
    assert assembly_b.splitlines() == assembly_a.splitlines()


def build_on_pico(
    source: str,
    runner: PicoRunner,
    assembly_of: dict[str, Future[str]],
    runtime: Runtime | None = None,
) -> str:
    """Compile and assemble a program on the board, and return its machine code.

    It will run on this runtime, or on the one that the PC built if there is none.
    """
    compiler = assembly_of[COMPILER.read_text()].result()
    assembly = runner.run_assembly(compiler, source)
    return assemble_on_pico(assembly, runner, assembly_of, runtime)


def assemble_on_pico(
    assembly: str,
    runner: PicoRunner,
    assembly_of: dict[str, Future[str]],
    runtime: Runtime | None = None,
) -> str:
    assembler = assembly_of[ASSEMBLER.read_text()].result()
    return runner.run_assembly(assembler, runner.assembler_input(assembly, runtime))


@pytest.mark.parametrize(
    ("source", "input_text", "expected"),
    [
        ("(+ 1 2)", "", "3"),
        ("(defn twice [f x] (f (f x))) (twice (fn [n] (* n 5)) 2)", "", "50"),
        ("(def a '(1 b (2))) (cons (read-character) a)", "A", "(65 1 b (2))"),
        ("(first 5)", "", "error"),
    ],
)
def test_program_is_built_and_run_on_the_pico(
    source: str,
    input_text: str,
    expected: str,
    runner: PicoRunner,
    assembly_of: dict[str, Future[str]],
) -> None:
    machine_code = build_on_pico(source, runner, assembly_of)
    assert_that(runner.run_machine_code(machine_code, input_text), equal_to(expected))


@pytest.fixture(scope="module")
def runtime_text(runner: PicoRunner, assembly_of: dict[str, Future[str]]) -> str:
    """The runtime that the board makes for itself, as COIL's assembler writes it."""
    compiler = assembly_of[COMPILER.read_text()].result()
    assembler = assembly_of[ASSEMBLER.read_text()].result()
    printer = runner.run_assembly(compiler, PRINTER.read_text())
    return runner.run_assembly(assembler, runtime_input(printer))


def runtime_input(printer: str) -> str:
    """What the assembler needs to read, to make a runtime with this printer."""
    source = join_printer(runtime_source(BOARD_FILES), printer)
    return f"{RUNTIME_ADDRESS}\n{source}"


@pytest.fixture(scope="module")
def coil_runtime(runtime_text: str) -> Runtime:
    return read_runtime(runtime_text)


@pytest.mark.parametrize(
    ("source", "input_text", "expected"),
    [
        ("(+ 1 2)", "", "3"),
        ("(def a '(1 b (2))) (cons (read-character) a)", "A", "(65 1 b (2))"),
        ("(first 5)", "", "error"),
        # This makes more garbage than the heap can hold.
        (
            "(defn churn [n] (if (= n 0) 'done (do (list 1 2 3 4) (churn (- n 1)))))"
            " (churn 300000)",
            "",
            "done",
        ),
    ],
)
def test_program_runs_on_the_runtime_that_the_pico_assembled(
    source: str,
    input_text: str,
    expected: str,
    runner: PicoRunner,
    assembly_of: dict[str, Future[str]],
    coil_runtime: Runtime,
) -> None:
    machine_code = build_on_pico(source, runner, assembly_of, coil_runtime)
    output = runner.run_machine_code(machine_code, input_text, coil_runtime)
    assert_that(output, equal_to(expected))


@pytest.fixture(scope="module")
def built_compiler(
    runner: PicoRunner, assembly_of: dict[str, Future[str]], coil_runtime: Runtime
) -> str:
    """The compiler's machine code. Share it, because it takes a while to build.

    It starts from the interpreter's assembly, which another test shows to be the same
    as the board's own.
    """
    assembly = assembly_of[COMPILER.read_text()].result()
    return assemble_on_pico(assembly, runner, assembly_of, coil_runtime)


def test_compiler_built_on_the_pico_compiles_itself_identically(
    runner: PicoRunner,
    assembly_of: dict[str, Future[str]],
    coil_runtime: Runtime,
    built_compiler: str,
) -> None:
    source = COMPILER.read_text()
    assembly = runner.run_machine_code(built_compiler, source, coil_runtime)
    assert assembly.splitlines() == assembly_of[source].result().splitlines()


def test_runtime_that_the_pico_assembled_builds_itself_identically(
    runner: PicoRunner,
    assembly_of: dict[str, Future[str]],
    runtime_text: str,
    coil_runtime: Runtime,
    built_compiler: str,
) -> None:
    # Copies built by the PC only turn the compiler and the assembler into COIL's
    # own machine code. That code then does the work, on the new runtime.
    assembly = assembly_of[ASSEMBLER.read_text()].result()
    built_assembler = assemble_on_pico(assembly, runner, assembly_of, coil_runtime)
    printer = runner.run_machine_code(built_compiler, PRINTER.read_text(), coil_runtime)
    second_runtime = runner.run_machine_code(
        built_assembler, runtime_input(printer), coil_runtime
    )
    assert second_runtime.splitlines() == runtime_text.splitlines()
