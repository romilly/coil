# Symbols. The first word of a symbol's cell is a list of its characters.

        .include "primitives.inc"

        .text

# make_symbol: make a symbol from the list of characters in a0.
        .globl make_symbol
make_symbol:
        addi    sp, sp, -4
        sw      ra, 0(sp)
        li      a1, EMPTY_LIST          # the second word is not used
        call    make_cell
        addi    a0, a0, SYMBOL_TAG
        lw      ra, 0(sp)
        addi    sp, sp, 4
        ret

# characters_to_symbol: check that every item is an integer.
        primitive characters_to_symbol
        expect_arguments 1
        pop_list a0
        mv      a1, a0                  # the characters left to check
        li      t0, EMPTY_LIST
check_next_character:
        beq     a1, t0, make_symbol
        lw      t1, FIRST(a1)
        andi    t1, t1, 1
        beqz    t1, stop_with_error
        lw      a1, REST(a1)
        j       check_next_character

        primitive symbol_to_characters
        expect_arguments 1
        pop_value a0
        andi    t0, a0, 7
        li      t1, SYMBOL_TAG
        bne     t0, t1, stop_with_error
        lw      a0, CHARACTERS(a0)
        ret
