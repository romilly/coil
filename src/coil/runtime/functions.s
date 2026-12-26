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

# tail_call: the current function, which has a1 parameters, ends by calling
# another one, with a0 arguments. Move the new function and its arguments up
# the stack, over the current ones, then call it.
        .globl tail_call
tail_call:
        lw      ra, 4(s0)               # return to the caller of this function
        slli    t0, a1, 2
        add     t0, t0, s0
        addi    t0, t0, 8               # t0: the place of the current function
        slli    t1, a0, 2
        add     t1, t1, sp              # t1: the new function
        lw      s0, 0(s0)               # the frame pointer of the caller
        mv      t2, a0                  # how many arguments are left to move
tail_call_next:
        lw      t3, 0(t1)
        sw      t3, 0(t0)
        beqz    t2, tail_call_moved
        addi    t0, t0, -4
        addi    t1, t1, -4
        addi    t2, t2, -1
        j       tail_call_next
tail_call_moved:
        mv      sp, t0
        # Falls through to call_function.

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

# check_call: a function that expects a1 arguments was given a0. Check that
# those agree, and that the stack is not nearly full.
        .globl check_call
check_call:
        bne     a0, a1, stop_with_error
        la      t0, stack_limit
        bltu    sp, t0, stop_with_error
        ret
