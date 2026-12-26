# COIL

COIL (Compiler Oriented Interpretive Language) is a small functional language with Clojure-style syntax. Its compiler will be written in COIL itself and will run on the RISC-V cores of a Raspberry Pi Pico 2.

The project is educational: a student should be able to read all of it. When readability and speed conflict, readability wins.

**Status:** COIL compiles itself. The compiler, run by the Python interpreter, and the same compiler, compiled and run under QEMU, write identical assembly for its own source. Compiled programs have a garbage collector. They also run on a Pico 2, from SRAM. Compiling the compiler on the Pico is next, which needs its PSRAM. See the [project brief](plan/PROJECT_BRIEF.md) for the design and milestones.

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

## Licence

[MIT](LICENSE)
