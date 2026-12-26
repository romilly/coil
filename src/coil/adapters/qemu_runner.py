"""Runs compiled COIL programs on an emulated RISC-V processor."""

from pathlib import Path
from tempfile import TemporaryDirectory

from coil.adapters.program_builder import (
    ProgramBuilder,
    compile_to_assembly,
    run_tool,
)
from coil.ports.program_runner import ProgramRunner

MACHINE = ["-machine", "virt", "-bios", "none"]
# Connect the emulated UART to standard input and output, and nothing else.
CONSOLE = ["-display", "none", "-monitor", "none", "-serial", "stdio"]
EMULATE = ["qemu-system-riscv32", *MACHINE, *CONSOLE]

# A UART has no end of file, so the runtime looks for this character.
END_OF_INPUT = "\x04"


class QemuRunner(ProgramRunner):
    def __init__(self, heap_size: str = "64M", always_collect: bool = False) -> None:
        self.builder = ProgramBuilder(
            "console_qemu.s", "qemu.ld", heap_size, always_collect
        )

    def run(self, source: str, input_text: str = "") -> str:
        try:
            assembly = compile_to_assembly(source)
        except Exception:
            # The compiler could not read the program.
            return "error"
        return self.run_assembly(assembly, input_text)

    def run_assembly(self, assembly: str, input_text: str = "") -> str:
        with TemporaryDirectory() as folder:
            program = self.builder.build(assembly, Path(folder))
            return run_tool([*EMULATE, "-kernel", str(program)], input_text + END_OF_INPUT)
