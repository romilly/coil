"""Runs compiled COIL programs on a Pico Plus 2 W."""

from pathlib import Path
from tempfile import TemporaryDirectory

from coil.adapters.compiling_runner import CompilingRunner
from coil.adapters.debugger import Debugger
from coil.adapters.program_builder import (
    END_OF_INPUT,
    HEADER,
    RUNTIME,
    ProgramBuilder,
    find_labels,
)

BOARD_FILES = [
    "layout_pico.s",
    "registers_pico.s",
    "start_pico.s",
    "clock_pico.s",
    "psram_pico.s",
    "console_pico.s",
]

# The start of the SRAM, as in pico.ld.
RUNTIME_ADDRESS = 0x20000000


class PicoRunner(CompilingRunner):
    """Close this after use, so that another program can use the debug probe."""

    def __init__(self) -> None:
        self.builder = ProgramBuilder(BOARD_FILES, ["-T", str(RUNTIME / "pico.ld")])
        self.runtime = self.builder.build_runtime()
        self.runtime_labels = find_labels(self.runtime)
        self.debugger = Debugger()

    def run_assembly(self, assembly: str, input_text: str = "") -> str:
        with TemporaryDirectory() as folder:
            program = self.builder.build(assembly, Path(folder))
            labels = find_labels(program)
            self.debugger.load(program)
        return self.run_loaded_program(labels, input_text)

    def assembler_input(self, assembly: str) -> str:
        """Add what COIL's assembler needs to know about the runtime."""
        labels = self.runtime_labels
        # Leave out the names that this program does not use, to save time.
        words = set(assembly.replace(",", " ").split())
        names = [
            f".equ {name},{address}\n"
            for name, address in labels.items()
            if name in words
        ]
        return f"{labels['program_header']}\n{''.join(names)}{HEADER}{assembly}"

    def run_machine_code(self, machine_code: str, input_text: str = "") -> str:
        """Run a program from the output of COIL's assembler."""
        # The processor expects the lowest byte of each word first.
        words = [bytes.fromhex(line)[::-1] for line in machine_code.splitlines()]
        code = b"".join(words)
        start = self.runtime_labels["program_header"]
        if start + len(code) > self.runtime_labels["input_buffer"]:
            raise ValueError("The program does not fit in SRAM")
        self.debugger.load(self.runtime)
        self.debugger.write_bytes(start, code)
        return self.run_loaded_program(self.runtime_labels, input_text)

    def run_loaded_program(self, labels: dict[str, int], input_text: str) -> str:
        self.write_input(labels, input_text + END_OF_INPUT)
        self.debugger.run_from(labels["start_board"])
        return self.read_output(labels)

    def write_input(self, labels: dict[str, int], text: str) -> None:
        data = text.encode()
        if len(data) > labels["input_buffer_end"] - labels["input_buffer"]:
            raise ValueError("The input is too long for its buffer")
        self.debugger.write_bytes(labels["input_buffer"], data)

    def read_output(self, labels: dict[str, int]) -> str:
        start = labels["output_buffer"]
        end = self.debugger.read_word(labels["output_next"])
        return self.debugger.read_bytes(start, end - start).decode()

    def close(self) -> None:
        self.debugger.close()
