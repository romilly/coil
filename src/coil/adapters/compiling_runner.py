"""What the runners of compiled programs have in common."""

from abc import abstractmethod

from coil.adapters.program_builder import compile_to_assembly
from coil.ports.program_runner import ProgramRunner


class CompilingRunner(ProgramRunner):
    def run(self, source: str, input_text: str = "") -> str:
        try:
            assembly = compile_to_assembly(source)
        except Exception:
            # The compiler could not read the program.
            return "error"
        return self.run_assembly(assembly, input_text)

    @abstractmethod
    def run_assembly(self, assembly: str, input_text: str = "") -> str:
        """Build the program, run it, and return its output."""
