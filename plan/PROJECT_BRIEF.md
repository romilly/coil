# COIL, a bootstrapped functional language for the Pico Plus 2 W: project brief

Written 26 December 2026. Revised the same day, after review.

## Purpose

Build a small functional language whose compiler is written in the language itself, running on the RISC-V cores of a Pimoroni Pico Plus 2 W.

The project is educational. A student should be able to read all of it: compiler, runtime and tests. It may later grow into a small language-based operating system, but that is not part of the first version.

**When readability and speed conflict, readability wins.**

## Decided

- the project and language are called COIL: Compiler Oriented Interpretive Language.

- The target is the RP2350's Hazard3 RISC-V cores (RV32IMAC).
- The first stage may be built on a PC. A bootstrap from hand-entered hex is not required.
- Code should be as readable as possible from the start.

- The main board is the Pimoroni Pico Plus 2 W (8 MB PSRAM, 16 MB flash). It has no header pins fitted.
  Code and the console buffers are in SRAM. The stack and the heap are in PSRAM.
  A plain Pico 2 has no PSRAM, so it would need its own version of `layout_pico.s`, with a smaller stack and heap.
  Self-compilation on a plain Pico 2 is a stretch goal.

- Clojure-style syntax, limited to a small subset.
- **Compatibility with Clojure matters more than a simple compiler.** Where this brief does not say otherwise, COIL does what Clojure does. Check with the installed Clojure, not from memory.
- A Python interpreter on the PC runs the compiler the first time.
- Assembly is hand-written only for the runtime.
- QEMU is used for most testing; the Pico is needed only for hardware work.

## How the bootstrap works

1. **Interpreter (Python).** A plain evaluator for the language. It doubles as the executable specification.
2. **Compiler (written in the language).** Translates source into RISC-V assembly. The interpreter runs it the first time.
3. **Runtime (assembly).** Startup, the console, memory allocation and garbage collection.
4. **Self-compilation.**
   - The interpreter runs the compiler on the compiler's own source, giving assembly A.
   - A is assembled and run under QEMU on the same source, giving assembly B.
   - The bootstrap succeeds when A and B are identical.

A cross-assembler on the PC turns assembly into machine code. Compiling on the Pico alone would also need an assembler written in the language. That is a later stage.

## The language

Special forms: `def`, `defn`, `declare`, `do`, `fn`, `if`, `cond`, `let`, `quote` (and `'x`).

Values: integers, symbols, lists, functions, `true`, `false`, `nil`.

Starting primitives: `cons`, `first`, `rest`, `list`, `concat`, `empty?`, `seq?`, `symbol?`, `integer?`, `+`, `-`, `*`, `quot`, `rem`, `bit-and`, `bit-or`, `bit-shift-left`, `bit-shift-right`, `<`, `=`.

Primitives for text and labels. Clojure does not have these, so the Clojure tests define them.

- `(read-character)` returns the code of the next input character, or `nil` at the end of the input.
- `(write-character 65)` writes `A` and returns `nil`.
- `(symbol-to-characters 'ab)` returns `(97 98)`.
- `(characters-to-symbol '(97 98))` returns `ab`.
- `(new-label)` returns a new symbol each time: `L1`, `L2` and so on.

Characters are ASCII. What happens with other codes is not yet decided.

```clojure
(defn length [items]
  (if (empty? items)
    0
    (+ 1 (length (rest items)))))

(length '(a b c))   ; 3
```

Rules:

- `[...]` is read as an ordinary list. There is no vector type.
- `cons` only adds to a list. There are no dotted pairs.
- Only `false` and `nil` count as false. The empty list counts as true, as in Clojure.
- `first` of an empty list is `nil`, and so are an `if` without an else branch and a `cond` with no match. The list functions treat `nil` as an empty list, but `nil` is not equal to `()`.
- The body of a `fn`, `defn`, `let` or `do` may hold several expressions. The value is that of the last one, or `nil` if there are none.
- Every tail call is compiled as a jump, so there is no `recur`.
- Global names are looked up when used, so functions can refer to later ones.
- `=` compares lists by structure, as in Clojure.
- `+`, `-`, `*`, `<` and `=` accept as many arguments as they do in Clojure, so `(+ 1 2 3)` is `6`, `(+)` is `0` and `(- 5)` is `-5`. `bit-and` and `bit-or` need at least two. `quot`, `rem` and the shifts take exactly two. As in Clojure, only the lowest 6 bits of the amount of a shift count.
- Arguments are evaluated from left to right. Without this rule, `new-label` could make assembly A and B differ.
- Integers are 31-bit signed values and wrap on overflow. The Python interpreter must wrap too, because it is the specification.
- An integer in the source that does not fit in 31 bits is an error. Silently wrapping a number that someone typed would be confusing.
- An error prints the line `error` and halts, so that a test can expect it as output.
- `def` returns the value it defines, so a program that ends with `(def x 5)` prints `5`.
- An empty program prints nothing.
- A function prints as `<function>`.
- The last branch of a `cond` uses `true` as its test. COIL has no keywords, so it has no `:else`.

Left out: vectors, maps, keywords, lazy sequences, macros, Java interop, floating point.

### Checking against real Clojure

Many test programs should also run in Clojure, which gives an independent check. Known differences:

- Deep recursion can overflow the JVM stack, and so can tail calls that do not use `recur`.
- In Clojure a leading zero means octal, so `010` is 8. In COIL it is an error.
- An empty program has the value `nil` in Clojure. COIL prints nothing.
- Clojure needs `declare` for forward references. COIL accepts `declare`, but it does nothing.
- Clojure integers are 64-bit; ours will be smaller.
- Use `seq?`, not `list?`. In Clojure, `(list? (cons 1 '(2)))` is false.
- `(seq? '[a b])` is false in Clojure, where `[a b]` is a vector, but true in COIL. This affects running the compiler itself under Clojure.
- `def` returns the value it defines. In Clojure it returns a var, which prints as something like `#'user/x`.
- Clojure reports some mistakes, such as an unknown name, even in code that never runs. COIL reports a mistake only when it reaches it.

## The compiler

- The result of every expression is left in `a0`.
- Everything else goes on the stack. There is no register allocator or optimiser.
- `false` and `nil` differ in a single bit, so a test clears that bit and then needs only one `beqz`.
- Generated code is a list of instructions, and each instruction is a list.
- COIL source files end in `.clj`, so that editors highlight them and Clojure can load them. The compiler is `src/coil/compiler.clj`.
- The reader and printer are written in the language, with text as lists of character codes.
- The printer, `printer.clj`, is a separate COIL program with its own global names. The runtime runs it after a program that has not written anything. Its last value is a function, which the runtime calls with the value to print. It needs a little space on the heap.
- `new-label` is a primitive counter. This is simpler than passing a counter through the compiler, and it is deterministic.

This sketch shows the intended style:

```clojure
; The result of any expression is left in a0.
; Clearing bit 3 turns nil into false, which is zero.
(defn compile-if [expr env]
  (let [else-label (new-label)
        end-label  (new-label)]
    (concat
      (compile (if-test expr) env)
      (list (list 'andi 't0 'a0 -9)
            (list 'beqz 't0 else-label))
      (compile (if-then expr) env)
      (list (list 'j end-label)
            (list 'label else-label))
      (compile (if-else expr) env)
      (list (list 'label end-label)))))
```

### Functions and names

- **Calls.** The caller puts the function on the stack, then its arguments from left to right, and their count in `a0`. The function checks the count, removes the arguments and leaves its result in `a0`. The caller then removes the function. Primitives follow the same rules, so they are ordinary values.
- **Local names.** Parameters and `let` names live on the stack, at fixed distances from a frame pointer, `s0`.
- **Tail calls.** The new function and arguments are moved over the current ones, and then the code jumps. The stack does not grow.
- **Closures.** A function is a cell holding a code address and a list of captured values. As in the interpreter, it captures every local name that is visible where it is made. The values are copied, which is safe because they never change.
- **Global names.** Each has one word of memory. A marker, 32, shows that it is not defined yet, and using it then is an error.
- **Symbols.** A symbol is a cell whose first word is a list of its characters. Two symbols are equal if their characters are.
- **Quoted lists and symbols** are built each time they are evaluated.

## The runtime

- Values are tagged in their low bits. An integer has low bit 1, leaving 31 bits for the number. Pointers have `010` in their low three bits for a list, `100` for a symbol and `110` for a function.
- `false` is the word 0, `nil` is 8, `true` is 16 and the empty list is 24. The integer 0 is stored as 1, so it still counts as true.
- Cells are handed out in order. If there are none left even after collecting garbage, that is an error.
- Every heap object is a cell of two 32-bit words (8 bytes), so the collector needs no size headers. A closure is a cell holding a code address and a list of captured values.
- Use a simple copying collector. It halves the usable heap but is easy to explain.
- Everything on the stack must be recognisable to the collector. One simple rule is to treat a word as a pointer only if it is tagged as one and lies inside the heap. This also skips return addresses and the code addresses in closures, provided code is kept outside the heap. Remember this at milestone 7, when the Pico compiles code itself.
- The Pico's console is a pair of buffers in SRAM, which a debugger fills and reads. This needs only the three wires of the debug connector, because the board has no header pins. Do not write a USB stack. A UART could come later, for use without a debugger.
- The debugger is `openocd`, in the version that Raspberry Pi publishes, which supports the RP2350's RISC-V cores. It loads each program into SRAM, starts it, waits for it to halt, then reads the output. The flash is not used.
- An RP2350 starts its Arm cores by default. The debugger switches core 0 to RISC-V by setting the ARCHSEL register and resetting the core, with the boot ROM told to jump to a loop in SRAM. Pressing the board's RESET button brings back whatever is in its flash.
- Each session begins by resetting the whole chip, so that nothing depends on what ran before. The runtime then sets the clock to 150 MHz and sets up the PSRAM at 75 MHz. The PSRAM's settings depend on the clock, so change them together.
- The debug probe is a Pico W running the `debugprobe` firmware. GP2 goes to SWCLK, GP3 to SWDIO, and GND to GND.
- QEMU's generic RISC-V board and the Pico each have their own small console file.
- A UART has no end of file, so character code 4, "end of transmission", marks the end of the input.
- Every call to a function written in COIL checks that there is stack left. Running out is an error.

### The garbage collector

- The heap has two halves, and only one is in use. When it is full, the collector copies every cell that can still be reached to the other half, and the program carries on there.
- It starts from the words on the stack and the words of the global names. The compiler marks where the global names start and end.
- It then goes through the copied cells in order, copying whatever they point to, until none are left.
- A cell that has been copied is marked with the word 40, followed by its new address, so that it is copied only once.
- A runtime routine must not hold a pointer only in a register when it makes a cell, because the collector would not see it. The two words passed to `make_cell` are safe.
- A build option makes the collector run every time a cell is made, for testing.
- Measured on 26 December 2026: the compiler can compile itself in a heap of 2304 KB, counting both halves, but not in 2176 KB. It needs a stack of between 576 KB and 640 KB, so the stack cannot go in the 520 KB of SRAM. Its code takes about 40 KB. That suits the Pico Plus 2, but a plain Pico 2 would need a much more economical compiler.

### The assembler

- `assembler.clj` is a separate COIL program. It reads the assembly that the compiler writes. It also handles everything in the runtime's files. It writes the machine code as text: one line of 8 hexadecimal digits for each 32-bit word.
- The first line of its input is the address where the program will go. Then come the runtime's names and addresses, as lines such as `.equ stop,0x20000004`.
- A line such as `.global stop` shares a name with programs that are assembled later. After the machine code, the assembler writes an `.equ` line for each shared name, ready to go in front of the next program.
- The first pass gives every label an address, and turns each line into something smaller than its text. The second pass writes the code. The size of each instruction depends only on its own line, and on constants that are defined before it.
- A table lists each instruction with its format and code numbers, as the RISC-V manual does. To add an instruction in a format that is already there, add a line to the table.
- A COIL integer has 31 bits, so each 32-bit word is made as two halves of 16 bits.
- Compressed instructions are not used.
- `.data` needs no action, because the data simply follows the code. `.balign 8` adds at most one word, because everything is a whole number of words.
- A branch that is out of range is an error. If a program ever needs one, change the compiler to write a branch around a jump.
- Measured on 26 December 2026: assembling the whole compiler fits in a heap of 2 MB, counting both halves, and a stack of 128 KB.
- The GNU assembler and linker must give the same machine code, with compression and relaxation turned off.
- Each program begins with a header of three words: the addresses of its first instruction, and of the start and end of its global names. A runtime that was built on its own can then find them.
- On the Pico, a program goes straight after the runtime in SRAM. The input and output buffers are at the end of SRAM, with 192 KB each, because the assembly for the compiler must fit in either.
- The board builds a program in three runs: compile, assemble, then run the machine code. The debugger carries the text between them.

### Assembling the runtime

The assembler and the runtime were made to meet in the middle, so that both stay readable.

- The assembler has the instructions that the runtime uses, named constants, simple sums such as `RESETS + CLEAR`, and numbers of 32 bits. Many hardware addresses do not fit in a COIL integer.
- The runtime has no macros and no included files. Every label has a name that no other file uses, so the files are simply joined in order, with the constants first.
- Patterns of bits are written as hexadecimal numbers, with a comment that explains each field.
- Routines that check the arguments of primitives return to the address in `t6` or `t4`, so that a primitive does not have to save its own return address.
- The GNU assembler gives the same machine code for the whole runtime, for each board.
- The runtime marks the names that programs and the debugger use with `.global`. All its other names are private.
- The printer is compiled first, then joined to the end of the runtime, and the two are assembled together. The printer's labels, such as `L1`, are private too, so a program can use the same ones. The label `program_header`, at the very end, is where the program goes.
- On the Pico, the addresses of the stack, the heap and the buffers are constants in `layout_pico.s`. So the runtime needs no linker. QEMU still uses a linker script for its stack and heap, because the tests change the size of its heap.
- COIL's assembler cannot build for QEMU's own addresses, because 0x80000000 does not fit in a COIL integer. So a runtime that COIL assembled runs only on the Pico.
- The Pico assembles its own runtime in less than 4 seconds. Running on that runtime, the compiler and the assembler then make an identical copy of it.
- Normal builds on the PC still use the GNU assembler, because it is faster.
- A first copy of the compiler and the assembler, already built, will always be needed to start from. The debugger is still needed to load programs.

### The REPL on the PC

- `python -m coil` starts a REPL that uses the Python interpreter, so that beginners can get to know the language. It needs only Python.
- It explains mistakes. Compiled programs, and the interpreter's `run`, still print only `error`.
- It is separate from the stand-alone REPL below, which would run on the board.

### Later ideas

- **A stand-alone REPL.** Add primitives for I2C, and use an I2C keyboard and display, so that the board needs no computer.
- **More documentation.** The first full set, written on 26 December 2026, is in `docs/`.

## Main risks

- **Garbage collection bugs.** These are hard to trace. Add a test mode that collects on every allocation.
- **Python recursion.** The interpreter must handle tail calls with a loop. Deep non-tail recursion can hit Python's limit, but in Python 3.12 calls between pure Python functions do not use the C stack, so the limit can be raised a long way.
- **Stack depth on the Pico.** Recursion over long lists, such as the compiler's own output, may need more stack than the board can spare.

## Testing

Work test-first. Keep one shared set of small programs with expected output, and run it through a single interface, `run(source) -> output`, with three implementations:

1. the Python interpreter
2. compiled code under QEMU
3. compiled code on the Pico Plus 2 W

The output is whatever the program writes. A program that writes nothing prints the value of its last expression instead. After an error, the output is anything already written, followed by `error`.

`run` also accepts the text that the program can read as input.

## Milestones

1. **Interpreter:** passes the shared tests.
2. **Walking skeleton:** compile a program that is a single integer, run it under QEMU, and check the printed result.
3. **Grow the compiler:** arithmetic, `if`, `let`, functions, tail calls, closures, lists.
4. **Self-compilation under QEMU:** assembly A equals assembly B. This comes before the garbage collector, to give the collector a large, real program to work on. If memory runs out, build the collector first.
5. **Garbage collector:** passes all tests while collecting on every allocation.
6. **Pico Plus 2 W:** run on a RISC-V core, use the console in SRAM, pass the shared tests, and compile the compiler with the same result as on the PC.
7. **Stand-alone:** an assembler written in the language, and compilation on the Pico itself. At first the assembler handles only what the compiler writes, and the runtime is still built on the PC.
8. **Self-sufficient:** the runtime is assembled by COIL too, so that the PC's tools are no longer needed.

## Open questions

1. **Types.** The first version is dynamically typed. Whether to add static types later is deferred.

## Environment

- Development machine: `polwarth` (Linux Mint, Intel, 128 GB RAM). Work moved there from `trend` on 26 December 2026.
- Repository location: `~/git/active/<name>`.
- Python virtual environment: `venv`, not `.venv`.
- Licence: MIT.
- Needed on `polwarth`: QEMU with 32-bit RISC-V support (`qemu-system-riscv32`) and a RISC-V assembler and linker that can target RV32. Both are available from apt, as `qemu-system-misc` and `binutils-riscv64-unknown-elf`. They are first needed at milestone 2.
- Clojure is already installed on `polwarth`.
- `openocd` is in `~/tools/openocd`. If it is copied from another PC, it also needs the package `libhidapi-hidraw0`.

## Instructions for Claude Code

- Choose the simplest solution that works.
- Do not add a command-line interface unless asked. Python code should also work when pasted into a Jupyter notebook.
- Write the test first, and take small steps.
- Say plainly when something is uncertain. Check RP2350 details against the datasheet, not memory.
- Keep functions short, and use full words for names.
- Comment on why, not what. Assembly is the exception: explain each block.

### First session

1. Read this brief and raise any problems with it.
2. Romilly has already created this repository and added an empty venv. Complete the MIT licence, and update `README.md`, requirements.txt, requirements-test.txt and `CLAUDE.md` drawn from the instructions above.
3. Check that QEMU and the RISC-V assembler are installed.
4. Start milestone 1 with a failing test for reading and evaluating an integer.

## Related work

- [Lisp compiler for the RP2350's RISC-V cores](https://hackster.io/news/david-johnson-davies-builds-a-lisp-compiler-for-the-rp2350-s-risc-v-cores-in-lisp-naturally-11f8f2062087), written in uLisp by David Johnson-Davies. The closest existing project.
- [Bare-metal dual-core example for the Pico 2](https://github.com/chalandi/blinky_pico2_dual_core_nosdk), no SDK, supports the RISC-V cores. It is GPL-3.0, so do not copy its code into an MIT project.
- [MicroHs](https://hackage.haskell.org/package/MicroHs-0.15.0.0), a self-compiling Haskell that uses combinators, with a C runtime small enough for microcontrollers.
- Project Oberon, by Wirth and Gutknecht: a complete system, from processor to compiler and operating system, described in one book.
