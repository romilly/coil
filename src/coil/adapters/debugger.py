"""Controls the RP2350 on a Pico through a debug probe, using openocd."""

import socket
import subprocess
import time
from pathlib import Path

# The version that Raspberry Pi publishes. Others do not support its RISC-V cores.
OPENOCD_FOLDER = Path.home() / "tools" / "openocd"
SELECT_RISCV = Path(__file__).parent / "select_riscv.cfg"

OPENOCD = [str(OPENOCD_FOLDER / "openocd"), "-s", str(OPENOCD_FOLDER / "scripts")]
# Name the probe's USB identity, or openocd wastes time asking the Pico itself.
FIND_PROBE = "cmsis_dap_vid_pid 0x2e8a 0x000c; adapter speed 5000"
PROBE = ["-f", "interface/cmsis-dap.cfg", "-c", FIND_PROBE]
CHIP = ["-f", "target/rp2350.cfg"]
RISCV_CORE = ["-c", "set USE_CORE { rv0 }"]
ONE_PORT = ["-c", "gdb_port disabled; telnet_port disabled; tcl_port 6666"]

ADDRESS = ("localhost", 6666)
# Openocd puts this character at the end of every command and every reply.
END_OF_MESSAGE = b"\x1a"


class Debugger:
    """Keeps openocd running until it is closed, because starting it is slow."""

    def __init__(self) -> None:
        # This fails if RISC-V is already selected, which does no harm. If it
        # fails for another reason, so will the next command.
        select = [*OPENOCD, *PROBE, *CHIP, "-f", str(SELECT_RISCV)]
        subprocess.run(select, capture_output=True, timeout=20)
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
        if count == 0:
            return b""
        numbers = self.command(f"read_memory {address} 8 {count}").split()
        return bytes(int(number, 16) for number in numbers)

    def read_word(self, address: int) -> int:
        return int(self.command(f"read_memory {address} 32 1"), 16)

    def write_bytes(self, address: int, data: bytes) -> None:
        numbers = " ".join(str(byte) for byte in data)
        self.command(f"write_memory {address} 8 {{{numbers}}}")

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
