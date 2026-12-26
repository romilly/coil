"""Compiles COIL programs, then assembles and links them with the runtime."""

import subprocess
from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory

from coil.interpreter import Interpreter

SOURCE_FOLDER = Path(__file__).parent.parent
COMPILER = SOURCE_FOLDER / "compiler.clj"
ASSEMBLER = SOURCE_FOLDER / "assembler.clj"
PRINTER = SOURCE_FOLDER / "printer.clj"
RUNTIME = SOURCE_FOLDER / "runtime"
# The files are joined in this order. The first holds only names for the others,
# and the code at the start of the second is where QEMU begins.
RUNTIME_FILES = [
    "values.s",
    "start.s",
    "errors.s",
    "globals.s",
    "heap.s",
    "arguments.s",
    "primitives.s",
    "functions.s",
    "lists.s",
    "symbols.s",
    "kinds.s",
    "equality.s",
    "text.s",
    "labels.s",
    "arithmetic.s",
]

PROCESSOR = ["-march=rv32imac", "-mabi=ilp32"]
ASSEMBLE = ["riscv64-unknown-elf-as", *PROCESSOR]
COPY_CODE = ["riscv64-unknown-elf-objcopy", "-O", "binary"]
LINK = ["riscv64-unknown-elf-ld", "-m", "elf32lriscv"]

# Without this line, the runtime collects garbage every time it makes a cell.
SKIP_COLLECTOR = "        bltu    s1, s3, make_cell_now\n"

# The runtime looks for this character, because a UART has no end of file.
END_OF_INPUT = "\x04"

# A program begins with the addresses that the runtime needs to know.
HEADER = ".word program\n.word globals_start\n.word globals_end\n"


@dataclass(frozen=True)
class Runtime:
    """A runtime that is ready to load, and the names that it shares."""

    code: bytes
    names: dict[str, int]


class ProgramBuilder:
    """Builds programs for one board, which has its own console and memory layout.

    The layout is a list of options for the linker.
    """

    def __init__(
        self,
        board_files: list[str],
        layout: list[str],
        always_collect: bool = False,
    ) -> None:
        self.layout = layout
        self.runtime_folder = TemporaryDirectory()
        folder = Path(self.runtime_folder.name)
        self.runtime = assemble(
            runtime_with_printer(board_files, always_collect), folder / "runtime.o"
        )

    def build(self, assembly: str, folder: Path) -> Path:
        """Assemble the program and link it with the runtime."""
        program = assemble(HEADER + assembly, folder / "program.o")
        return self.link([self.runtime, program], folder)

    def build_runtime(self) -> Runtime:
        """Link the runtime on its own, for programs that COIL's assembler builds."""
        folder = Path(self.runtime_folder.name)
        linked, code = self.link([self.runtime], folder), folder / "runtime.bin"
        run_tool([*COPY_CODE, str(linked), str(code)])
        return Runtime(code.read_bytes(), find_labels(linked))

    def link(self, objects: list[str], folder: Path) -> Path:
        linked = folder / "program.elf"
        run_tool([*LINK, *self.layout, *objects, "-o", str(linked)])
        return linked


def runtime_source(board_files: list[str], always_collect: bool = False) -> str:
    """Join the runtime's files. An option for testing makes it always collect."""
    files = [RUNTIME / name for name in [*RUNTIME_FILES, *board_files]]
    source = "\n".join(file.read_text() for file in files)
    if not always_collect:
        return source
    if SKIP_COLLECTOR not in source:
        raise ValueError("The line that skips the garbage collector has changed")
    return source.replace(SKIP_COLLECTOR, "")


def runtime_with_printer(board_files: list[str], always_collect: bool = False) -> str:
    runtime = runtime_source(board_files, always_collect)
    return join_printer(runtime, compile_to_assembly(PRINTER.read_text()))


def join_printer(runtime: str, printer: str) -> str:
    """Put the printer after the runtime, and mark where a program will go.

    The printer's labels may have the same names as those in a program, such as L1.
    That does no harm, because they are not marked .global.
    """
    return (
        f"{runtime}\n.balign 4\nprinter_header:\n{HEADER}{printer}"
        ".global program_header\nprogram_header:\n"
    )


def compile_to_assembly(source: str) -> str:
    """If the compiler cannot read the program, raise an exception that says why."""
    return Interpreter().run_unguarded(COMPILER.read_text(), source)


def assemble(assembly: str, object_file: Path) -> str:
    """Assemble some code on its own, so that its labels stay private."""
    run_tool([*ASSEMBLE, "-", "-o", str(object_file)], assembly)
    return str(object_file)


def read_runtime(text: str) -> Runtime:
    """Read a runtime from the output of COIL's assembler."""
    # The names come after the machine code, on lines such as  .equ stop,0x20000004
    code, *definitions = text.split(".equ ")
    pairs = [definition.split(",") for definition in definitions]
    return Runtime(read_code(code), {name: int(value, 16) for name, value in pairs})


def read_code(machine_code: str) -> bytes:
    # The processor expects the lowest byte of each word first.
    return b"".join(bytes.fromhex(line)[::-1] for line in machine_code.splitlines())


def run_tool(command: list[str], input_text: str = "") -> str:
    result = subprocess.run(
        command, input=input_text, capture_output=True, text=True, timeout=60
    )
    if result.returncode != 0:
        raise RuntimeError(f"{command[0]} failed:\n{result.stderr}")
    return result.stdout


def find_labels(program: Path) -> dict[str, int]:
    """Return the address of every global label in a program."""
    lines = run_tool(["riscv64-unknown-elf-nm", "-g", str(program)]).splitlines()
    return {name: int(address, 16) for address, _, name in map(str.split, lines)}
