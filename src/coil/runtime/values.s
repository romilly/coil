# This file comes first, because the others use these names.
#
# How values are represented. An integer is twice its number, plus 1, so its
# lowest bit is always set. These are the values that are not integers.

        .equ    FALSE, 0
        .equ    NIL, 8
        .equ    TRUE, 16
        .equ    EMPTY_LIST, 24

# This marks a global name that has no value yet.
        .equ    UNDEFINED, 32

# This marks a cell that the garbage collector has moved.
        .equ    MOVED, 40

# A pointer to a cell has a tag in its lowest three bits, which are otherwise
# zero because cells are 8 bytes apart.
        .equ    LIST_TAG, 2
        .equ    SYMBOL_TAG, 4
        .equ    FUNCTION_TAG, 6

# Where the words of a cell are, as distances from its tagged pointer.
        .equ    FIRST, 0 - LIST_TAG
        .equ    REST, 4 - LIST_TAG
        .equ    CHARACTERS, 0 - SYMBOL_TAG
        .equ    FUNCTION_CODE, 0 - FUNCTION_TAG
        .equ    FUNCTION_CAPTURED, 4 - FUNCTION_TAG

# A program begins with a header, at the address program_header. These are the
# distances from there to the addresses that the runtime needs.
        .equ    FIRST_INSTRUCTION, 0
        .equ    GLOBALS_START, 4
        .equ    GLOBALS_END, 8
