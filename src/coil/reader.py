"""Turns COIL source text into expressions."""

import re
from dataclasses import dataclass

from coil.integers import check_range
from coil.mistakes import Mistake

# Square brackets make an ordinary list. They only help the human reader.
CLOSING_BRACKETS = {"(": ")", "[": "]"}

CONSTANTS = {"true": True, "false": False, "nil": None}

COMMENT = re.compile(r";.*")
STARTS_LIKE_INTEGER = re.compile(r"[+-]?[0-9]")
# In Clojure a leading zero means octal, which COIL leaves out.
INTEGER = re.compile(r"[+-]?(0|[1-9][0-9]*)")


@dataclass(frozen=True)
class Symbol:
    name: str


type Expression = int | bool | None | Symbol | tuple[Expression, ...]


def read_program(source: str) -> list[Expression]:
    tokens = split_into_tokens(source)
    expressions: list[Expression] = []
    while tokens:
        expressions.append(read_expression(tokens))
    return expressions


def is_unfinished(source: str) -> bool:
    """Say whether more text could complete the last expression."""
    tokens = split_into_tokens(source)
    opened = sum(token in CLOSING_BRACKETS for token in tokens)
    closed = sum(token in CLOSING_BRACKETS.values() for token in tokens)
    return opened > closed or tokens[-1:] == ["'"]


def split_into_tokens(source: str) -> list[str]:
    source = COMMENT.sub("", source).replace(",", " ")
    for mark in "()[]'":
        source = source.replace(mark, f" {mark} ")
    return source.split()


def read_expression(tokens: list[str]) -> Expression:
    """Read one expression, removing its tokens from the front of the list."""
    if not tokens:
        raise Mistake("the program ends too soon")
    token = tokens.pop(0)
    if token in CLOSING_BRACKETS.values():
        raise Mistake("a closing bracket is out of place")
    if token in CLOSING_BRACKETS:
        return read_list(tokens, CLOSING_BRACKETS[token])
    if token == "'":
        return (Symbol("quote"), read_expression(tokens))
    return read_atom(token)


def read_list(tokens: list[str], closing_bracket: str) -> Expression:
    items: list[Expression] = []
    while tokens[:1] != [closing_bracket]:
        items.append(read_expression(tokens))
    tokens.pop(0)
    return tuple(items)


def read_atom(token: str) -> Expression:
    if token in CONSTANTS:
        return CONSTANTS[token]
    if STARTS_LIKE_INTEGER.match(token):
        return read_integer(token)
    return Symbol(token)


def read_integer(token: str) -> int:
    if INTEGER.fullmatch(token):
        return check_range(int(token))
    raise Mistake(f"{token} is not a well-formed integer")
