# Making and calling functions.
#
# The caller puts the function on the stack, then its arguments, and their
# count in a0. The function removes its arguments, and the caller removes the
# function.

        .include "values.inc"

        .text

# make_function: make a function from the list of captured values in a0 and
# the code address in a1.
        .globl make_function
make_function:
        addi    sp, sp, -4
        sw      ra, 0(sp)
        mv      t0, a0                  # swap a0 and a1, as code comes first
        mv      a0, a1
        mv      a1, t0
        call    make_cell
        addi    a0, a0, FUNCTION_TAG
        lw      ra, 0(sp)
        addi    sp, sp, 4
        ret

# call_function: jump to the code of the function, which lies just above its
# arguments on the stack. The function returns straight to our caller.
        .globl call_function
call_function:
        slli    t0, a0, 2               # the size of the arguments
        add     t0, t0, sp
        lw      a1, 0(t0)               # the function
        andi    t0, a1, 7
        li      t1, FUNCTION_TAG
        bne     t0, t1, stop_with_error
        lw      t0, FUNCTION_CODE(a1)
        jr      t0

# check_argument_count: a0 arguments were given, and a1 were expected.
        .globl check_argument_count
check_argument_count:
        bne     a0, a1, stop_with_error
        ret
