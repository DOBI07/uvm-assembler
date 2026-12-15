"""Тесты перевода промежуточного представления в машинный код."""

import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSEMBLER = os.path.join(ROOT, "src", "assembler.py")
sys.path.insert(0, os.path.join(ROOT, "src"))

from asm_parser import parse_program  # noqa: E402
from encoder import assemble, encode, format_bytes  # noqa: E402

SPEC_BYTES = {
    "r7 = 724": bytes([0x63, 0x87, 0x5A, 0x00, 0x00]),
    "r15 = mem[r6 + 4]": bytes([0x3C, 0x8F, 0x18]),
    "mem[r21 + 3] = r17": bytes([0x29, 0x75, 0x44]),
    "r20 = bswap(mem[894])": bytes([0x12, 0xD4, 0x6F, 0x00]),
}
SPEC_PROGRAM = os.path.join(ROOT, "programs", "spec_test.asm")
SUCCESS, FAILURE = 0, 1


def code_of(text):
    """Машинный код единственной команды."""
    return encode(parse_program(text)[0])


class SpecificationTest(unittest.TestCase):
    """Машинный код совпадает с тестами спецификации УВМ."""

    def test_spec_bytes(self):
        """Каждая команда из спецификации."""
        for text, expected in SPEC_BYTES.items():
            with self.subTest(command=text):
                self.assertEqual(code_of(text), expected)

    def test_spec_program(self):
        """programs/spec_test.asm даёт все тестовые байты подряд."""
        with open(SPEC_PROGRAM, encoding="utf-8") as file:
            code = assemble(parse_program(file.read()))
        self.assertEqual(code, b"".join(SPEC_BYTES.values()))

    def test_format(self):
        """Формат вывода как в спецификации."""
        self.assertEqual(format_bytes(code_of("r7 = 724")),
                         "0x63, 0x87, 0x5A, 0x00, 0x00")


class EncodingTest(unittest.TestCase):
    """Размеры команд и крайние значения полей."""

    def test_sizes(self):
        """load — 5 байт, read и write — 3, bswap — 4."""
        sizes = {"r0 = 0": 5, "r0 = mem[r0]": 3, "mem[r0] = r0": 3,
                 "r0 = bswap(mem[0])": 4}
        for text, size in sizes.items():
            with self.subTest(command=text):
                self.assertEqual(len(code_of(text)), size)

    def test_maximum_fields(self):
        """Наибольшие значения полей не задевают соседние поля."""
        self.assertEqual(code_of("r31 = 2097151"),
                         (99 | 31 << 8 | 2097151 << 13).to_bytes(5, "little"))
        self.assertEqual(code_of("mem[r31 + 31] = r31"),
                         (41 | 31 << 8 | 31 << 13 | 31 << 18).to_bytes(
                             3, "little"))
        self.assertEqual(code_of("r31 = bswap(mem[65535])"),
                         (18 | 31 << 8 | 65535 << 13).to_bytes(4, "little"))

    def test_zero_fields(self):
        """Нулевые поля — в машинном коде остаётся только код операции."""
        self.assertEqual(code_of("r0 = 0"), bytes([99, 0, 0, 0, 0]))


class CliTest(unittest.TestCase):
    """Запуск ассемблера: файл, размер, режим тестирования."""

    def run_assembler(self, *args):
        """Запускает ассемблер и возвращает результат процесса."""
        return subprocess.run([sys.executable, ASSEMBLER, *args],
                              capture_output=True, text=True, check=False)

    def test_writes_binary_and_size(self):
        """Двоичный файл записан, размер выведен."""
        with tempfile.TemporaryDirectory() as folder:
            output = os.path.join(folder, "spec.bin")
            result = self.run_assembler("-i", SPEC_PROGRAM, "-o", output)
            with open(output, "rb") as file:
                self.assertEqual(file.read(), b"".join(SPEC_BYTES.values()))
        self.assertEqual(result.returncode, SUCCESS)
        self.assertIn("Binary size: 15 bytes", result.stdout)

    def test_test_mode_prints_bytes(self):
        """В режиме тестирования выводятся байты каждой команды."""
        with tempfile.TemporaryDirectory() as folder:
            result = self.run_assembler("-i", SPEC_PROGRAM, "-o",
                                        os.path.join(folder, "x.bin"), "-t")
        for code in SPEC_BYTES.values():
            self.assertIn(format_bytes(code), result.stdout)

    def test_error_creates_no_file(self):
        """Ошибка в программе — код 1, файл не создаётся."""
        with tempfile.TemporaryDirectory() as folder:
            output = os.path.join(folder, "e.bin")
            result = self.run_assembler(
                "-i", os.path.join(ROOT, "programs", "errors.asm"),
                "-o", output)
            self.assertFalse(os.path.exists(output))
        self.assertEqual(result.returncode, FAILURE)
        self.assertIn("line 3", result.stderr)


if __name__ == "__main__":
    unittest.main()
