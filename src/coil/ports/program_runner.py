from abc import ABC, abstractmethod


class ProgramRunner(ABC):
    """Runs COIL programs. Every implementation must give the same output."""

    @abstractmethod
    def run(self, source: str, input_text: str = "") -> str:
        """Return what the program writes, or else the value of its last expression."""
