"""Сериализатор вычисленных структур данных в формат YAML."""

from typing import Any, List

INDENT_STEP = 2
INITIAL_INDENT = 0
EMPTY_LEN = 0


def serialize_yaml(data: Any) -> str:
    """Преобразует данные Python (dict, list, float) в строку YAML."""
    lines: List[str] = []
    _format_node(data, INITIAL_INDENT, lines)
    return "\n".join(lines) + "\n"


def _format_node(value: Any, indent: int, lines: List[str]) -> None:
    """Рекурсивно добавляет YAML-представление узла в список строк."""
    prefix = " " * indent
    if isinstance(value, dict):
        _format_dict(value, indent, prefix, lines)
        return
    if isinstance(value, list):
        _format_list(value, indent, prefix, lines)
        return
    lines.append(f"{prefix}{_format_scalar(value)}")


def _format_dict(
    mapping: dict,
    indent: int,
    prefix: str,
    lines: List[str],
) -> None:
    """Форматирует словарь в YAML-отображение."""
    if len(mapping) == EMPTY_LEN:
        lines.append(f"{prefix}{{}}")
        return
    for key, val in mapping.items():
        if isinstance(val, (dict, list)) and len(val) > EMPTY_LEN:
            lines.append(f"{prefix}{key}:")
            _format_node(val, indent + INDENT_STEP, lines)
        elif isinstance(val, list):
            lines.append(f"{prefix}{key}: []")
        elif isinstance(val, dict):
            lines.append(f"{prefix}{key}: {{}}")
        else:
            lines.append(f"{prefix}{key}: {_format_scalar(val)}")


def _format_list(
    items: list,
    indent: int,
    prefix: str,
    lines: List[str],
) -> None:
    """Форматирует список в YAML-последовательность."""
    if len(items) == EMPTY_LEN:
        lines.append(f"{prefix}[]")
        return
    for item in items:
        if isinstance(item, list):
            _format_nested_list_item(item, indent, prefix, lines)
        elif isinstance(item, dict):
            _format_nested_dict_item(item, indent, prefix, lines)
        else:
            lines.append(f"{prefix}- {_format_scalar(item)}")


def _format_nested_list_item(
    item: list,
    indent: int,
    prefix: str,
    lines: List[str],
) -> None:
    """Форматирует вложенный список внутри элемента списка YAML."""
    if len(item) == EMPTY_LEN:
        lines.append(f"{prefix}- []")
        return
    lines.append(f"{prefix}-")
    _format_node(item, indent + INDENT_STEP, lines)


def _format_nested_dict_item(
    item: dict,
    indent: int,
    prefix: str,
    lines: List[str],
) -> None:
    """Форматирует словарь внутри элемента списка YAML."""
    if len(item) == EMPTY_LEN:
        lines.append(f"{prefix}- {{}}")
        return
    lines.append(f"{prefix}-")
    _format_node(item, indent + INDENT_STEP, lines)


def _format_scalar(value: Any) -> str:
    """Форматирует скалярное числовое значение."""
    if isinstance(value, float):
        return repr(value)
    return str(value)
