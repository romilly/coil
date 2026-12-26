# The first code to run. It starts the compiled program, which ends by
# jumping to print_last_value, or to stop if it is empty.

        .include "values.inc"

        .data
        .balign 4
        .globl  current_program
current_program:                        # the header of the program that is running
        .word   program_header

        .section .text.start
        .globl start
start:
        la      sp, stack_top           # the stack grows down from here
        mv      s0, sp                  # local names are found from here
        la      s1, heap_start          # the next free cell
        la      s3, heap_middle         # the end of the half that is in use
        la      t0, current_program
        lw      t0, 0(t0)
        lw      t0, FIRST_INSTRUCTION(t0)
        jr      t0

# print_last_value: a program has finished, and its last value is in a0. Print
# that, unless the program has written something itself. Then stop.
#
# The printer is another COIL program, which runs after the first. The value to
# print waits on the stack, where the garbage collector can find it.
        .globl print_last_value
print_last_value:
        la      t0, current_program
        lw      t0, 0(t0)
        la      t1, printer_header
        beq     t0, t1, call_printer
        la      t0, has_written
        lw      t0, 0(t0)
        bnez    t0, stop
        addi    sp, sp, -4
        sw      a0, 0(sp)
        mv      s0, sp                  # local names are found from here
        la      t0, current_program
        sw      t1, 0(t0)
        lw      t0, FIRST_INSTRUCTION(t1)
        jr      t0

# call_printer: the printer has finished, and its last value is the function
# that prints a value. Call it with the value that is waiting.
call_printer:
        lw      t0, 0(sp)
        sw      a0, 0(sp)
        addi    sp, sp, -4
        sw      t0, 0(sp)
        li      a0, 1                   # the number of arguments
        call    call_function
        j       stop
