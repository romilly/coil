# Build a program on the Pico

Normally the PC compiles and assembles a program, and the Pico only runs it. This guide has the Pico do all three. First follow [Run COIL on a Pico Plus 2 W](run-on-a-pico.md).

The compiler and the assembler are COIL programs, so the board can run them like any others. The PC only passes the text from each step to the next.

```python
from contextlib import closing

from coil.adapters.pico_runner import PicoRunner
from coil.adapters.program_builder import ASSEMBLER, COMPILER, compile_to_assembly

source = "(defn square [n] (* n n)) (square 7)"

# These two copies are made on the PC, to start from.
compiler = compile_to_assembly(COMPILER.read_text())
assembler = compile_to_assembly(ASSEMBLER.read_text())

with closing(PicoRunner()) as pico:
    assembly = pico.run_assembly(compiler, source)
    machine_code = pico.run_assembly(assembler, pico.assembler_input(assembly))
    print(pico.run_machine_code(machine_code))
```

```text
49
```

- `run_assembly` runs a program on the board. Its second argument is the text that the program reads.
- `assembler_input` adds the address where the program will go, and the addresses of the runtime's names.
- `run_machine_code` loads the finished program and runs it.

## Let the Pico assemble the runtime too

The runtime is the assembly code that every program needs, for things such as memory and printing. The board can make its own copy, and run programs on that:

```python
from coil.adapters.pico_runner import BOARD_FILES, RUNTIME_ADDRESS
from coil.adapters.program_builder import (
    PRINTER,
    join_printer,
    read_runtime,
    runtime_source,
)

with closing(PicoRunner()) as pico:
    printer = pico.run_assembly(compiler, PRINTER.read_text())
    joined = join_printer(runtime_source(BOARD_FILES), printer)
    output = pico.run_assembly(assembler, f"{RUNTIME_ADDRESS}\n{joined}")
    runtime = read_runtime(output)

    assembly = pico.run_assembly(compiler, source)
    program = pico.assembler_input(assembly, runtime)
    machine_code = pico.run_assembly(assembler, program)
    print(pico.run_machine_code(machine_code, runtime=runtime))
```

```text
49
```

[How COIL builds itself](bootstrap.md) explains why this is worth doing.

---

[All documentation](index.md) · [COIL on GitHub](https://github.com/romilly/coil)
