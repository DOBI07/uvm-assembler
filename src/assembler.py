"""Ассемблер учебной виртуальной машины (УВМ), вариант 5.

Переводит текст программы на языке ассемблера в промежуточное
представление, затем в машинный код и записывает его в двоичный файл.
Выводит размер файла в байтах; в режиме тестирования — машинный код
каждой команды в байтовом формате тестов спецификации УВМ.
"""

import argparse
import sys

from asm_parser import AsmError, parse_program
from encoder import assemble, encode, format_bytes

UTF8 = "utf-8"


def parse_args(argv):
    """Разбирает аргументы командной строки."""
    parser = argparse.ArgumentParser(
        prog="assembler.py",
        description="Ассемблер учебной виртуальной машины (вариант 5)")
    parser.add_argument("-i", "--input", required=True,
                        help="путь к исходному файлу с текстом программы")
    parser.add_argument("-o", "--output", required=True,
                        help="путь к двоичному файлу-результату")
    parser.add_argument("-t", "--test", action="store_true",
                        help="режим тестирования")
    return parser.parse_args(argv)


def read_source(path):
    """Читает исходный текст программы."""
    with open(path, encoding=UTF8) as file:
        return file.read()


def show_machine_code(program):
    """Печатает машинный код каждой команды в байтовом формате."""
    for instruction in program:
        print(f"{instruction.source:<28} {format_bytes(encode(instruction))}")


def write_binary(path, code):
    """Записывает машинный код в двоичный файл."""
    with open(path, "wb") as file:
        file.write(code)


def main(argv=None):
    """Точка входа ассемблера. Возвращает код завершения."""
    options = parse_args(argv)
    try:
        program = parse_program(read_source(options.input))
    except AsmError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    except (OSError, UnicodeDecodeError) as error:
        print(f"error: cannot read {options.input}: {error}",
              file=sys.stderr)
        return 1
    code = assemble(program)
    try:
        write_binary(options.output, code)
    except OSError as error:
        print(f"error: cannot write {options.output}: {error.strerror}",
              file=sys.stderr)
        return 1
    if options.test:
        show_machine_code(program)
    print(f"Binary size: {len(code)} bytes ({len(program)} instructions)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
