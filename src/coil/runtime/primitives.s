# The values of the primitives. Each is a pointer to a cell, like that of any
# other function: its code, and an empty list of captured values. These cells
# are outside the heap, so the garbage collector leaves them alone.

        .balign 8                       # the lowest 3 bits hold the tag

add_cell:
        .word   add
        .word   EMPTY_LIST
        .equ    add_value, add_cell + FUNCTION_TAG

multiply_cell:
        .word   multiply
        .word   EMPTY_LIST
        .equ    multiply_value, multiply_cell + FUNCTION_TAG

subtract_cell:
        .word   subtract
        .word   EMPTY_LIST
        .equ    subtract_value, subtract_cell + FUNCTION_TAG

quotient_cell:
        .word   quotient
        .word   EMPTY_LIST
        .equ    quotient_value, quotient_cell + FUNCTION_TAG

remainder_cell:
        .word   remainder
        .word   EMPTY_LIST
        .equ    remainder_value, remainder_cell + FUNCTION_TAG

bit_and_cell:
        .word   bit_and
        .word   EMPTY_LIST
        .equ    bit_and_value, bit_and_cell + FUNCTION_TAG

bit_or_cell:
        .word   bit_or
        .word   EMPTY_LIST
        .equ    bit_or_value, bit_or_cell + FUNCTION_TAG

shift_left_cell:
        .word   shift_left
        .word   EMPTY_LIST
        .equ    shift_left_value, shift_left_cell + FUNCTION_TAG

shift_right_cell:
        .word   shift_right
        .word   EMPTY_LIST
        .equ    shift_right_value, shift_right_cell + FUNCTION_TAG

is_less_cell:
        .word   is_less
        .word   EMPTY_LIST
        .equ    is_less_value, is_less_cell + FUNCTION_TAG

equal_cell:
        .word   equal
        .word   EMPTY_LIST
        .equ    equal_value, equal_cell + FUNCTION_TAG

is_list_cell:
        .word   is_list
        .word   EMPTY_LIST
        .equ    is_list_value, is_list_cell + FUNCTION_TAG

is_symbol_cell:
        .word   is_symbol
        .word   EMPTY_LIST
        .equ    is_symbol_value, is_symbol_cell + FUNCTION_TAG

is_integer_cell:
        .word   is_integer
        .word   EMPTY_LIST
        .equ    is_integer_value, is_integer_cell + FUNCTION_TAG

new_label_cell:
        .word   new_label
        .word   EMPTY_LIST
        .equ    new_label_value, new_label_cell + FUNCTION_TAG

cons_cell:
        .word   cons
        .word   EMPTY_LIST
        .equ    cons_value, cons_cell + FUNCTION_TAG

first_cell:
        .word   first
        .word   EMPTY_LIST
        .equ    first_value, first_cell + FUNCTION_TAG

rest_cell:
        .word   rest
        .word   EMPTY_LIST
        .equ    rest_value, rest_cell + FUNCTION_TAG

make_list_cell:
        .word   make_list
        .word   EMPTY_LIST
        .equ    make_list_value, make_list_cell + FUNCTION_TAG

concat_cell:
        .word   concat
        .word   EMPTY_LIST
        .equ    concat_value, concat_cell + FUNCTION_TAG

is_empty_cell:
        .word   is_empty
        .word   EMPTY_LIST
        .equ    is_empty_value, is_empty_cell + FUNCTION_TAG

characters_to_symbol_cell:
        .word   characters_to_symbol
        .word   EMPTY_LIST
        .equ    characters_to_symbol_value, characters_to_symbol_cell + FUNCTION_TAG

symbol_to_characters_cell:
        .word   symbol_to_characters
        .word   EMPTY_LIST
        .equ    symbol_to_characters_value, symbol_to_characters_cell + FUNCTION_TAG

write_character_cell:
        .word   write_character
        .word   EMPTY_LIST
        .equ    write_character_value, write_character_cell + FUNCTION_TAG

read_character_cell:
        .word   read_character
        .word   EMPTY_LIST
        .equ    read_character_value, read_character_cell + FUNCTION_TAG
