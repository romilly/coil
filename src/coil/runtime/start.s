# The first code to run. It runs the compiled program, prints the result
# and stops.

        .section .text.start
        .globl start
start:
        la      sp, stack_top           # the stack grows down from here
        call    program                 # leaves the result in a0
        call    print_integer
        call    stop
