/* Where things go in the memory of QEMU's virt board. */

ENTRY(start)

STACK_SIZE = DEFINED(STACK_SIZE) ? STACK_SIZE : 1M;
/* The runtime needs some stack of its own after a function is called. */
STACK_RESERVE = 64K;
HEAP_SIZE = 64M;

SECTIONS
{
    /* RAM begins here, and QEMU starts running at its first word. */
    . = 0x80000000;
    .text : { *(.text.start) *(.text) }
    .rodata : { *(.rodata) }
    .data : { *(.data) }
    .bss : { *(.bss) }

    . = ALIGN(16);
    stack_limit = . + STACK_RESERVE;
    . += STACK_SIZE;
    stack_top = .;

    heap_start = .;
    . += HEAP_SIZE;
    heap_end = .;
}
