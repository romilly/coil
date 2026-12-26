# Where things go in the memory of a Pico Plus 2 W. The runtime, the printer
# and the program go at the start of the SRAM, in that order.

# The buffers for the console go at the end of the RP2350's own memory: 520 KB
# of SRAM, from 0x20000000. The compiler's own assembly must fit in either,
# because the compiler writes it and the assembler reads it.
        .equ    SRAM_END, 0x20082000
        .equ    BUFFER_SIZE, 0x30000    # 192 KB

        .equ    output_buffer_end, SRAM_END
        .equ    output_buffer, output_buffer_end - BUFFER_SIZE
        .equ    input_buffer_end, output_buffer
        .equ    input_buffer, input_buffer_end - BUFFER_SIZE

# The debugger uses these to fill one buffer and read the other.
        .global input_buffer
        .global input_buffer_end
        .global output_buffer

# The stack and the heap fill the 8 MB of PSRAM.
        .equ    PSRAM, 0x11000000
        .equ    PSRAM_END, 0x11800000
        .equ    STACK_SIZE, 0x100000    # 1 MB
# The runtime needs some stack of its own after a function is called.
        .equ    STACK_RESERVE, 0x10000  # 64 KB
        .equ    HALF_HEAP, 0x380000     # 3.5 MB

        .equ    stack_limit, PSRAM + STACK_RESERVE
        .equ    stack_top, PSRAM + STACK_SIZE
        .equ    heap_start, stack_top
        .equ    heap_middle, heap_start + HALF_HEAP
        .equ    heap_end, PSRAM_END
