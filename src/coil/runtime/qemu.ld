/* Where things go in the memory of QEMU's virt board. */

ENTRY(start)

STACK_SIZE = 1M;
/* The runtime needs some stack of its own after a function is called. */
STACK_RESERVE = 64K;
/* HEAP_SIZE is given on the command line, which must be before this script. */

SECTIONS
{
    /* RAM begins here, and QEMU starts running at its first word. */
    . = 0x80000000;
    .runtime : { *runtime.o(.text) }

    /* The Pico cannot load a word unless its address is a multiple of 4. */
    . = ALIGN(4);
    printer_header = .;
    .printer : { *printer.o(.text .data) }

    . = ALIGN(4);
    program_header = .;
    .program : { *program.o(.text .data) }

    . = ALIGN(16);
    stack_limit = . + STACK_RESERVE;
    . += STACK_SIZE;
    stack_top = .;

    . = ALIGN(8);
    heap_start = .;
    heap_middle = . + HEAP_SIZE / 2;
    . += HEAP_SIZE;
    heap_end = .;
}
