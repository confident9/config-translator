"""Модульные тесты синтаксического анализатора."""

import unittest

from src.ast_nodes import ArrayNode, ConstantDefNode, ConstantRefNode
from src.ast_nodes import NumberNode
from src.lexer import Lexer
from src.parser import ParseError, Parser


def _parse_source(source: str):
    """Вспомогательная функция токенизации и разбора текста."""
    tokens = Lexer(source).tokenize()
    return Parser(tokens).parse()


class TestParser(unittest.TestCase):
    """Тесты построения AST и выявления синтаксических ошибок."""

    def test_const_definition_and_number(self) -> None:
        """Проверяет разбор объявления числовой константы."""
        prog = _parse_source("threshold: .75")
        self.assertEqual(len(prog.definitions), 1)
        self.assertEqual(len(prog.values), 0)
        defn = prog.definitions[0]
        self.assertIsInstance(defn, ConstantDefNode)
        self.assertEqual(defn.name, "threshold")
        self.assertIsInstance(defn.value, NumberNode)

    def test_nested_arrays_and_const_ref(self) -> None:
        """Проверяет разбор вложенных массивов и ссылок ${имя}."""
        src = "base: 1.5\nmatrix: '( '( ${base} 2.0 ) '( .5 ) )"
        prog = _parse_source(src)
        self.assertEqual(len(prog.definitions), 2)
        matrix_node = prog.definitions[1].value
        self.assertIsInstance(matrix_node, ArrayNode)
        self.assertEqual(len(matrix_node.items), 2)
        inner = matrix_node.items[0]
        self.assertIsInstance(inner, ArrayNode)
        self.assertIsInstance(inner.items[0], ConstantRefNode)

    def test_unclosed_array_error(self) -> None:
        """Проверяет ошибку при незакрытом массиве."""
        with self.assertRaises(ParseError):
            _parse_source("items: '( 1.0 2.0")

    def test_missing_value_after_colon(self) -> None:
        """Проверяет ошибку при отсутствии значения после двоеточия."""
        with self.assertRaises(ParseError):
            _parse_source("empty:")

    def test_bare_name_as_value_error(self) -> None:
        """Проверяет ошибку при использовании имени без ${...}."""
        with self.assertRaises(ParseError):
            _parse_source("a: 1.0\nb: a")

    def test_unclosed_const_ref_error(self) -> None:
        """Проверяет ошибку при незакрытой фигурной скобке в ${...}."""
        with self.assertRaises(ParseError):
            _parse_source("a: 1.0\nb: ${a")
