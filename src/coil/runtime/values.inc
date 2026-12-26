# How values are represented. An integer is twice its number, plus 1, so its
# lowest bit is always set. These are the values that are not integers.

        .equ    FALSE, 0
        .equ    NIL, 8
        .equ    TRUE, 16
        .equ    EMPTY_LIST, 24

# This marks a global name that has no value yet.
        .equ    UNDEFINED, 32
