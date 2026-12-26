"""Turns COIL source text into expressions."""

import re
from dataclasses import dataclass

from coil.integers import check_range

# Square brackets make an ordinary list. They only help the human reader.
CLOSING_BRACKETS = {"(": ")", "[": "]"}

COMMENT = re.compile(r";.*")


@dataclass(frozen=True)
class Symbol:
    name: str


type Expression = int | bool | Symbol | list[Expression]


def read_program(source: str) -> list[Expression]:
    tokens = split_into_tokens(source)
    expressions: list[Expression] = []
    while tokens:
        expressions.append(read_expression(tokens))
    return expressions


def split_into_tokens(source: str) -> list[str]:
    source = COMMENT.sub("", source).replace(",", " ")
    for bracket in "()[]":
        source = source.replace(bracket, f" {bracket} ")
    return source.split()


def read_expression(tokens: list[str]) -> Expression:
    """Read one expression, removing its tokens from the front of the list."""
    token = tokens.pop(0)
    if token in CLOSING_BRACKETS:
        return read_list(tokens, CLOSING_BRACKETS[token])
    return read_atom(token)


def read_list(tokens: list[str], closing_bracket: str) -> Expression:
    items: list[Expression] = []
    while tokens[0] != closing_bracket:
        items.append(read_expression(tokens))
    tokens.pop(0)
    return items


def read_atom(token: str) -> Expression:
    if token == "true":
        return True
    if token == "false":
        return False
    try:
        number = int(token)
    except ValueError:
        return Symbol(token)
    return check_range(number)
