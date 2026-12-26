# The first code to run. It starts the compiled program, which ends by
# jumping to print_last_value, or to stop if there is nothing to print.

        .include "values.inc"

        .section .text.start
        .globl start
start:
        la      sp, stack_top           # the stack grows down from here
        mv      s0, sp                  # local names are found from here
        la      s1, heap_start          # the next free cell
        la      s3, heap_middle         # the end of the half that is in use
        la      t0, program_header
        lw      t0, FIRST_INSTRUCTION(t0)
        jr      t0

# print_last_value: print the value in a0, unless the program has written
# something itself. Then stop.
        .globl print_last_value
print_last_value:
        lw      t0, has_written
        bnez    t0, stop
        call    print_value
        j       stop
