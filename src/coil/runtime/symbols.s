# Symbols. The first word of a symbol's cell is a list of its characters.

        .include "values.inc"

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
        .globl characters_to_symbol
characters_to_symbol:
        li      t0, 1
        bne     a0, t0, stop_with_error
        jal     t6, pop_list
        mv      a0, t0
        mv      a1, a0                  # the characters left to check
        li      t0, EMPTY_LIST
check_next_character:
        beq     a1, t0, make_symbol
        lw      t1, FIRST(a1)
        andi    t1, t1, 1
        beqz    t1, stop_with_error
        lw      a1, REST(a1)
        j       check_next_character

        .globl symbol_to_characters
symbol_to_characters:
        li      t0, 1
        bne     a0, t0, stop_with_error
        lw      a0, 0(sp)
        addi    sp, sp, 4
        andi    t0, a0, 7
        li      t1, SYMBOL_TAG
        bne     t0, t1, stop_with_error
        lw      a0, CHARACTERS(a0)
        ret
