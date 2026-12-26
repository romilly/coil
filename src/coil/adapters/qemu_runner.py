"""Runs compiled COIL programs on an emulated RISC-V processor."""

from pathlib import Path
from tempfile import TemporaryDirectory

from coil.adapters.compiling_runner import CompilingRunner
from coil.adapters.program_builder import (
    END_OF_INPUT,
    RUNTIME,
    ProgramBuilder,
    run_tool,
)

MACHINE = ["-machine", "virt", "-bios", "none"]
# Connect the emulated UART to standard input and output, and nothing else.
CONSOLE = ["-display", "none", "-monitor", "none", "-serial", "stdio"]
EMULATE = ["qemu-system-riscv32", *MACHINE, *CONSOLE]

BOARD_FILES = ["console_qemu.s"]


class QemuRunner(CompilingRunner):
    def __init__(self, heap_size: str = "64M", always_collect: bool = False) -> None:
        # The linker ignores the size unless it comes before the script.
        layout = [f"--defsym=HEAP_SIZE={heap_size}", "-T", str(RUNTIME / "qemu.ld")]
        self.builder = ProgramBuilder(BOARD_FILES, layout, always_collect)

    def run_assembly(self, assembly: str, input_text: str = "") -> str:
        with TemporaryDirectory() as folder:
            program = self.builder.build(assembly, Path(folder))
            return run_tool([*EMULATE, "-kernel", str(program)], input_text + END_OF_INPUT)
