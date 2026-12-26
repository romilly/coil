# Taking the arguments of primitives, which are functions that COIL programs
# can call. A primitive finds its arguments on the stack, with the last one on
# top, and their count in a0. It removes them and returns its result in a0.
#
# These routines return to the address in t6 or t4, not the one in ra. So a
# primitive can call them without losing its own return address, like this:
#
#       jal     t6, pop_integer

        .include "values.inc"

        .text

# pop_integer: take the value on top of the stack, which must be an integer,
# and put it in t0. Uses t5.
        .globl pop_integer
pop_integer:
        lw      t0, 0(sp)
        addi    sp, sp, 4
        andi    t5, t0, 1               # only integers have this bit set
        beqz    t5, stop_with_error
        jr      t6

# pop_list: take the value on top of the stack, which must be a list, and put
# it in t0. nil counts as an empty list. Uses t5.
        .globl pop_list
pop_list:
        lw      t0, 0(sp)
        addi    sp, sp, 4
        li      t5, EMPTY_LIST
        beq     t0, t5, pop_list_done
        li      t5, NIL
        beq     t0, t5, pop_list_nil
        andi    t5, t0, 7               # look at the tag
        addi    t5, t5, 0 - LIST_TAG
        bnez    t5, stop_with_error
        jr      t6
pop_list_nil:
        li      t0, EMPTY_LIST
pop_list_done:
        jr      t6

# pop_two_numbers: check that there are two arguments, and that both are
# integers. Remove their tags, and put the first in a1 and the second in a2.
# Returns to the address in t4. Uses t0, t5 and t6.
        .globl pop_two_numbers
pop_two_numbers:
        li      t0, 2
        bne     a0, t0, stop_with_error
        jal     t6, pop_integer
        srai    a2, t0, 1
        jal     t6, pop_integer
        srai    a1, t0, 1
        jr      t4
