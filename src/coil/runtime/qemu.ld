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
    /* The runtime ends with the printer, then the label program_header. */
    .runtime : { *runtime.o(.text .data) }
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
