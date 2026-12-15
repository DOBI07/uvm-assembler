@echo off
rem Stage 2: intermediate representation -> machine code in a binary file
cd /d "%~dp0.."
echo ===== spec tests in test mode: bytes must match the UVM specification
python src\assembler.py -i programs\spec_test.asm -o spec_test.bin -t
echo ===== without test mode: only the binary file size
python src\assembler.py -i programs\spec_test.asm -o spec_test.bin
echo ===== error in program: no binary file is written
python src\assembler.py -i programs\errors.asm -o errors.bin
echo ===== unit tests
python -m unittest discover -s tests -v
