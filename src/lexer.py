"""Лексический анализатор для учебного конфигурационного языка."""

import re
from typing import List, Optional, Tuple

from src.tokens import LexerError, Token, TokenType

NUMBER_PATTERN = re.compile(r"\d*\.\d+")
NAME_PATTERN = re.compile(r"[a-z]+")
INVALID_IDENT_CHAR = re.compile(r"[A-Za-z0-9_]")
COMMENT_PREFIX = "--"
ARRAY_START_PREFIX = "'("
CONST_REF_PREFIX = "${"
INITIAL_LINE = 1
INITIAL_COLUMN = 1
ZERO_INDEX = 0
TWO_CHARS = 2
ONE_CHAR = 1


class Lexer:
    """Преобразует входной текст в поток токенов."""

    def __init__(self, source: str) -> None:
        """Инициализирует лексер исходным текстом."""
        self._source = source
        self._length = len(source)
        self._pos = ZERO_INDEX
        self._line = INITIAL_LINE
        self._col = INITIAL_COLUMN

    def tokenize(self) -> List[Token]:
        """Выполняет полный разбор текста и возвращает список токенов."""
        tokens: List[Token] = []
        while self._pos < self._length:
            if self._skip_whitespace():
                continue
            if self._skip_comment():
                continue
            tokens.append(self._next_token())
        tokens.append(Token(TokenType.EOF, "", self._line, self._col))
        return tokens

    def _advance(self, count: int) -> None:
        """Сдвигает текущую позицию на указанное число символов."""
        for _ in range(count):
            ch = self._source[self._pos]
            self._pos += ONE_CHAR
            if ch == "\n":
                self._line += ONE_CHAR
                self._col = INITIAL_COLUMN
            else:
                self._col += ONE_CHAR

    def _skip_whitespace(self) -> bool:
        """Пропускает пробельные символы и переводы строк."""
        if not self._source[self._pos].isspace():
            return False
        while self._pos < self._length and self._source[self._pos].isspace():
            self._advance(ONE_CHAR)
        return True

    def _skip_comment(self) -> bool:
        """Пропускает однострочный комментарий, начинающийся с --."""
        if not self._source.startswith(COMMENT_PREFIX, self._pos):
            return False
        while (
            self._pos < self._length
            and self._source[self._pos] != "\n"
        ):
            self._advance(ONE_CHAR)
        return True

    def _next_token(self) -> Token:
        """Распознает и возвращает следующий токен."""
        token = self._match_punctuation()
        if token is not None:
            return token
        num_match = NUMBER_PATTERN.match(self._source, self._pos)
        if num_match is not None:
            return self._build_number_token(num_match.group(ZERO_INDEX))
        name_match = NAME_PATTERN.match(self._source, self._pos)
        if name_match is not None:
            return self._build_name_token(name_match.group(ZERO_INDEX))
        bad_ch = self._source[self._pos]
        raise LexerError(
            f"Неожиданный символ '{bad_ch}' "
            f"(строка {self._line}, столбец {self._col})"
        )

    def _match_punctuation(self) -> Optional[Token]:
        """Проверяет многосимвольные и одиночные разделители."""
        two_char_map: Tuple[Tuple[str, TokenType], ...] = (
            (ARRAY_START_PREFIX, TokenType.ARRAY_START),
            (CONST_REF_PREFIX, TokenType.CONST_REF_START),
        )
        for prefix, kind in two_char_map:
            if self._source.startswith(prefix, self._pos):
                tok = Token(kind, prefix, self._line, self._col)
                self._advance(TWO_CHARS)
                return tok
        one_char_map = {
            ":": TokenType.COLON,
            ")": TokenType.RPAREN,
            "}": TokenType.RBRACE,
        }
        ch = self._source[self._pos]
        if ch in one_char_map:
            tok = Token(one_char_map[ch], ch, self._line, self._col)
            self._advance(ONE_CHAR)
            return tok
        return None

    def _build_number_token(self, raw: str) -> Token:
        """Создает числовой токен и проверяет отсутствие лишних символов."""
        line, col = self._line, self._col
        self._advance(len(raw))
        if self._pos < self._length:
            next_ch = self._source[self._pos]
            if next_ch == "." or INVALID_IDENT_CHAR.match(next_ch):
                raise LexerError(
                    f"Некорректный формат числа '{raw}{next_ch}' "
                    f"(строка {line}, столбец {col})"
                )
        return Token(TokenType.NUMBER, raw, line, col)

    def _build_name_token(self, raw: str) -> Token:
        """Создает токен имени и проверяет соответствие [a-z]+."""
        line, col = self._line, self._col
        self._advance(len(raw))
        if self._pos < self._length:
            next_ch = self._source[self._pos]
            if INVALID_IDENT_CHAR.match(next_ch):
                raise LexerError(
                    f"Недопустимый символ '{next_ch}' в имени "
                    f"(строка {line}, столбец {col})"
                )
        return Token(TokenType.NAME, raw, line, col)
