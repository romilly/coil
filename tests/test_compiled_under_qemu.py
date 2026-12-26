import shutil

import pytest
from hamcrest import assert_that, equal_to

from coil.adapters.qemu_runner import QemuRunner
from tests.shared_programs import PROGRAMS

# The shared programs that the compiler can handle so far.
COMPILED_SO_FAR = ["42", "+5", "-1073741824"]

pytestmark = pytest.mark.skipif(
    shutil.which("qemu-system-riscv32") is None, reason="QEMU is not installed"
)


@pytest.mark.parametrize("source", COMPILED_SO_FAR)
def test_compiled_program_gives_expected_output(source: str) -> None:
    assert_that(QemuRunner().run(source), equal_to(PROGRAMS[source]))
