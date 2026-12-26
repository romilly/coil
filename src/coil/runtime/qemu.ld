/* Where things go in the memory of QEMU's virt board. */

ENTRY(start)

STACK_SIZE = 1M;

SECTIONS
{
    /* RAM begins here, and QEMU starts running at its first word. */
    . = 0x80000000;
    .text : { *(.text.start) *(.text) }
    .rodata : { *(.rodata) }
    .data : { *(.data) }
    .bss : { *(.bss) }

    . = ALIGN(16);
    . += STACK_SIZE;
    stack_top = .;
}
