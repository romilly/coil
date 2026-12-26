# Five Minute Tutorial

You will write a function that works through a list, see the assembly that COIL makes from it, and run that on an emulated RISC-V processor.

Do the [Two Minute Tutorial](two-minute-tutorial.md) first. You also need QEMU and the RISC-V tools. On Linux Mint or Ubuntu:

```bash
sudo apt install qemu-system-misc binutils-riscv64-unknown-elf
```

## Add up a list

This time you will use COIL from Python, because the compiler is not part of the prompt. Start `python`, or open a Jupyter notebook, and type:

```python
from coil.interpreter import Interpreter

program = """
(defn total [items]
  (if (empty? items)
    0
    (+ (first items) (total (rest items)))))

(total '(1 2 3 4))
"""

print(Interpreter().run(program))
```

```text
10
```

`total` calls itself. The total of an empty list is 0. For any other list, it is the first item plus the total of the rest.

## Look at the assembly

COIL's compiler turns a program into instructions for a RISC-V processor. Start with something tiny:

```python
from coil.adapters.program_builder import compile_to_assembly

print(compile_to_assembly("42"))
```

```text
program:
li a0,42*2+1
j print_last_value
.data
.balign 4
globals_start:
globals_end:
```

The second line loads the number 42 into a register called `a0`. COIL stores each integer as twice its value plus 1, which is how it tells integers from other values. The next line jumps to the code that prints the answer.

Now try `print(compile_to_assembly(program))`. It writes more than 100 lines. See if you can find `"global:total"`, the word of memory that holds your function.

## Run the compiled program

```python
from coil.adapters.qemu_runner import QemuRunner

qemu = QemuRunner()
print(qemu.run(program))
```

```text
10
```

The answer is the same, but this time the Python interpreter did not work it out. COIL compiled your program, and QEMU ran the machine code.

## Where next?

- [How the compiler works](how-the-compiler-works.md) follows a program all the way to machine code.
- [Run COIL on a Pico Plus 2 W](run-on-a-pico.md) uses a real processor.
- [The language](language.md) lists everything that COIL can do.

---

[All documentation](index.md) · [COIL on GitHub](https://github.com/romilly/coil)
