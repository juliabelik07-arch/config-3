
"""Синтаксический анализ конфигурационного языка с помощью Lark."""

import json
import re
from dataclasses import dataclass

from lark import Lark, Transformer, UnexpectedInput


#набор правил нашего языка
GRAMMAR = r"""
    start: statement (_separator statement)*

    _separator: _NL+ | ";" _NL*

    ?statement: "var" NAME ":=" value -> constant
              | NAME ":=" value      -> parameter

    ?value: NUMBER    -> number
          | STRING    -> string
          | REFERENCE -> reference
          | array

    array: "array" "(" _NL* ")" -> empty_array
         | "array" "(" _NL* value ("," _NL* value)* _NL* ")" -> filled_array

    NAME: /[a-z]+/
    NUMBER: /-?(?:\d+\.\d*|\.\d+|\d+)(?:[eE][+-]?\d+)?/
    STRING: /@"(?:\\.|[^"\\\r\n])*"/
    REFERENCE: /\$\{[a-z]+\}/

    _NL: /\r?\n/

    %ignore /[ \t\f]+/
"""



class ConfigSyntaxError(ValueError):
    """Ошибка синтаксиса конфигурационного файла."""


@dataclass
class Reference:
    name: str

#преобразует распознанные конструкции в обычные объекты Python
class ConfigTransformer(Transformer):

    def start(self, items):
        return list(items)

    def number(self, items):
        value = str(items[0])
        if any(mark in value for mark in ".eE"):
            return float(value)
        return int(value)

    def string(self, items):
        value = str(items[0])
        return json.loads(value[1:])

    def reference(self, items):
        value = str(items[0])
        return Reference(value[2:-1])

    def empty_array(self, items):
        return []

    def filled_array(self, items):
        return list(items)

    def constant(self, items):
        return ("constant", str(items[0]), items[1])

    def parameter(self, items):
        return ("parameter", str(items[0]), items[1])


#синтаксический анализатор
parser = Lark(
    GRAMMAR,#правила языка
    parser="lalr",#алгоритм синтаксического разбора
    transformer=ConfigTransformer(),#объект, который преобразует распознанные конструкции в значения Python
)

#нужна для вычисления ссылок на ранее объявленные константы
def resolve_value(value, constants):
    if isinstance(value, Reference):
        if value.name not in constants:
            raise ConfigSyntaxError(
                f"неизвестная константа {value.name!r}"
            )
        return constants[value.name]

    if isinstance(value, list):
        return [
            resolve_value(item, constants)
            for item in value
        ]

    return value


#объединяет работу анализатора и обработку данных
def parse_config(source):
    source = source.strip()#Удаляются пробелы и пустые строки в начале и конце

    if not source:#файл пустой, возвращается пустой словарь
        return {}

    try:
        statements = parser.parse(source)#Lark анализирует текст согласно грамматике

    except UnexpectedInput as error: #Если обнаружена ошибка, программа перехватывает UnexpectedInput и преобразует её в ConfigSyntaxError
        if re.search(r'@"[^"]*(?:\r?\n|$)', source):
            message = "незакрытая строка"
        else:
            message = "ошибка синтаксиса"

        raise ConfigSyntaxError(
            f"Строка {error.line}, столбец {error.column}: {message}"
        ) from error

    constants = {}#хранит объявленные константы
    output = {}#хранит параметры, которые попадут в JSON

    for statement_type, name, value in statements:
        if statement_type == "constant":
            if name in constants:
                raise ConfigSyntaxError(
                    f"константа {name!r} уже объявлена"
                )
            constants[name] = resolve_value(value, constants)

        else:
            if name in output:
                raise ConfigSyntaxError(
                    f"параметр {name!r} уже задан"
                )
            output[name] = resolve_value(value, constants)

    return output#Функция возвращает готовый словарь, который main.py преобразует в JSON

