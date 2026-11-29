"""Модульные тесты сериализатора в формат YAML."""

import unittest

from src.yaml_serializer import serialize_yaml


class TestYamlSerializer(unittest.TestCase):
    """Тесты корректного форматирования словарей, списков и чисел."""

    def test_serialize_mapping_with_nested_list(self) -> None:
        """Проверяет форматирование словаря с вложенным списком."""
        data = {
            "rate": 0.5,
            "matrix": [[1.0, 2.0], [3.0]],
        }
        expected = (
            "rate: 0.5\n"
            "matrix:\n"
            "  -\n"
            "    - 1.0\n"
            "    - 2.0\n"
            "  -\n"
            "    - 3.0\n"
        )
        self.assertEqual(serialize_yaml(data), expected)

    def test_serialize_empty_containers(self) -> None:
        """Проверяет форматирование пустых списков и словарей."""
        self.assertEqual(serialize_yaml([]), "[]\n")
        self.assertEqual(serialize_yaml({}), "{}\n")
        self.assertEqual(serialize_yaml({"items": []}), "items: []\n")

    def test_serialize_scalar_float(self) -> None:
        """Проверяет форматирование одиночного числа."""
        self.assertEqual(serialize_yaml(0.25), "0.25\n")
