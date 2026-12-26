"""Turns COIL source text into expressions."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Symbol:
    name: str


type Expression = int | Symbol | list[Expression]


def read(source: str) -> Expression:
    return read_expression(split_into_tokens(source))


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
    try:
        return int(token)
    except ValueError:
        return Symbol(token)
