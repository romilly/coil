/* Where things go in the memory of a Pico Plus 2 W. */

ENTRY(start_board)

STACK_SIZE = 1M;
/* The runtime needs some stack of its own after a function is called. */
STACK_RESERVE = 64K;
BUFFER_SIZE = 192K;
/* HEAP_SIZE is given on the command line, which must be before this script. */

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

    /* The buffers go at the end. The compiler's own assembly must fit in
       either, because the compiler writes it and the assembler reads it. */
    input_buffer = 0x20082000 - 2 * BUFFER_SIZE;
    input_buffer_end = input_buffer + BUFFER_SIZE;
    output_buffer = input_buffer_end;
    output_buffer_end = output_buffer + BUFFER_SIZE;
    ASSERT(program_header + SIZEOF(.program) <= input_buffer, "The program does not fit in SRAM")

    /* The stack and the heap go in 8 MB of PSRAM. */
    . = 0x11000000;
    stack_limit = . + STACK_RESERVE;
    . += STACK_SIZE;
    stack_top = .;

    heap_start = .;
    heap_middle = . + HEAP_SIZE / 2;
    . += HEAP_SIZE;
    heap_end = .;
    ASSERT(heap_end <= 0x11800000, "The heap does not fit in PSRAM")
}
