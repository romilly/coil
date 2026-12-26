import shutil

import pytest
from hamcrest import assert_that, equal_to

from coil.adapters.qemu_runner import QemuRunner
from tests.shared_programs import COMPILED_SO_FAR, PROGRAMS

pytestmark = pytest.mark.skipif(
    shutil.which("qemu-system-riscv32") is None, reason="QEMU is not installed"
)


@pytest.fixture(scope="module")
def runner() -> QemuRunner:
    """Share one runner, because it assembles the runtime when it is made."""
    return QemuRunner()


@pytest.mark.parametrize("source", COMPILED_SO_FAR)
def test_compiled_program_gives_expected_output(source: str, runner: QemuRunner) -> None:
    assert_that(runner.run(source), equal_to(PROGRAMS[source]))
