/* Where things go in the 520 KB of SRAM on an RP2350. */

ENTRY(start)

STACK_SIZE = 128K;
/* The runtime needs some stack of its own after a function is called. */
STACK_RESERVE = 64K;
/* HEAP_SIZE is given on the command line, which must be before this script. */

SECTIONS
{
    . = 0x20000000;
    .text : { *(.text.start) *(.text) }
    .rodata : { *(.rodata) }
    .data : { *(.data) }
    .buffers (NOLOAD) : { *(.buffers) }

    . = ALIGN(16);
    stack_limit = . + STACK_RESERVE;
    . += STACK_SIZE;
    stack_top = .;

    . = ALIGN(8);
    heap_start = .;
    heap_middle = . + HEAP_SIZE / 2;
    . += HEAP_SIZE;
    heap_end = .;

    ASSERT(heap_end <= 0x20082000, "The program does not fit in SRAM")
}
