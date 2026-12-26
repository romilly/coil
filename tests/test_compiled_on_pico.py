from collections.abc import Iterator
from concurrent.futures import Future, ProcessPoolExecutor
from concurrent.futures import Future, ProcessPoolExecutor
from contextlib import closing
from pathlib import Path

import pytest
from hamcrest import assert_that, equal_to

from coil.adapters.pico_runner import PicoRunner
from coil.adapters.program_builder import COMPILER, compile_to_assembly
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
    sources = {COMPILER.read_text(), *(source for source, _ in RUNS)}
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
