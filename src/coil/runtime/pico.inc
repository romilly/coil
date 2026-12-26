# Names that the Pico's setup files share. Section numbers in those files refer
# to the RP2350 datasheet.

# Writing to a register's address plus one of these sets or clears only the
# bits that are 1 in the word written (section 2.1.3).
        .equ    SET, 0x2000
        .equ    CLEAR, 0x3000

# Each part of the chip has a bit in these registers.
        .equ    RESETS, 0x40020000
        .equ    RESET_DONE, 0x08
