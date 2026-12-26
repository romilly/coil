# How the compiler works

This page follows one small program from its source to machine code:

```clojure
(+ 1 2) ; => 3
```

The compiler is `src/coil/compiler.clj`, which has about 700 lines. It works in three stages: reading, compiling and writing.

## Reading

The compiler receives the program as a list of character codes. It turns them into the values that they describe, so `(+ 1 2)` becomes a list of three items: the symbol `+`, and the integers 1 and 2.

In a language like COIL, programs are written as lists, and the language is good at handling lists. So most of the work of understanding the program is now done.

## Compiling

The compiler has a function for each kind of expression. Each returns a list of instructions, and follows one rule: **the result of any expression is left in the register `a0`**. Anything else that must be kept goes on the stack.

Because of that rule, the pieces fit together without knowing about each other. To call a function, the compiler joins up:

1. the instructions that find the function, then push it on the stack
2. for each argument, the instructions that work it out, then push it
3. the instructions that make the call.

For `(+ 1 2)` that gives:

```text
la a1,"global:+"         # find the function
call load_global
addi sp,sp,-4            # push it
sw a0,0(sp)
li a0,1*2+1              # the integer 1
addi sp,sp,-4            # push it
sw a0,0(sp)
li a0,2*2+1              # the integer 2
addi sp,sp,-4            # push it
sw a0,0(sp)
li a0,2                  # the number of arguments
call call_function
addi sp,sp,4             # remove the function
j print_last_value
```

The comments are added here: the compiler does not write any. An integer *n* is stored as 2*n* + 1, which is why 1 appears as `1*2+1`.

A good compiler for everyday use would do this in one instruction, or work out the answer itself. COIL's does not try, because each improvement would make it harder to read.

## Writing

The last stage turns the list of instructions into text. After the instructions comes one word of memory for each global name that the program uses. Here there is only one:

```text
globals_start:
"global:+":
.word add_value
globals_end:
```

`add_value` is the runtime's own `+`. A program may change what a name means, and this word is where the change would go.

## Assembling

The assembler then turns each instruction into numbers. It reads the program once to find the address of every label, and then writes the machine code.

Take `addi sp,sp,-4`, which makes room on the stack for one word. It becomes `ffc10113`. In binary, its 32 bits are divided into fields:

| Bits | Field | Meaning |
|---|---|---|
| `111111111100` | number | -4 |
| `00010` | source | register 2, which is `sp` |
| `000` | operation | add |
| `00010` | target | register 2 again |
| `0010011` | kind | arithmetic with a number |

The RISC-V manual lists these fields and codes. The tables in `src/coil/assembler.clj` follow the manual.

## Printing the answer

The runtime runs the program, and is left with a result in `a0`. The program has not written anything, so its value must be printed. That is done by yet another COIL program, `printer.clj`, and the output is `3`.

## Next

- [Memory and calls](memory-and-calls.md) gives the exact rules for calling functions.
- [How COIL builds itself](bootstrap.md) explains how the compiler compiles its own source.

---

[All documentation](index.md) · [COIL on GitHub](https://github.com/romilly/coil)
