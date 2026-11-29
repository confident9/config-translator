"""Интерфейс командной строки для транслятора конфигурации в YAML."""

import sys
from typing import Optional, TextIO

from src.evaluator import EvaluationError, Evaluator
from src.lexer import Lexer
from src.parser import ParseError, Parser
from src.tokens import LexerError
from src.yaml_serializer import serialize_yaml

EXIT_SUCCESS = 0
EXIT_FAILURE = 1


def translate_text(source: str) -> str:
    """Выполняет полный цикл трансляции текста конфигурации в YAML."""
    tokens = Lexer(source).tokenize()
    ast_tree = Parser(tokens).parse()
    evaluated = Evaluator().evaluate(ast_tree)
    return serialize_yaml(evaluated)


def run_cli(
    stdin_stream: Optional[TextIO] = None,
    stdout_stream: Optional[TextIO] = None,
    stderr_stream: Optional[TextIO] = None,
) -> int:
    """Читает конфигурацию из stdin и выводит YAML в stdout."""
    in_stream = stdin_stream if stdin_stream is not None else sys.stdin
    out_stream = stdout_stream if stdout_stream is not None else sys.stdout
    err_stream = stderr_stream if stderr_stream is not None else sys.stderr
    source = in_stream.read()
    try:
        yaml_output = translate_text(source)
    except (LexerError, ParseError, EvaluationError) as err:
        err_stream.write(f"Ошибка трансляции: {err}\n")
        return EXIT_FAILURE
    out_stream.write(yaml_output)
    return EXIT_SUCCESS
