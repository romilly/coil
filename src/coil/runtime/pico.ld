/* The order of things in the memory of a Pico Plus 2 W. The addresses of the
   buffers, the stack and the heap are in layout_pico.s. */

ENTRY(start_board)

SECTIONS
{
    /* The program goes in the RP2350's own memory: 520 KB of SRAM. */
    . = 0x20000000;
    .runtime : { *runtime.o(.text) }

    /* The Pico cannot load a word unless its address is a multiple of 4. */
    . = ALIGN(4);
    printer_header = .;
    .printer : { *printer.o(.text .data) }

    . = ALIGN(4);
    program_header = .;
    .program : { *program.o(.text .data) }

    ASSERT(program_header + SIZEOF(.program) <= input_buffer, "The program does not fit in SRAM")
}
