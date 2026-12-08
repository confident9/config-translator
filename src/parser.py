"""Синтаксический анализатор на основе специализированной библиотеки Lark."""

from typing import List, Union

from lark import Lark, Token as lark_token, Transformer, UnexpectedInput, v_args

from src.ast_nodes import (
    ArrayNode,
    ConstantDefNode,
    ConstantRefNode,
    NumberNode,
    ProgramNode,
    ValueNode,
)
from src.tokens import Token, TokenType

GRAMMAR = r"""
start: statement*
?statement: NAME ":" value -> const_def
          | value         -> root_value
?value: NUMBER          -> number
      | array
      | const_ref
array: ARRAY_START value* RPAREN
const_ref: CONST_REF_START NAME RBRACE

ARRAY_START.3: "'("
CONST_REF_START.3: "${"
RPAREN: ")"
RBRACE: "}"
NUMBER: /\d*\.\d+/
NAME: /[a-z]+/
%ignore /--[^\n]*/
%ignore /[\t\f\r\n ]+/
"""


class ParseError(Exception):
    """Исключение при обнаружении синтаксической ошибки."""


@v_args(meta=True)
class AstBuilder(Transformer):
    """Преобразует дерево разбора Lark в узлы AST проекта."""

    def start(self, meta, children) -> ProgramNode:
        definitions = [
            child for child in children if isinstance(child, ConstantDefNode)
        ]
        values = [
            child
            for child in children
            if not isinstance(child, ConstantDefNode)
        ]
        return ProgramNode(definitions=definitions, values=values)

    def root_value(self, meta, children) -> ValueNode:
        return children[0]

    def number(self, meta, children) -> NumberNode:
        raw = str(children[0])
        return NumberNode(float(raw), raw, meta.line, meta.column)

    def array(self, meta, children) -> ArrayNode:
        items = [
            child
            for child in children
            if not isinstance(child, lark_token)
        ]
        return ArrayNode(items, meta.line, meta.column)

    def const_ref(self, meta, children) -> ConstantRefNode:
        return ConstantRefNode(str(children[1]), meta.line, meta.column)

    def const_def(self, meta, children) -> ConstantDefNode:
        return ConstantDefNode(
            str(children[0]), children[1], meta.line, meta.column
        )


class Parser:
    """Строит AST с помощью грамматического парсера Lark (алгоритм LALR)."""

    _parser = Lark(
        GRAMMAR,
        parser="lalr",
        start="start",
        propagate_positions=True,
    )

    def __init__(self, tokens: Union[List[Token], str]) -> None:
        """Принимает исходный текст или поток токенов лексера."""
        if isinstance(tokens, str):
            self._source = tokens
        else:
            self._source = " ".join(self._token_text(token) for token in tokens)

    @staticmethod
    def _token_text(token: Token) -> str:
        if token.kind == TokenType.EOF:
            return ""
        return token.value

    def parse(self) -> ProgramNode:
        """Проверяет грамматику и возвращает построенное AST."""
        try:
            tree = self._parser.parse(self._source)
            return AstBuilder().transform(tree)
        except UnexpectedInput as error:
            raise ParseError(
                f"Синтаксическая ошибка (строка {error.line}, "
                f"столбец {error.column})"
            ) from error
