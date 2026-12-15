"""Разбор языка ассемблера УВМ в промежуточное представление.

Язык использует «алгебраический» синтаксис: каждая строка — одна команда
в виде присваивания. Регистры — r0..r31, память — mem[...].

    r7 = 724                  загрузка константы       (load)
    r15 = mem[r6 + 4]         чтение из памяти         (read)
    mem[r21 + 3] = r17        запись в память          (write)
    r20 = bswap(mem[894])     унарная операция bswap() (bswap)

Промежуточное представление — список объектов Instruction со значениями
полей A, B, C, D, как в тестах спецификации УВМ.
"""

import re
from dataclasses import dataclass

from isa import BSWAP, LOAD, OPCODE_FIELD, READ, WRITE

COMMENT = "#"
NUMBER = r"(0[xX][0-9a-fA-F]+|\d+)"
REGISTER = r"[rR](\d+)"
MEMORY = rf"mem\[\s*{REGISTER}\s*(?:\+\s*{NUMBER}\s*)?\]"
PATTERNS = (
    (BSWAP, re.compile(rf"^{REGISTER}\s*=\s*bswap\(\s*mem\[\s*{NUMBER}\s*\]"
                       rf"\s*\)$")),
    (READ, re.compile(rf"^{REGISTER}\s*=\s*{MEMORY}$")),
    (WRITE, re.compile(rf"^{MEMORY}\s*=\s*{REGISTER}$")),
    (LOAD, re.compile(rf"^{REGISTER}\s*=\s*{NUMBER}$")),
)
FIELD_ORDER = {
    LOAD.name: ("B", "C"),
    READ.name: ("B", "D", "C"),
    WRITE.name: ("B", "C", "D"),
    BSWAP.name: ("B", "C"),
}
ROLES = {
    LOAD.name: {"B": "register", "C": "constant"},
    READ.name: {"B": "register", "C": "offset", "D": "register"},
    WRITE.name: {"B": "register", "C": "offset", "D": "register"},
    BSWAP.name: {"B": "register", "C": "address"},
}


class AsmError(Exception):
    """Ошибка в тексте программы с номером строки."""

    def __init__(self, line, message):
        """Сохраняет номер строки и сообщение."""
        super().__init__(f"line {line}: {message}")
        self.line = line


@dataclass
class Instruction:
    """Команда в промежуточном представлении."""

    command: object
    fields: dict
    line: int
    source: str

    def describe(self):
        """Поля и значения в формате тестов спецификации: A=99, B=7, C=724."""
        return ", ".join(f"{name}={value}"
                         for name, value in self.fields.items())


def to_number(text):
    """Переводит десятичную или шестнадцатеричную (0x...) запись в число."""
    return int(text, 0) if text.lower().startswith("0x") else int(text)


def build_fields(command, values, line):
    """Собирает поля A, B, C, D и проверяет их диапазоны."""
    fields = {OPCODE_FIELD: command.opcode}
    for name, text in zip(FIELD_ORDER[command.name], values):
        value = to_number(text) if text is not None else 0
        field = command.field(name)
        if value > field.limit:
            role = ROLES[command.name][name]
            shown = f"r{value}" if role == "register" else str(value)
            allowed = (f"r0..r{field.limit}" if role == "register"
                       else f"0..{field.limit}")
            raise AsmError(line, f"{command.name}: {role} {shown} is out "
                                 f"of range ({allowed})")
        fields[name] = value
    return {name: fields[name] for name in sorted(fields)}


def parse_line(text, line):
    """Разбирает одну строку программы; пустая строка даёт None."""
    code = text.split(COMMENT, 1)[0].strip()
    if not code:
        return None
    for command, pattern in PATTERNS:
        match = pattern.match(code)
        if match:
            fields = build_fields(command, match.groups(), line)
            return Instruction(command, fields, line, code)
    raise AsmError(line, f"unknown instruction: '{code}'")


def parse_program(text):
    """Переводит текст программы в список команд Instruction."""
    program = []
    for line, row in enumerate(text.splitlines(), start=1):
        instruction = parse_line(row, line)
        if instruction is not None:
            program.append(instruction)
    return program
