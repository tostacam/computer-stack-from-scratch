#include <verilated.h>
#include "Vsoc.h"
#include <iostream>
#include <vector>

#define MAX_CYCLES 100'000

enum TestStatus {
  RUNNING = 0,
  PASS    = 1,
  FAIL    = 2,
  TIMEOUT = 4
};

struct SOC_result {
  TestStatus           test_status;
  std::vector<uint8_t> uart;
};

void tick(Vsoc *soc);
void reset(Vsoc *soc); 
SOC_result SOC_run(Vsoc *soc);
void print_results(const SOC_result& result);

int main(int argc, char *argv[]) {
  Verilated::commandArgs(argc, argv);

  Vsoc soc;
  reset(&soc);

  SOC_result result = SOC_run(&soc);

  print_results(result);

  return result.test_status == PASS ? EXIT_SUCCESS : EXIT_FAILURE;
}

void tick(Vsoc *soc) {
  soc->clk = 0;
  soc->eval();

  soc->clk = 1;
  soc->eval();
}

void reset(Vsoc *soc) {
  soc->reset = 1;
  tick(soc);
  tick(soc);
  soc->reset = 0;
}

SOC_result SOC_run(Vsoc *soc) {
  const int CLKS_PER_BIT = 100'000'000 / 115'200;

  SOC_result result{};

  bool    receiving   = false;
  int     uart_cycles = 0;
  uint8_t uart_data   = 0;
  int     bit_index   = 0;

  for (int cycles = 0; cycles < MAX_CYCLES;++cycles) {
    tick(soc);

    if (!receiving) {
      if (soc->uart_tx == 0) {
        receiving   = true;
        uart_cycles = 0;
        uart_data   = 0;
        bit_index   = 0;
      }
    } else {
      ++uart_cycles;

      if (uart_cycles == CLKS_PER_BIT + CLKS_PER_BIT/2) {
        uart_data |= uint8_t(soc->uart_tx << bit_index);
        ++bit_index; 
      } 
      else if (bit_index > 0 && bit_index < 8 && uart_cycles == (bit_index + 1) * CLKS_PER_BIT + CLKS_PER_BIT/2) {
        uart_data |= uint8_t(soc->uart_tx << bit_index);
        ++bit_index;
      }
      else if (bit_index == 8 && uart_cycles == 9 * CLKS_PER_BIT + CLKS_PER_BIT/2) {
        if (soc->uart_tx == 1) 
          result.uart.push_back(uart_data);
        receiving = false;
      }
    }

    if (soc->test_status == PASS || soc->test_status == FAIL) {
      result.test_status = static_cast<TestStatus>(soc->test_status);
      return result;
    }
  }

  result.test_status = TIMEOUT;
  return result;
}

void print_results(const SOC_result& result) {
  std::cout << "TEST=" << result.test_status << '\n';

  std::cout << "UART=";
  for (auto c : result.uart) {
    std::cout << static_cast<char>(c);
  }
  std::cout <<'\n';
}
