"""Модульные тесты вычислителя AST и таблицы констант."""

import unittest

from src.evaluator import EvaluationError, Evaluator
from src.lexer import Lexer
from src.parser import Parser


def _eval_source(source: str):
    """Выполняет лексический, синтаксический разбор и вычисление."""
    tokens = Lexer(source).tokenize()
    ast_tree = Parser(tokens).parse()
    return Evaluator().evaluate(ast_tree)


class TestEvaluator(unittest.TestCase):
    """Тесты вычисления констант, вложенности и семантических ошибок."""

    def test_evaluate_nested_constants(self) -> None:
        """Проверяет подстановку констант во вложенные массивы."""
        src = (
            "alpha: 0.25\n"
            "pair: '( ${alpha} 0.75 )\n"
            "grid: '( ${pair} '( 1.0 ${alpha} ) )\n"
        )
        result = _eval_source(src)
        self.assertEqual(
            result,
            {
                "alpha": 0.25,
                "pair": [0.25, 0.75],
                "grid": [[0.25, 0.75], [1.0, 0.25]],
            },
        )

    def test_evaluate_single_standalone_array(self) -> None:
        """Проверяет вычисление одиночного массива без объявлений."""
        result = _eval_source("'( 1.1 2.2 '( .5 ) )")
        self.assertEqual(result, [1.1, 2.2, [0.5]])

    def test_evaluate_mixed_defs_and_value(self) -> None:
        """Проверяет совместное использование объявлений и значения."""
        result = _eval_source("pi: 3.14\n'( ${pi} 6.28 )")
        self.assertEqual(result, {"pi": 3.14, "values": [3.14, 6.28]})

    def test_undefined_constant_error(self) -> None:
        """Проверяет ошибку при обращении к необъявленной константе."""
        with self.assertRaises(EvaluationError):
            _eval_source("x: ${unknown}")

    def test_duplicate_constant_error(self) -> None:
        """Проверяет ошибку при повторном объявлении константы."""
        with self.assertRaises(EvaluationError):
            _eval_source("dup: 1.0\ndup: 2.0")
