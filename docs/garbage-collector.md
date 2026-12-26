# The garbage collector

COIL programs make lists all the time, and never say when they have finished with one. The garbage collector finds the memory that is no longer needed, so that it can be used again.

## The idea

The heap is divided into two halves, and only one is in use. New cells are taken from it in order, one after another. When it is full, the collector copies everything that is still needed to the other half, and the program carries on there. Whatever was not copied was garbage.

The collector never looks at the garbage. Its work depends only on how much is still in use.

## What is still needed?

A cell is needed if the program could still reach it. The collector starts from the two places where a program keeps its values: the stack and the global names. It copies every cell that they point to.

Those cells may point to others. So the collector goes through the copies in order, and copies whatever they point to. New copies are added at the end of the row. When it catches up with the end, it has finished.

Two things in the heap may point to the same cell. When the collector copies a cell, it leaves a note in the old place, saying where the copy is. If it comes across the old cell again, it uses the copy.

## Telling pointers from other words

Each word on the stack might be a pointer to a cell, an integer, or the address of some code. The collector must be able to tell. It treats a word as a pointer only if its lowest three bits say so, and it points inside the half of the heap that was in use.

Every cell has the same size, two words, so the collector does not need to be told how big anything is.

## The cost

This method is simple, but at any time half of the heap is empty. COIL accepts that, because the whole collector is fewer than 60 instructions long. On the Pico Plus 2 W there is room to spare: the compiler can compile itself in a heap of 2.25 MB, and the board has 7 MB.

## Testing it

Mistakes in a garbage collector are hard to find, because the damage shows up long after the mistake. So the tests also run every small program with a special version of the runtime, which collects garbage each time a cell is made. If anything is forgotten, the program goes wrong at once.

The collector is in `src/coil/runtime/heap.s`.

---

[All documentation](index.md) · [COIL on GitHub](https://github.com/romilly/coil)
