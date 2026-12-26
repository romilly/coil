# Prints an integer. This is temporary: the final printer will be written
# in COIL.

        .text

# print_integer: print the tagged integer in a0.
        .globl print_integer
print_integer:
        srai    a0, a0, 1               # remove the tag bit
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
