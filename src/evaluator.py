"""Вычислитель AST и разрешитель констант на этапе трансляции."""

from typing import Any, Dict, List

from src.ast_nodes import (
    ArrayNode,
    ConstantRefNode,
    NumberNode,
    ProgramNode,
    ValueNode,
)

EMPTY_COUNT = 0
SINGLE_COUNT = 1
ZERO_INDEX = 0


class EvaluationError(Exception):
    """Исключение при семантической ошибке вычисления констант."""


class Evaluator:
    """Вычисляет значения AST и формирует итоговую структуру данных."""

    def __init__(self) -> None:
        """Инициализирует таблицу констант."""
        self._constants: Dict[str, Any] = {}

    def evaluate(self, program: ProgramNode) -> Any:
        """Вычисляет все объявления и корневые значения программы."""
        self._constants.clear()
        for definition in program.definitions:
            if definition.name in self._constants:
                raise EvaluationError(
                    f"Повторное объявление константы '{definition.name}' "
                    f"(строка {definition.line}, столбец {definition.column})"
                )
            resolved = self._eval_value(definition.value)
            self._constants[definition.name] = resolved
        resolved_values = [self._eval_value(v) for v in program.values]
        return self._build_root(resolved_values)

    def _eval_value(self, node: ValueNode) -> Any:
        """Рекурсивно вычисляет узел значения."""
        if isinstance(node, NumberNode):
            return node.value
        if isinstance(node, ArrayNode):
            return [self._eval_value(item) for item in node.items]
        if isinstance(node, ConstantRefNode):
            if node.name not in self._constants:
                raise EvaluationError(
                    f"Неопределенная константа '{node.name}' "
                    f"(строка {node.line}, столбец {node.column})"
                )
            return self._clone_value(self._constants[node.name])
        raise EvaluationError(f"Неизвестный узел AST: {type(node).__name__}")

    def _clone_value(self, value: Any) -> Any:
        """Создает глубокую копию значения для изоляции массивов."""
        if isinstance(value, list):
            return [self._clone_value(item) for item in value]
        return value

    def _build_root(self, values: List[Any]) -> Any:
        """Формирует итоговую структуру для сериализации в YAML."""
        has_defs = len(self._constants) > EMPTY_COUNT
        val_count = len(values)
        if has_defs and val_count == EMPTY_COUNT:
            return dict(self._constants)
        if not has_defs and val_count == SINGLE_COUNT:
            return values[ZERO_INDEX]
        if not has_defs:
            return values
        output: Dict[str, Any] = dict(self._constants)
        output["values"] = (
            values[ZERO_INDEX] if val_count == SINGLE_COUNT else values
        )
        return output
