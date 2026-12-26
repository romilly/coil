"""Controls the RP2350 on a Pico through a debug probe, using openocd."""

import socket
import subprocess
import time
from pathlib import Path

from coil.adapters.program_builder import run_tool

# The version that Raspberry Pi publishes. Others do not support its RISC-V cores.
OPENOCD_FOLDER = Path.home() / "tools" / "openocd"
SELECT_RISCV = Path(__file__).parent / "select_riscv.cfg"

OPENOCD = [str(OPENOCD_FOLDER / "openocd"), "-s", str(OPENOCD_FOLDER / "scripts")]
# Name the probe's USB identity, or openocd wastes time asking the Pico itself.
FIND_PROBE = "cmsis-dap vid_pid 0x2e8a 0x000c; adapter speed 5000"
PROBE = ["-f", "interface/cmsis-dap.cfg", "-c", FIND_PROBE]
CHIP = ["-f", "target/rp2350.cfg"]
# This stops the Arm cores in the boot ROM, before they start what is in the flash.
RESET_CHIP = ["-f", "target/rp2350-rescue.cfg"]
ARM_CORE = ["-c", "set USE_CORE { cm0 }"]
RISCV_CORE = ["-c", "set USE_CORE { rv0 }"]
ONE_PORT = ["-c", "gdb_port disabled; telnet_port disabled; tcl_port 6666"]

ADDRESS = ("localhost", 6666)
# Openocd puts this character at the end of every command and every reply.
END_OF_MESSAGE = b"\x1a"
# Openocd refuses to read or write more bytes than this at once.
LARGEST_TRANSFER = 65536


class Debugger:
    """Keeps openocd running until it is closed, because starting it is slow."""

    def __init__(self) -> None:
        # Start from the same state every time, whatever was running before.
        run_tool([*OPENOCD, *PROBE, *RESET_CHIP, "-c", "shutdown"])
        run_tool([*OPENOCD, *PROBE, *ARM_CORE, *CHIP, "-f", str(SELECT_RISCV)])
        serve = [*OPENOCD, *PROBE, *ONE_PORT, *RISCV_CORE, *CHIP, "-c", "init"]
        self.process = subprocess.Popen(serve, stderr=subprocess.DEVNULL)
        self.connection = self.connect()
        self.command("halt")

    def connect(self) -> socket.socket:
        for _ in range(100):
            try:
                return socket.create_connection(ADDRESS, timeout=60)
            except ConnectionRefusedError:
                time.sleep(0.05)
        self.process.kill()
        raise RuntimeError("Could not connect to openocd")

    def command(self, command: str) -> str:
        """Send a command to openocd and return its result."""
        # The reply begins with 0, or with 1 if the command failed.
        checked = f'format "%d%s" [catch {{{command}}} result] $result'
        self.connection.sendall(checked.encode() + END_OF_MESSAGE)
        reply = b""
        while not reply.endswith(END_OF_MESSAGE):
            received = self.connection.recv(65536)
            if not received:
                raise RuntimeError("Openocd stopped")
            reply += received
        text = reply[:-1].decode()
        if not text.startswith("0"):
            raise RuntimeError(f"{command} failed: {text[1:]}")
        return text[1:]

    def read_bytes(self, address: int, count: int) -> bytes:
        numbers: list[str] = []
        for start in range(0, count, LARGEST_TRANSFER):
            size = min(LARGEST_TRANSFER, count - start)
            numbers += self.command(f"read_memory {address + start} 8 {size}").split()
        return bytes(int(number, 16) for number in numbers)

    def read_word(self, address: int) -> int:
        return int(self.command(f"read_memory {address} 32 1"), 16)

    def write_bytes(self, address: int, data: bytes) -> None:
        for start in range(0, len(data), LARGEST_TRANSFER):
            piece = data[start : start + LARGEST_TRANSFER]
            numbers = " ".join(str(byte) for byte in piece)
            self.command(f"write_memory {address + start} 8 {{{numbers}}}")

    def run_from(self, start: int) -> None:
        """Run from this address until the program halts."""
        self.command(f"resume {start}")
        self.command("wait_halt 30000")

    def load(self, program: Path) -> None:
        self.command(f"load_image {program}")

    def close(self) -> None:
        self.connection.close()
        self.process.terminate()
        self.process.wait()
