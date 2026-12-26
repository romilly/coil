"""Turns COIL source text into expressions."""

from dataclasses import dataclass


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
    return source.replace("(", " ( ").replace(")", " ) ").split()


def read_expression(tokens: list[str]) -> Expression:
    """Read one expression, removing its tokens from the front of the list."""
    token = tokens.pop(0)
    if token == "(":
        return read_list(tokens)
    return read_atom(token)


def read_list(tokens: list[str]) -> Expression:
    items: list[Expression] = []
    while tokens[0] != ")":
        items.append(read_expression(tokens))
    tokens.pop(0)
    return items


def read_atom(token: str) -> Expression:
    if token == "true":
        return True
    if token == "false":
        return False
    try:
        return int(token)
    except ValueError:
        return Symbol(token)
