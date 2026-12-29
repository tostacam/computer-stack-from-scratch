from common import assemble, run_soc_rtl, test_status, compare_uart
from common import SOC_PROGS, HEX_FILES, RESULTS 
from common import RED, GREEN, PINK, CYAN, RESET
from pathlib import Path
import subprocess
import json

def validate_soc():
  tests_total  = 0
  tests_passed = 0

  print("\n" + "-" * 36)
  print("SOC".center(36))
  print("-" * 36)

  # running all tests
  for test in SOC_PROGS.glob("*.s"):
    base = test.stem

    # asm
    assemble(base, SOC_PROGS)

    # soc rtl
    result = run_soc_rtl(base)

    uart_line = next(
      (line for line in result.stdout.splitlines() if line.startswith("UART=")), None
    )
    uart_data = uart_line.removeprefix("UART=") if uart_line else None

    soc_pass = ( 
      result.returncode == 0
      and "TEST=1" in result.stdout.splitlines()
      and uart_data is not None
      and compare_uart(uart_data, SOC_PROGS / f"{base}.expected.json")
    )

    tests_total += 1
    if soc_pass:
      tests_passed += 1

    print(f"{base:<16}      {test_status(soc_pass)}")

  percentage = 100 * tests_passed / tests_total if tests_total else 0
  color = GREEN if tests_passed == tests_total else RED
  print("-" * 36)
  print(f"{color}Summary: {tests_passed}/{tests_total} tests passed ({percentage:.1f}%){RESET}")
  print("-" * 36 + "\n")

def main():
  validate_soc()

if __name__ == "__main__":
  main()
