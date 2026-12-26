# How values are represented. An integer is twice its number, plus 1, so its
# lowest bit is always set. These are the values that are not integers.

        .equ    FALSE, 0
        .equ    NIL, 8
        .equ    TRUE, 16
        .equ    EMPTY_LIST, 24

# This marks a global name that has no value yet.
        .equ    UNDEFINED, 32

# A pointer to a cell has a tag in its lowest three bits, which are otherwise
# zero because cells are 8 bytes apart.
        .equ    FUNCTION_TAG, 6

# Where the two words of a function are, as distances from its tagged pointer.
        .equ    FUNCTION_CODE, 0 - FUNCTION_TAG
        .equ    FUNCTION_CAPTURED, 4 - FUNCTION_TAG
