TEST_FILE = tests/pseudo_instr.s

test_assembler:
	python3 validate_assembler.py $(TEST_FILE)

objdump:
	riscv64-unknown-elf-objdump -dr tests/assembler_file_gnu.o

clean:
	rm -f tests/*.o tests/*.hex
