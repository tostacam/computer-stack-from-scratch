`include "soc_memory_map.svh"

module soc_address_decoder (
  input logic [63:0] address,
  output logic ram_select,
  output logic gpio_select,
  output logic uart_select
);
  always_comb begin
    ram_select = 0;
    gpio_select = 0;
    uart_select = 0;

    if (address >= `RAM_BASE_ADDR && address < `RAM_END_ADDR)
      ram_select = 1;
    else if (address >= `GPIO_BASE_ADDR && address < `GPIO_BASE_ADDR + 16)
      gpio_select = 1;
    else if (address >= `UART_BASE_ADDR && address < `UART_BASE_ADDR + 16)
      uart_select = 1;
  end
endmodule
