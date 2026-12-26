import shutil

import pytest

from coil.adapters.program_builder import COMPILER, compile_to_assembly
from coil.adapters.qemu_runner import QemuRunner

pytestmark = pytest.mark.skipif(
    shutil.which("qemu-system-riscv32") is None, reason="QEMU is not installed"
)


def test_compiled_compiler_compiles_itself_identically() -> None:
    source = COMPILER.read_text()
    assembly_a = compile_to_assembly(source)
    assembly_b = QemuRunner().run_assembly(assembly_a, source)
    assert assembly_b.splitlines() == assembly_a.splitlines()
