"""Compiles COIL programs and runs them on an emulated RISC-V processor."""

import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from coil.interpreter import Interpreter
from coil.ports.program_runner import ProgramRunner

SOURCE_FOLDER = Path(__file__).parent.parent
COMPILER = SOURCE_FOLDER / "compiler.clj"
RUNTIME = SOURCE_FOLDER / "runtime"
RUNTIME_FILES = [
    "start.s",
    "errors.s",
    "globals.s",
    "heap.s",
    "functions.s",
    "lists.s",
    "symbols.s",
    "kinds.s",
    "equality.s",
    "text.s",
    "labels.s",
    "arithmetic.s",
    "print_value.s",
    "console_qemu.s",
]

PROCESSOR = ["-march=rv32imac", "-mabi=ilp32"]
ASSEMBLE = ["riscv64-unknown-elf-as", *PROCESSOR, "-I", str(RUNTIME)]
LINK = ["riscv64-unknown-elf-ld", "-m", "elf32lriscv"]
LINKER_SCRIPT = ["-T", str(RUNTIME / "qemu.ld")]
MACHINE = ["-machine", "virt", "-bios", "none"]
# Connect the emulated UART to standard input and output, and nothing else.
CONSOLE = ["-display", "none", "-monitor", "none", "-serial", "stdio"]
EMULATE = ["qemu-system-riscv32", *MACHINE, *CONSOLE]

# A UART has no end of file, so the runtime looks for this character.
END_OF_INPUT = "\x04"


class QemuRunner(ProgramRunner):
    def __init__(self, heap_size: str = "64M", always_collect: bool = False) -> None:
        self.heap_size = heap_size
        self.runtime_folder = TemporaryDirectory()
        folder = Path(self.runtime_folder.name)
        option = f"--defsym=ALWAYS_COLLECT={int(always_collect)}"
        self.runtime = [
            assemble(RUNTIME / name, folder, option) for name in RUNTIME_FILES
        ]

    def run(self, source: str, input_text: str = "") -> str:
        try:
            assembly = compile_to_assembly(source)
        except Exception:
            # The compiler could not read the program.
            return "error"
        return self.run_assembly(assembly, input_text)

    def run_assembly(self, assembly: str, input_text: str = "") -> str:
        with TemporaryDirectory() as folder:
            program = self.build(assembly, Path(folder))
            return run_tool([*EMULATE, "-kernel", str(program)], input_text + END_OF_INPUT)

    def build(self, assembly: str, folder: Path) -> Path:
        """Assemble the program and link it with the runtime."""
        source = folder / "program.s"
        source.write_text(assembly)
        program = folder / "program.elf"
        objects = [assemble(source, folder), *self.runtime]
        # The linker ignores the size unless it comes before the script.
        layout = [f"--defsym=HEAP_SIZE={self.heap_size}", *LINKER_SCRIPT]
        run_tool([*LINK, *layout, *objects, "-o", str(program)])
        return program


def compile_to_assembly(source: str) -> str:
    """If the compiler cannot read the program, raise an exception that says why."""
    return Interpreter().run_unguarded(COMPILER.read_text(), source)


def assemble(source: Path, folder: Path, *options: str) -> str:
    """Assemble one file on its own, so that its labels stay private."""
    object_file = str(folder / source.with_suffix(".o").name)
    run_tool([*ASSEMBLE, *options, str(source), "-o", object_file])
    return object_file


def run_tool(command: list[str], input_text: str = "") -> str:
    result = subprocess.run(
        command, input=input_text, capture_output=True, text=True, timeout=60
    )
    if result.returncode != 0:
        raise RuntimeError(f"{command[0]} failed:\n{result.stderr}")
    return result.stdout
