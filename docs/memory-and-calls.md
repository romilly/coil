# Memory and calls

This page describes how compiled COIL programs store values, use memory and call functions.

## Values

Every value is one 32-bit word. Its lowest bits say what it is:

| Value | Word |
|---|---|
| The integer *n* | 2*n* + 1, so the lowest bit is 1 |
| `false` | 0 |
| `nil` | 8 |
| `true` | 16 |
| The empty list | 24 |
| A list | the address of a cell, plus 2 |
| A symbol | the address of a cell, plus 4 |
| A function | the address of a cell, plus 6 |

Two other words have special meanings. 32 marks a global name that has no value yet, and 40 marks a cell that the garbage collector has moved.

## Cells

Everything that does not fit in a word is made of cells. A cell is two words, and its address is a multiple of 8.

| Cell | First word | Second word |
|---|---|---|
| List | the first item | the rest of the list |
| Symbol | a list of its characters | not used |
| Function | the address of its code | a list of the values it captured |

## Memory

The parts of a program are in this order: the runtime, the printer, then the program itself, which begins with a header of three words. The header holds the addresses of the first instruction, and of the start and end of the global names.

| | Pico Plus 2 W | QEMU |
|---|---|---|
| Code begins at | 0x20000000 (SRAM) | 0x80000000 |
| Input buffer | 192 KB from 0x20022000 | none: it uses the emulated UART |
| Output buffer | 192 KB from 0x20052000 | none |
| Stack | 1 MB from 0x11000000 (PSRAM) | 1 MB, after the program |
| Heap | 7 MB from 0x11100000 (PSRAM) | 64 MB, after the stack |

The heap has two halves, and only one is in use at a time.

## Registers

| Register | Use |
|---|---|
| `a0` | the result of every expression, and the number of arguments in a call |
| `a1` | in a call to a function written in COIL, its cell, then the number of arguments it expects |
| `sp` | the top of the stack, which grows down |
| `s0` | the frame pointer: local names are at fixed distances from it |
| `s1` | the next free cell in the heap |
| `s3` | the end of the half of the heap that is in use |

## Calling a function

The caller:

1. puts the function on the stack
2. puts the arguments on the stack, from left to right
3. puts their count in `a0`
4. calls `call_function`
5. finds the result in `a0`, and removes the function from the stack.

The function checks the count, removes its arguments and leaves its result in `a0`. Primitives follow the same rules.

While a function that is written in COIL runs, its part of the stack looks like this, with the highest address first:

| Contents |
|---|
| the function itself |
| its arguments, from first to last |
| the return address |
| the caller's frame pointer, where `s0` points |
| local names, and arguments for calls that are being prepared |

For a tail call, the new function and its arguments are moved over the current ones. The code then jumps to `call_function`, so the stack does not grow.

Every call to a function written in COIL also checks that there is stack left.

---

[All documentation](index.md) · [COIL on GitHub](https://github.com/romilly/coil)
