"""Тесты разбора языка ассемблера в промежуточное представление."""

import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))

from asm_parser import AsmError, parse_program  # noqa: E402

SPEC_TESTS = {
    "r7 = 724": {"A": 99, "B": 7, "C": 724},
    "r15 = mem[r6 + 4]": {"A": 60, "B": 15, "C": 4, "D": 6},
    "mem[r21 + 3] = r17": {"A": 41, "B": 21, "C": 3, "D": 17},
    "r20 = bswap(mem[894])": {"A": 18, "B": 20, "C": 894},
}


def fields(text):
    """Возвращает поля единственной команды программы."""
    return parse_program(text)[0].fields


class SpecificationTest(unittest.TestCase):
    """Ассемблер даёт те же поля, что тесты спецификации УВМ."""

    def test_spec_fields(self):
        """Каждая команда из спецификации."""
        for text, expected in SPEC_TESTS.items():
            with self.subTest(command=text):
                self.assertEqual(fields(text), expected)

    def test_spec_program(self):
        """Файл programs/spec_test.asm даёт все четыре теста по порядку."""
        path = os.path.join(ROOT, "programs", "spec_test.asm")
        with open(path, encoding="utf-8") as file:
            program = parse_program(file.read())
        self.assertEqual([item.fields for item in program],
                         list(SPEC_TESTS.values()))

    def test_describe(self):
        """Формат вывода как в спецификации."""
        program = parse_program("r7 = 724")
        self.assertEqual(program[0].describe(), "A=99, B=7, C=724")


class SyntaxTest(unittest.TestCase):
    """Варианты записи команд."""

    def test_offset_is_optional(self):
        """mem[rX] означает смещение 0."""
        self.assertEqual(fields("r2 = mem[r3]")["C"], 0)
        self.assertEqual(fields("mem[r4] = r5")["C"], 0)

    def test_hex_spaces_case(self):
        """Шестнадцатеричные числа, лишние пробелы, R и r."""
        self.assertEqual(fields("R1=0x10")["C"], 16)
        self.assertEqual(fields("r1 = bswap( mem[ 0xFF ] )")["C"], 255)
        self.assertEqual(fields("mem[ r1 +31 ]=r31")["C"], 31)

    def test_comments_and_blank_lines(self):
        """Комментарии # и пустые строки пропускаются."""
        program = parse_program("# заголовок\n\nr1 = 1  # один\n\n")
        self.assertEqual(len(program), 1)
        self.assertEqual(program[0].line, 3)


class LimitsTest(unittest.TestCase):
    """Границы полей команд."""

    def test_maximum_values(self):
        """Наибольшие допустимые значения помещаются в поля."""
        self.assertEqual(fields("r31 = 2097151")["C"], 2097151)
        self.assertEqual(fields("r0 = bswap(mem[65535])")["C"], 65535)

    def test_out_of_range(self):
        """Регистр, константа, смещение и адрес вне диапазона."""
        for text in ("r32 = 1", "r1 = 2097152", "r1 = mem[r2 + 32]",
                     "mem[r40] = r1", "r1 = bswap(mem[65536])"):
            with self.subTest(command=text):
                with self.assertRaises(AsmError):
                    parse_program(text)

    def test_unknown_instruction(self):
        """Неизвестная запись — ошибка с номером строки."""
        for text in ("r1 = -5", "mov r1, 2", "r1 = mem[5]", "r1 = r2"):
            with self.subTest(command=text):
                with self.assertRaises(AsmError) as error:
                    parse_program("r0 = 0\n" + text)
                self.assertEqual(error.exception.line, 2)


if __name__ == "__main__":
    unittest.main()
