# Prints a value. This is temporary: the final printer will be written in
# COIL.

        .include "values.inc"

        .section .rodata
false_text:     .asciz  "false"
nil_text:       .asciz  "nil"
true_text:      .asciz  "true"
empty_text:     .asciz  "()"
function_text:  .asciz  "<function>"

        .text

# print_value: print the value in a0.
        .globl print_value
print_value:
        andi    t0, a0, 1               # is it an integer?
        bnez    t0, print_integer
        andi    t0, a0, 7               # look at the tag
        li      t1, LIST_TAG
        beq     t0, t1, print_list
        li      t1, SYMBOL_TAG
        beq     t0, t1, print_symbol
        la      a1, false_text
        li      t0, FALSE
        beq     a0, t0, print_text
        la      a1, nil_text
        li      t0, NIL
        beq     a0, t0, print_text
        la      a1, true_text
        li      t0, TRUE
        beq     a0, t0, print_text
        la      a1, empty_text
        li      t0, EMPTY_LIST
        beq     a0, t0, print_text
        la      a1, function_text
        j       print_text

# print_list: print the items of the list in a0, which is not empty. The part
# that is left to print waits in s2.
print_list:
        addi    sp, sp, -8
        sw      ra, 4(sp)
        sw      s2, 0(sp)
        mv      s2, a0
        li      a0, '('
        call    write_character
print_next_item:
        lw      a0, FIRST(s2)
        call    print_value
        lw      s2, REST(s2)
        li      t0, EMPTY_LIST
        beq     s2, t0, print_list_done
        li      a0, ' '
        call    write_character
        j       print_next_item
print_list_done:
        li      a0, ')'
        call    write_character
        lw      s2, 0(sp)
        lw      ra, 4(sp)
        addi    sp, sp, 8
        ret

# print_symbol: print the characters of the symbol in a0.
print_symbol:
        addi    sp, sp, -8
        sw      ra, 4(sp)
        sw      s2, 0(sp)
        lw      s2, CHARACTERS(a0)
print_symbol_next:
        li      t0, EMPTY_LIST
        beq     s2, t0, print_symbol_done
        lw      a0, FIRST(s2)
        srai    a0, a0, 1               # remove the tag bit
        call    write_character
        lw      s2, REST(s2)
        j       print_symbol_next
print_symbol_done:
        lw      s2, 0(sp)
        lw      ra, 4(sp)
        addi    sp, sp, 8
        ret

# print_text: print the characters from address a1, up to a zero byte.
# It keeps its place in s0, which write_character does not change.
        .globl print_text
print_text:
        addi    sp, sp, -16
        sw      ra, 12(sp)
        sw      s0, 8(sp)
        mv      s0, a1
print_next_character:
        lbu     a0, 0(s0)
        beqz    a0, print_text_done
        call    write_character
        addi    s0, s0, 1
        j       print_next_character
print_text_done:
        lw      s0, 8(sp)
        lw      ra, 12(sp)
        addi    sp, sp, 16
        ret

# print_integer: print the tagged integer in a0.
print_integer:
        srai    a0, a0, 1               # remove the tag bit
        bgez    a0, print_digits
        # Print a minus sign, then carry on with the positive number.
        neg     a0, a0
        addi    sp, sp, -16
        sw      ra, 12(sp)
        sw      a0, 8(sp)
        li      a0, '-'
        call    write_character
        lw      a0, 8(sp)
        lw      ra, 12(sp)
        addi    sp, sp, 16
        # Falls through to print_digits.

# print_digits: print the plain number in a0, which must not be negative.
# It calls itself to print the leading digits before the last one.
print_digits:
        addi    sp, sp, -16
        sw      ra, 12(sp)
        li      t0, 10
        rem     t1, a0, t0              # the last digit
        sw      t1, 8(sp)
        div     a0, a0, t0              # the digits before it
        beqz    a0, print_last_digit
        call    print_digits
print_last_digit:
        lw      a0, 8(sp)
        addi    a0, a0, '0'
        call    write_character
        lw      ra, 12(sp)
        addi    sp, sp, 16
        ret
