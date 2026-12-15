"""Перевод промежуточного представления в машинный код УВМ.

Поля команды складываются в одно число: поле A занимает биты 0-7,
остальные поля сдвигаются на свой первый бит. Число записывается
байтами от младшего к старшему (little-endian), длина — размер команды.

Пример (A=99, B=7, C=724):
    99 | 7 << 8 | 724 << 13 = 0x5A8763 -> 0x63, 0x87, 0x5A, 0x00, 0x00
"""

from isa import OPCODE_FIELD

BYTE_ORDER = "little"


def encode(instruction):
    """Возвращает машинный код одной команды (bytes)."""
    command = instruction.command
    value = instruction.fields[OPCODE_FIELD]
    for field in command.fields:
        value |= instruction.fields[field.name] << field.shift
    return value.to_bytes(command.size, BYTE_ORDER)


def assemble(program):
    """Возвращает машинный код всей программы."""
    return b"".join(encode(instruction) for instruction in program)


def format_bytes(code):
    """Байты в формате тестов спецификации: 0x63, 0x87, 0x5A."""
    return ", ".join(f"0x{byte:02X}" for byte in code)
