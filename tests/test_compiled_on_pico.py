from collections.abc import Iterator
from contextlib import closing
from pathlib import Path

import pytest
from hamcrest import assert_that, equal_to

from coil.adapters.pico_runner import PicoRunner
from tests.shared_programs import RUNS

PROBES = list(Path("/dev/serial/by-id").glob("*Debugprobe*"))
pytestmark = pytest.mark.skipif(not PROBES, reason="No debug probe is connected")


@pytest.fixture(scope="module")
def runner() -> Iterator[PicoRunner]:
    """Share one runner, because connecting to the board is slow."""
    with closing(PicoRunner()) as pico_runner:
        yield pico_runner


@pytest.mark.parametrize(("source", "input_text"), RUNS)
def test_compiled_program_gives_expected_output(
    source: str, input_text: str, runner: PicoRunner
) -> None:
    output = runner.run(source, input_text)
    assert_that(output, equal_to(RUNS[source, input_text]))
