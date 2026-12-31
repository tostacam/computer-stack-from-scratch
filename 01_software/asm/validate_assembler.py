import argparse
import subprocess
import sys

def run_gnu_assembler(filename, gnu_prefix):
  subprocess.run([
    "riscv64-unknown-elf-as",
    "-march=rv32i",
    filename,
    "-o",
    f"{gnu_prefix}.o"
  ], check = True)

  subprocess.run([
    "riscv64-unknown-elf-ld",
    "-m", "elf32lriscv",
    "--no-relax",
    "-Ttext=0",
    "-e", "_start",
    "-o",
    f"{gnu_prefix}.elf",
    f"{gnu_prefix}.o"
  ], check=True)

  result = subprocess.run([
    "riscv64-unknown-elf-objdump",
    "-d",
    f"{gnu_prefix}.elf"
  ], capture_output = True, text = True, check = True)

  with open(f"{gnu_prefix}.hex", "w") as file:
    for line in result.stdout.splitlines():
      parts = line.split()
      # 0: 003100b3 add x1,x2,x3
      if len(parts) >= 2 and parts[0].endswith(":") and parts[0][:-1].isalnum():
        file.write(parts[1] + "\n")

def run_own_assembler(filename, own_prefix, debug=False):
  subprocess.run([
    "python3",
    "assembler.py",
    f"DEBUG={int(debug)}",
    filename,
    f"{own_prefix}.hex"
  ], check = True)

def compare_files(file1, file2):
  with open(f"{file1}.hex") as f:
    expected = f.readlines()

  with open(f"{file2}.hex") as f:
    actual = f.readlines()

  if expected == actual:
    print("PASS")
    return
  else:
    print("FAIL")

  for i, (e, a) in enumerate(zip(expected, actual), start = 1):
    if e != a:
      print(f"line {i}")
      print(f" GNU : {e.strip()}")
      print(f" OWN : {a.strip()}")
      return

  if len(expected) != len(actual):
    print("FAIL: files have different lengths")

def main():
  parser = argparse.ArgumentParser()
  parser.add_argument("source")
  parser.add_argument("--debug", action="store_true")
  args = parser.parse_args()

  own_prefix = "tests/assembler_file_own"
  if args.debug:
    run_own_assembler(args.source, own_prefix, debug=True)
    return

  gnu_prefix = "tests/assembler_file_gnu"
  run_gnu_assembler(args.source, gnu_prefix)
  run_own_assembler(args.source, own_prefix)
  compare_files(gnu_prefix, own_prefix)

if __name__ == "__main__":
  main()
