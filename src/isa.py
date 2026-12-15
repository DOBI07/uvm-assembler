"""Спецификация команд учебной виртуальной машины (УВМ), вариант 5.

Каждая команда описана кодом операции (поле A, биты 0-7), размером
в байтах и списком полей: имя, номер первого бита, ширина в битах.
"""

from dataclasses import dataclass

OPCODE_FIELD = "A"
OPCODE_BITS = 8
REGISTER_BITS = 5


@dataclass(frozen=True)
class Field:
    """Поле команды: имя, первый бит и ширина в битах."""

    name: str
    shift: int
    width: int

    @property
    def limit(self):
        """Наибольшее значение, которое помещается в поле."""
        return (1 << self.width) - 1


@dataclass(frozen=True)
class Command:
    """Команда УВМ: мнемоника, код операции, размер и поля B, C, D."""

    name: str
    opcode: int
    size: int
    fields: tuple

    def field(self, name):
        """Возвращает описание поля по имени."""
        for item in self.fields:
            if item.name == name:
                return item
        raise KeyError(name)


LOAD = Command("load", 99, 5, (Field("B", 8, REGISTER_BITS),
                               Field("C", 13, 21)))
READ = Command("read", 60, 3, (Field("B", 8, REGISTER_BITS),
                               Field("C", 13, 5),
                               Field("D", 18, REGISTER_BITS)))
WRITE = Command("write", 41, 3, (Field("B", 8, REGISTER_BITS),
                                 Field("C", 13, 5),
                                 Field("D", 18, REGISTER_BITS)))
BSWAP = Command("bswap", 18, 4, (Field("B", 8, REGISTER_BITS),
                                 Field("C", 13, 16)))

COMMANDS = {command.name: command for command in (LOAD, READ, WRITE, BSWAP)}
BY_OPCODE = {command.opcode: command for command in COMMANDS.values()}
