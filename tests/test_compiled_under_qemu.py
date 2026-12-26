import shutil

import pytest
from hamcrest import assert_that, equal_to

from coil.adapters.qemu_runner import QemuRunner
from tests.shared_programs import RUNS

pytestmark = pytest.mark.skipif(
    shutil.which("qemu-system-riscv32") is None, reason="QEMU is not installed"
)


@pytest.fixture(scope="module")
def runner() -> QemuRunner:
    """Share one runner, because it assembles the runtime when it is made."""
    return QemuRunner()


@pytest.mark.parametrize(("source", "input_text"), RUNS)
def test_compiled_program_gives_expected_output(
    source: str, input_text: str, runner: QemuRunner
) -> None:
    output = runner.run(source, input_text)
    assert_that(output, equal_to(RUNS[source, input_text]))
