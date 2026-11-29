"""Интеграционные тесты CLI (ввод из stdin, вывод YAML в stdout)."""

import io
import unittest

from src.cli import EXIT_FAILURE, EXIT_SUCCESS, run_cli


class TestCli(unittest.TestCase):
    """Тесты сквозной трансляции через потоки ввода-вывода."""

    def test_cli_success_translation(self) -> None:
        """Проверяет успешную трансляцию конфигурации из stdin в stdout."""
        src = (
            "-- Тестовый конфиг\n"
            "limit: 10.5\n"
            "bounds: '( 0.0 ${limit} )\n"
        )
        in_buf = io.StringIO(src)
        out_buf = io.StringIO()
        err_buf = io.StringIO()
        code = run_cli(in_buf, out_buf, err_buf)
        self.assertEqual(code, EXIT_SUCCESS)
        self.assertEqual(err_buf.getvalue(), "")
        expected = (
            "limit: 10.5\n"
            "bounds:\n"
            "  - 0.0\n"
            "  - 10.5\n"
        )
        self.assertEqual(out_buf.getvalue(), expected)

    def test_cli_reports_syntax_error_to_stderr(self) -> None:
        """Проверяет вывод сообщения об ошибке в stderr при неверном вводе."""
        in_buf = io.StringIO("bad: '( 1.0 ")
        out_buf = io.StringIO()
        err_buf = io.StringIO()
        code = run_cli(in_buf, out_buf, err_buf)
        self.assertEqual(code, EXIT_FAILURE)
        self.assertEqual(out_buf.getvalue(), "")
        self.assertIn("Ошибка трансляции", err_buf.getvalue())
