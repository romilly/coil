"""Compiles COIL programs, then assembles and links them with the runtime."""

import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from coil.interpreter import Interpreter

SOURCE_FOLDER = Path(__file__).parent.parent
COMPILER = SOURCE_FOLDER / "compiler.clj"
ASSEMBLER = SOURCE_FOLDER / "assembler.clj"
PRINTER = SOURCE_FOLDER / "printer.clj"
RUNTIME = SOURCE_FOLDER / "runtime"
RUNTIME_FILES = [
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
ASSEMBLE = ["riscv64-unknown-elf-as", *PROCESSOR, "-I", str(RUNTIME)]
LINK = ["riscv64-unknown-elf-ld", "-m", "elf32lriscv"]

# The runtime looks for this character, because a UART has no end of file.
END_OF_INPUT = "\x04"

# A program begins with the addresses that the runtime needs to know.
HEADER = ".word program\n.word globals_start\n.word globals_end\n"


class ProgramBuilder:
    """Builds programs for one board, which has its own console and memory layout."""

    def __init__(
        self,
        board_files: list[str],
        linker_script: str,
        heap_size: str,
        always_collect: bool = False,
    ) -> None:
        # The linker ignores the size unless it comes before the script.
        script = str(RUNTIME / linker_script)
        self.layout = [f"--defsym=HEAP_SIZE={heap_size}", "-T", script]
        self.runtime_folder = TemporaryDirectory()
        folder = Path(self.runtime_folder.name)
        option = f"--defsym=ALWAYS_COLLECT={int(always_collect)}"
        self.runtime = [
            assemble(RUNTIME / name, folder, option)
            for name in [*RUNTIME_FILES, *board_files]
        ]
        self.runtime.append(assemble_printer(folder))

    def build(self, assembly: str, folder: Path) -> Path:
        """Assemble the program and link it with the runtime."""
        source = folder / "program.s"
        source.write_text(HEADER + assembly)
        return self.link([assemble(source, folder), *self.runtime], folder)

    def build_runtime(self) -> Path:
        """Link the runtime on its own, for programs that COIL's assembler builds."""
        return self.link(self.runtime, Path(self.runtime_folder.name))

    def link(self, objects: list[str], folder: Path) -> Path:
        linked = folder / "program.elf"
        run_tool([*LINK, *self.layout, *objects, "-o", str(linked)])
        return linked


def assemble_printer(folder: Path) -> str:
    """Compile the printer, a COIL program that the runtime runs after another."""
    source = folder / "printer.s"
    # The Pico cannot load a word unless its address is a multiple of 4.
    label = ".balign 4\n.globl printer_header\nprinter_header:\n"
    source.write_text(label + HEADER + compile_to_assembly(PRINTER.read_text()))
    return assemble(source, folder)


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


def find_labels(program: Path) -> dict[str, int]:
    """Return the address of every global label in a program."""
    lines = run_tool(["riscv64-unknown-elf-nm", "-g", str(program)]).splitlines()
    return {name: int(address, 16) for address, _, name in map(str.split, lines)}
