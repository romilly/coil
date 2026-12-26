# COIL

COIL (Compiler Oriented Interpretive Language) is a small functional language with Clojure-style syntax. Its compiler is written in COIL itself and runs on the RISC-V cores of a Pimoroni Pico Plus 2 W, a board based on the Raspberry Pi RP2350 chip.

The project is educational: a student should be able to read all of it. When readability and speed conflict, readability wins.

**Status:** COIL compiles itself, on a Pico Plus 2 W as well as on a PC. The compiler writes identical assembly for its own source whether it is run by the Python interpreter, compiled and run under QEMU, or compiled and run on the board. An assembler, also written in COIL, gives the same machine code as the GNU assembler does. Together they let the board build and run programs, including the compiler and COIL's own runtime, which then makes an identical copy of itself. The PC still builds the first copy of each part, and a debugger passes the text from each step to the next. See the [project brief](plan/PROJECT_BRIEF.md) for the design and milestones.

## Development

You need Python 3.12 or later. Some tests are skipped unless you also have QEMU, the RISC-V assembler and linker, and Clojure. On Ubuntu-based systems:

```bash
sudo apt install qemu-system-misc binutils-riscv64-unknown-elf clojure
```

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements-test.txt
pip install -e .
pytest
```

### Running on a Pico Plus 2 W

The tests also run compiled programs on a Pimoroni Pico Plus 2 W, if one is connected through a debug probe. They are skipped if there is no probe. You need no soldering, and the board's flash is not changed.

You need:

- a Pico Plus 2 W. COIL uses its 8 MB of PSRAM, which a Raspberry Pi Pico 2 does not have. The Pico Plus 2 without wireless should also work, but has not been tried.
- a Raspberry Pi Debug Probe, or a spare Pico or Pico W with header pins to act as one. The tests have only been tried with a Pico W.
- a 3-pin JST-SH debug cable. For a spare Pico, the other end must have loose pins.

1. To use a spare Pico as the probe, hold down its BOOTSEL button while you plug it in, then copy `debugprobe_on_pico.uf2` onto it from the [debugprobe releases](https://github.com/raspberrypi/debugprobe/releases/latest). This replaces the program that is on it.
2. With both boards unplugged, connect them. The colours are those of Raspberry Pi's cables:

   | Spare Pico | Pico Plus 2 W debug connector | Colour |
   |---|---|---|
   | GP2 (pin 4) | SWCLK | orange |
   | GND (pin 3) | GND | black |
   | GP3 (pin 5) | SWDIO | yellow |

3. Download `openocd` for your computer from the [pico-sdk-tools releases](https://github.com/raspberrypi/pico-sdk-tools/releases/latest), and unpack it into `~/tools/openocd`. The version in Ubuntu does not support the board's RISC-V cores. It also needs a library: `sudo apt install libhidapi-hidraw0`.
4. On Linux, allow yourself to use the probe without `sudo`. You must be in the `plugdev` group.

   ```bash
   echo 'SUBSYSTEM=="usb", ATTRS{idVendor}=="2e8a", MODE="0660", GROUP="plugdev"' | sudo tee /etc/udev/rules.d/60-raspberry-pi.rules
   sudo udevadm control --reload
   ```

5. Plug both boards into the computer, and run `pytest tests/test_compiled_on_pico.py`.

Afterwards, press RESET on the Pico Plus 2 W to go back to the program in its flash.

## Licence

[MIT](LICENSE)
