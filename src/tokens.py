"""Определение типов токенов и структуры токена для лексера."""

from dataclasses import dataclass
from enum import Enum


class TokenType(Enum):
    """Перечисление допустимых типов токенов конфигурационного языка."""

    NUMBER = "NUMBER"
    NAME = "NAME"
    COLON = "COLON"
    ARRAY_START = "ARRAY_START"
    RPAREN = "RPAREN"
    CONST_REF_START = "CONST_REF_START"
    RBRACE = "RBRACE"
    EOF = "EOF"


@dataclass(frozen=True)
class Token:
    """Представление одного лексического токена с позицией в тексте."""

    kind: TokenType
    value: str
    line: int
    column: int


class LexerError(Exception):
    """Исключение при обнаружении лексической ошибки."""
