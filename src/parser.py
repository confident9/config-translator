"""Синтаксический анализатор (рекурсивный спуск по EBNF-грамматике).

Грамматика:
    program    ::= statement* EOF
    statement  ::= const_def | value
    const_def  ::= NAME ':' value
    value      ::= NUMBER | array | const_ref
    array      ::= "'(" value* ')'
    const_ref  ::= '${' NAME '}'
"""

from typing import List

from src.ast_nodes import (
    ArrayNode,
    ConstantDefNode,
    ConstantRefNode,
    NumberNode,
    ProgramNode,
    ValueNode,
)
from src.tokens import Token, TokenType

ZERO_INDEX = 0
ONE_STEP = 1


class ParseError(Exception):
    """Исключение при обнаружении синтаксической ошибки."""


class Parser:
    """Строит AST на основе потока токенов по формальной грамматике."""

    def __init__(self, tokens: List[Token]) -> None:
        """Инициализирует парсер списком токенов."""
        self._tokens = tokens
        self._pos = ZERO_INDEX

    def parse(self) -> ProgramNode:
        """Выполняет разбор всей программы и возвращает ProgramNode."""
        definitions: List[ConstantDefNode] = []
        values: List[ValueNode] = []
        while self._current().kind != TokenType.EOF:
            if self._is_const_definition():
                definitions.append(self._parse_const_def())
            else:
                values.append(self._parse_value())
        return ProgramNode(definitions=definitions, values=values)

    def _current(self) -> Token:
        """Возвращает текущий токен без сдвига позиции."""
        return self._tokens[self._pos]

    def _peek(self, offset: int) -> Token:
        """Возвращает токен со смещением offset вперед."""
        target = self._pos + offset
        if target >= len(self._tokens):
            return self._tokens[-ONE_STEP]
        return self._tokens[target]

    def _advance(self) -> Token:
        """Возвращает текущий токен и переходит к следующему."""
        tok = self._tokens[self._pos]
        if tok.kind != TokenType.EOF:
            self._pos += ONE_STEP
        return tok

    def _expect(self, kind: TokenType, description: str) -> Token:
        """Проверяет тип текущего токена или вызывает ParseError."""
        tok = self._current()
        if tok.kind != kind:
            raise ParseError(
                f"Ожидалось {description}, получено '{tok.value}' "
                f"(строка {tok.line}, столбец {tok.column})"
            )
        return self._advance()

    def _is_const_definition(self) -> bool:
        """Определяет, является ли текущая конструкция объявлением."""
        return (
            self._current().kind == TokenType.NAME
            and self._peek(ONE_STEP).kind == TokenType.COLON
        )

    def _parse_const_def(self) -> ConstantDefNode:
        """Разбирает объявление константы вида имя: значение."""
        name_tok = self._expect(TokenType.NAME, "имя константы")
        self._expect(TokenType.COLON, "':'")
        val_node = self._parse_value()
        return ConstantDefNode(
            name=name_tok.value,
            value=val_node,
            line=name_tok.line,
            column=name_tok.column,
        )

    def _parse_value(self) -> ValueNode:
        """Разбирает значение: число, массив или ссылку на константу."""
        tok = self._current()
        if tok.kind == TokenType.NUMBER:
            self._advance()
            return NumberNode(
                value=float(tok.value),
                raw=tok.value,
                line=tok.line,
                column=tok.column,
            )
        if tok.kind == TokenType.ARRAY_START:
            return self._parse_array()
        if tok.kind == TokenType.CONST_REF_START:
            return self._parse_const_ref()
        raise ParseError(
            f"Неожиданный токен '{tok.value}' при разборе значения "
            f"(строка {tok.line}, столбец {tok.column})"
        )

    def _parse_array(self) -> ArrayNode:
        """Разбирает массив вида '( значение ... )."""
        start_tok = self._expect(TokenType.ARRAY_START, "'('")
        items: List[ValueNode] = []
        while self._current().kind != TokenType.RPAREN:
            if self._current().kind == TokenType.EOF:
                raise ParseError(
                    f"Незакрытый массив, начатый в строке "
                    f"{start_tok.line}, столбце {start_tok.column}"
                )
            items.append(self._parse_value())
        self._expect(TokenType.RPAREN, "')'")
        return ArrayNode(
            items=items,
            line=start_tok.line,
            column=start_tok.column,
        )

    def _parse_const_ref(self) -> ConstantRefNode:
        """Разбирает вычисление константы вида ${имя}."""
        start_tok = self._expect(TokenType.CONST_REF_START, "'${'")
        name_tok = self._expect(TokenType.NAME, "имя константы")
        self._expect(TokenType.RBRACE, "'}'")
        return ConstantRefNode(
            name=name_tok.value,
            line=start_tok.line,
            column=start_tok.column,
        )
