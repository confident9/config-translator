"""Модульные тесты лексического анализатора."""

import unittest

from src.lexer import Lexer
from src.tokens import LexerError, TokenType


class TestLexer(unittest.TestCase):
    """Тесты распознавания токенов и обработки ошибок лексера."""

    def test_numbers_and_leading_dot(self) -> None:
        """Проверяет разбор чисел формата \\d*\\.\\d+."""
        tokens = Lexer("0.0 .5 123.456").tokenize()
        kinds = [t.kind for t in tokens]
        values = [t.value for t in tokens]
        self.assertEqual(
            kinds,
            [
                TokenType.NUMBER,
                TokenType.NUMBER,
                TokenType.NUMBER,
                TokenType.EOF,
            ],
        )
        self.assertEqual(values, ["0.0", ".5", "123.456", ""])

    def test_comments_are_skipped(self) -> None:
        """Проверяет игнорирование однострочных комментариев --."""
        src = "-- комментарий в начале\nrate: 0.5 -- в конце строки\n"
        tokens = Lexer(src).tokenize()
        kinds = [t.kind for t in tokens]
        self.assertEqual(
            kinds,
            [
                TokenType.NAME,
                TokenType.COLON,
                TokenType.NUMBER,
                TokenType.EOF,
            ],
        )

    def test_arrays_and_const_ref(self) -> None:
        """Проверяет токенизацию массивов и ссылок на константы."""
        src = "'( ${alpha} 1.5 '( .25 ) )"
        tokens = Lexer(src).tokenize()
        kinds = [t.kind for t in tokens]
        self.assertEqual(
            kinds,
            [
                TokenType.ARRAY_START,
                TokenType.CONST_REF_START,
                TokenType.NAME,
                TokenType.RBRACE,
                TokenType.NUMBER,
                TokenType.ARRAY_START,
                TokenType.NUMBER,
                TokenType.RPAREN,
                TokenType.RPAREN,
                TokenType.EOF,
            ],
        )

    def test_uppercase_name_rejected(self) -> None:
        """Проверяет ошибку при использовании заглавных букв в имени."""
        with self.assertRaises(LexerError):
            Lexer("MyVar: 1.0").tokenize()

    def test_integer_without_dot_rejected(self) -> None:
        """Проверяет ошибку для целого числа без десятичной точки."""
        with self.assertRaises(LexerError):
            Lexer("count: 42").tokenize()

    def test_invalid_character_rejected(self) -> None:
        """Проверяет ошибку при встрече недопустимого символа."""
        with self.assertRaises(LexerError):
            Lexer("rate: 1.0 @").tokenize()
