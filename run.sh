#!/bin/sh
# Assemble: ./run.sh -i programs/spec_test.asm -o spec_test.bin -t
python3 "$(dirname "$0")/src/assembler.py" "$@"
