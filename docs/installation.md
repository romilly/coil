# Installation

COIL needs Python 3.12 or later. It has been used only on Linux Mint.

## Install COIL

```bash
python3 -m venv venv
source venv/bin/activate
pip install git+https://github.com/romilly/coil.git
```

This is enough to use [the REPL](repl.md), and to see the assembly that the compiler writes.

## Add the tools you need

| To do this | Also install |
|---|---|
| Run compiled programs on an emulated processor | QEMU and the RISC-V tools |
| Run programs on a Pico Plus 2 W | the RISC-V tools and `openocd`: see [Run COIL on a Pico Plus 2 W](run-on-a-pico.md) |
| Work on COIL itself | see [For developers](developers.md) |

On Linux Mint or Ubuntu, this installs QEMU and the RISC-V tools:

```bash
sudo apt install qemu-system-misc binutils-riscv64-unknown-elf
```

## Check that it works

Start the REPL with `python -m coil`, and type `(+ 1 2)`. COIL should answer `3`. Press Ctrl-D to leave.

You can also run programs from Python:

```python
from coil.interpreter import Interpreter

print(Interpreter().run("(+ 1 2)"))
```

```text
3
```

If you installed QEMU and the RISC-V tools, try them too:

```python
from coil.adapters.qemu_runner import QemuRunner

print(QemuRunner().run("(+ 1 2)"))
```

```text
3
```

---

[All documentation](index.md) · [COIL on GitHub](https://github.com/romilly/coil)
