from collections.abc import Iterator
from contextlib import closing
from pathlib import Path

import pytest
from hamcrest import assert_that, equal_to

from coil.adapters.pico_runner import PicoRunner

PROBES = list(Path("/dev/serial/by-id").glob("*Debugprobe*"))
pytestmark = pytest.mark.skipif(not PROBES, reason="No debug probe is connected")


@pytest.fixture(scope="module")
def runner() -> Iterator[PicoRunner]:
    with closing(PicoRunner()) as pico_runner:
        yield pico_runner


def test_compiled_program_gives_expected_output(runner: PicoRunner) -> None:
    assert_that(runner.run("42"), equal_to("42"))
