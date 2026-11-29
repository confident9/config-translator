"""Узлы абстрактного синтаксического дерева (AST)."""

from dataclasses import dataclass
from typing import List, Union


@dataclass(frozen=True)
class NumberNode:
    """Узел числового литерала."""

    value: float
    raw: str
    line: int
    column: int


@dataclass(frozen=True)
class ConstantRefNode:
    """Узел ссылки на константу вида ${имя}."""

    name: str
    line: int
    column: int


ValueNode = Union[NumberNode, ConstantRefNode, "ArrayNode"]


@dataclass(frozen=True)
class ArrayNode:
    """Узел массива вида '( значение ... )."""

    items: List[ValueNode]
    line: int
    column: int


@dataclass(frozen=True)
class ConstantDefNode:
    """Узел объявления константы вида имя: значение."""

    name: str
    value: ValueNode
    line: int
    column: int


@dataclass(frozen=True)
class ProgramNode:
    """Корневой узел программы, содержащий объявления и значения."""

    definitions: List[ConstantDefNode]
    values: List[ValueNode]
