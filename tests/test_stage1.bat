@echo off
rem Stage 1: assembly text -> intermediate representation (fields A, B, C, D)
cd /d "%~dp0.."
echo ===== spec tests in test mode: fields must match the UVM specification
python src\assembler.py -i programs\spec_test.asm -o spec_test.bin -t
echo ===== without test mode
python src\assembler.py -i programs\spec_test.asm -o spec_test.bin
echo ===== error in program
python src\assembler.py -i programs\errors.asm -o errors.bin
echo ===== missing source file
python src\assembler.py -i programs\no_such.asm -o out.bin
echo ===== unit tests
python -m unittest discover -s tests -v
