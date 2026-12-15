@echo off
rem Assemble: run.bat -i programs\spec_test.asm -o spec_test.bin -t
python "%~dp0src\assembler.py" %*
