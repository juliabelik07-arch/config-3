
"""Командная строка для преобразования конфигурации в JSON."""

import argparse
import json
from pathlib import Path
import sys

from src.lark_parser import ConfigSyntaxError, parse_config


#функция настраивает параметры командной строки
def build_argument_parser():
    parser = argparse.ArgumentParser(
        description="Преобразование конфигурации в JSON."
    )
    parser.add_argument(
        "-i", "--input", required=True,
        help="путь к входному файлу"
    )
    parser.add_argument(
        "-o", "--output", required=True,
        help="путь к выходному JSON-файлу"
    )
    return parser


#основная функция преобразования
def translate(input_path, output_path):
    source = Path(input_path).read_text(encoding="utf-8")#чтение файла
    result = parse_config(source)#передаётся в lark_parser.py, там проверяется синтаксис, распознаются значения и обрабатываются константы

    destination = Path(output_path)
    destination.parent.mkdir(parents=True, exist_ok=True)#создание папки

    destination.write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n",#сохранение JSON
        encoding="utf-8",
    )


def main():
    arguments = build_argument_parser().parse_args()

    try:
        translate(arguments.input, arguments.output)
    except (OSError, ConfigSyntaxError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1

    print(f"JSON успешно сохранен: {arguments.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


#python -m src.main --input examples/01_web.json.conf --output output/web.json
#python -m src.main --input examples/02_shop.conf --output output/shop.json
#python -m src.main --input examples/03_university.conf --output output/university.json

#Get-Content output/web.json
#Get-Content output/shop.json
#Get-Content output/university.json