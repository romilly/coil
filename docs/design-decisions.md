# Why COIL is the way it is

One rule settles most questions about COIL: **when readability and speed conflict, readability wins.** The aim is that a student can read all of it: the compiler, the assembler, the runtime and the tests.

## A subset of Clojure

Programs in a language like Clojure are written as lists, so a compiler for one needs very little code to read them. Clojure is also widely used and well documented, and gives an independent check: most COIL programs should give the same results there.

Where the two could differ, COIL follows Clojure even if that makes the compiler harder to write. [Differences from Clojure](differences-from-clojure.md) lists the exceptions.

## RISC-V

The Pico Plus 2 W has a choice of Arm and RISC-V processors on the same chip. RISC-V has a small, regular set of instructions, with a manual that anyone can read. COIL's compiler uses only a handful of them.

## A Pico Plus 2 W

COIL's compiler keeps the whole program in memory as lists. To compile itself, it needs over 2 MB of heap and more than half a megabyte of stack. The chip's own memory is only 520 KB, but this board adds another 8 MB.

## Everything on the stack

The compiler keeps results in one register, and puts everything else on the stack. Using more registers would give faster programs, but deciding which to use is one of the harder parts of a compiler.

## Tail calls, but no loops

COIL has no special way to write a loop. A function calls itself instead, and if that is the last thing it does, it uses no more stack. This needs only a few instructions in the runtime, and leaves the language with one less thing to learn.

## Text as lists

There are no strings. Text is a list of character codes, so the functions for lists work on text as well, and the runtime has one less kind of value to manage.

## An interpreter as the specification

The Python interpreter came first, because something had to run the compiler the first time. It also says exactly what each program should do, in a form that is easy to read and to test.

## A debugger in place of a serial port

The Pico Plus 2 W has no header pins fitted, so connecting a serial port would mean soldering. Using USB would need a lot of code. But the board does have a debug connector. So a debugger loads each program, puts its input in one area of memory, and reads the output from another.

## Errors that only say "error"

A compiled program that goes wrong prints `error` and stops. Longer messages would need more code in the runtime. [The REPL](repl.md#mistakes) can explain the mistake, because it uses the Python interpreter.

## More detail

The [project brief](https://github.com/romilly/coil/blob/main/plan/PROJECT_BRIEF.md) records the decisions as they were made, with the plans and measurements.

---

[All documentation](index.md) · [COIL on GitHub](https://github.com/romilly/coil)
