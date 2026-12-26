"""Runs compiled COIL programs on a Pico Plus 2 W."""

from pathlib import Path
from tempfile import TemporaryDirectory

from coil.adapters.compiling_runner import CompilingRunner
from coil.adapters.debugger import Debugger
from coil.adapters.program_builder import END_OF_INPUT, ProgramBuilder, find_labels


BOARD_FILES = ["start_pico.s", "clock_pico.s", "psram_pico.s", "console_pico.s"]


class PicoRunner(CompilingRunner):
    """Close this after use, so that another program can use the debug probe."""

    def __init__(self, heap_size: str = "7M") -> None:
        self.builder = ProgramBuilder(BOARD_FILES, "pico.ld", heap_size)
        self.debugger = Debugger()

    def run_assembly(self, assembly: str, input_text: str = "") -> str:
        with TemporaryDirectory() as folder:
            program = self.builder.build(assembly, Path(folder))
            labels = find_labels(program)
            self.debugger.load(program)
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
