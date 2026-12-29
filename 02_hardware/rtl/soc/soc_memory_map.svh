//00_specs/soc_arch/soc_spec.md

`ifndef SOC_MEMORY_MAP
`define SOC_MEMORY_MAP

`define ROM_BASE_ADDR   64'h00000000
`define RAM_BASE_ADDR   64'h00010000
`define RAM_END_ADDR    64'h00020000
`define GPIO_BASE_ADDR  64'h20000000
`define UART_BASE_ADDR  64'h20000010

// test device
`define TEST_BASE_ADDR  64'h00020000
`define TEST_END_ADDR   64'h00021000

`endif
