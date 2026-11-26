"""Lexer, parser and evaluator for the educational configuration language."""
from __future__ import annotations

from typing import Any

import yaml
from lark import Lark, Transformer, UnexpectedInput
from lark.exceptions import VisitError


GRAMMAR = r"""
    start: declaration* value

    declaration: "var" NAME ":=" value ";"

    ?value: NUMBER                 -> number
          | array
          | dictionary
          | expression

    array: "(" "list" value* ")"

    dictionary: "{" [pair ("," pair)*] "}"
    pair: NAME "=>" value

    ?expression: "[" "+" expr expr "]"  -> add
               | "[" "len" expr "]"     -> length

    ?expr: NUMBER       -> number
         | NAME         -> reference
         | array
         | dictionary
         | expression

    NAME: /[A-Z]+/
    NUMBER: /\d*\.\d+/

    %import common.WS
    %ignore WS
"""


class ConfigurationError(Exception):
    """Raised for invalid source text or invalid constant expressions."""


class Evaluator(Transformer):
    """Evaluate parsed values and compile-time expressions."""

    def __init__(self):
        super().__init__()
        self.constants: dict[str, Any] = {}

    def start(self, items):
        if not items:
            raise ConfigurationError("Не задано итоговое значение конфигурации.")
        return items[-1]

    def declaration(self, items):
        name_token, value = items
        name = str(name_token)
        if name in self.constants:
            raise ConfigurationError(
                f"Константа {name} объявлена повторно."
            )
        self.constants[name] = value
        return ("declaration", name)

    def number(self, items):
        return float(str(items[0]))

    def array(self, items):
        return list(items)

    def pair(self, items):
        return str(items[0]), items[1]

    def dictionary(self, items):
        result = {}
        for item in items:
            if item is None:
                continue
            key, value = item
            if key in result:
                raise ConfigurationError(
                    f"Ключ {key} повторяется в словаре."
                )
            result[key] = value
        return result

    def reference(self, items):
        name = str(items[0])
        if name not in self.constants:
            raise ConfigurationError(
                f"Неизвестная константа: {name}."
            )
        return self.constants[name]

    def add(self, items):
        left, right = items
        if isinstance(left, bool) or isinstance(right, bool):
            raise ConfigurationError("Операция сложения ожидает числа.")
        if not isinstance(left, (int, float)):
            raise ConfigurationError("Левый аргумент сложения должен быть числом.")
        if not isinstance(right, (int, float)):
            raise ConfigurationError("Правый аргумент сложения должен быть числом.")
        return left + right

    def length(self, items):
        value = items[0]
        if not isinstance(value, (list, dict)):
            raise ConfigurationError(
                "Функция len() принимает массив или словарь."
            )
        return len(value)


def parse_and_convert(source: str) -> str:
    """Parse source, evaluate constants and return YAML text."""
    try:
        tree = Lark(GRAMMAR, parser="lalr", start="start").parse(source)
        result = Evaluator().transform(tree)
    except UnexpectedInput as error:
        context = error.get_context(source, span=35).strip()
        raise ConfigurationError(
            f"Синтаксическая ошибка в строке {error.line}, "
            f"позиция {error.column}.\n{context}"
        ) from error
    except VisitError as error:
        if isinstance(error.orig_exc, ConfigurationError):
            raise error.orig_exc
        raise ConfigurationError(str(error.orig_exc)) from error
    except ConfigurationError:
        raise

    return yaml.safe_dump(
        result,
        allow_unicode=True,
        sort_keys=False,
        default_flow_style=False,
    )
