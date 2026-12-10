"""Командная строка преобразователя конфигураций."""

import argparse
import os
import sys
import tempfile
from pathlib import Path

from .parser import ConfigEvaluationError, ConfigSyntaxError, parse_config
from .xml_writer import to_xml


def build_argument_parser():
    """Создаёт парсер аргументов командной строки."""
    parser = argparse.ArgumentParser(
        description="Преобразование учебного конфигурационного языка в XML."
    )
    parser.add_argument(
        "-o", "--output", required=True, help="Путь выходного XML-файла."
    )
    return parser


def _write_atomically(destination, content):
    """Записывает содержимое через временный файл и атомарную замену."""
    path = Path(destination)
    temporary_path = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=path.parent,
            prefix=f".{path.name}.", suffix=".tmp", delete=False
        ) as temporary:
            temporary.write(content)
            temporary_path = temporary.name
        os.replace(temporary_path, path)
    finally:
        if temporary_path and os.path.exists(temporary_path):
            os.unlink(temporary_path)


def main(argv=None):
    """Читает stdin, преобразует конфигурацию и записывает XML."""
    arguments = build_argument_parser().parse_args(argv)
    try:
        values = parse_config(sys.stdin.read())
        xml_content = to_xml(values)
        _write_atomically(arguments.output, xml_content)
    except (
        ConfigSyntaxError,
        ConfigEvaluationError,
        OSError,
        TypeError,
    ) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1
    return 0
