`include "mem_params.svh"
`include "soc_memory_map.svh"

module soc(
  input  logic clk,
  input  logic reset,
  output logic state,
  output logic [1:0] trap,
  input  logic [7:0] gpio_in,
  output logic [7:0] gpio_out,
  output logic [7:0] gpio_out_enable,
  input  logic uart_rx,
  output logic uart_tx,

  // debug signals
  output logic [63:0] debug_pc,
  output logic [31:0] debug_instruction,
  output logic [63:0] debug_rf [31:0],
  output logic  [7:0] debug_ram [`RAM_SIZE-1:0],
  output logic [63:0] debug_imm,
  output logic [63:0] debug_jmp_addr
);

// CPU <-> Instruction Bus
logic [63:0] instruction_address;
logic [31:0] instruction_data;

// CPU <-> Data Bus
logic [63:0] data_address;
logic [63:0] data_write;
logic [63:0] data_read;
logic        mem_read;
logic        mem_write;

// Device selects
logic ram_select;
logic gpio_select;
logic uart_select;

// Device read data
logic [63:0] ram_read_data;
logic [63:0] gpio_read_data;
logic [63:0] uart_read_data;

// CPU
cpu u_cpu(
  .clk(clk),
  .reset(reset),
  .state(state),
  .trap(trap),
  // instruction bus
  .instruction_address(instruction_address),
  .instruction_data(instruction_data),
  // data bus
  .data_address(data_address),
  .data_write(data_write),
  .data_read(data_read),
  .dt_mem_read(mem_read),
  .dt_mem_write(mem_write)
);

// ROM
rom u_rom(
  .address(instruction_address),
  .instruction(instruction_data)  
);

// RAM
ram u_ram(
  .clk(clk),
  .word_size(u_cpu.word_size),
  .wr_enable(mem_write && ram_select),
  .rd_enable(mem_read && ram_select),
  .address(data_address - `RAM_BASE_ADDR),
  .wr_data(data_write),
  .rd_data(ram_read_data)
);

// GPIO
logic [63:0] gpio_address_offset;
assign gpio_address_offset = data_address - `GPIO_BASE_ADDR;
assign gpio_read_data[63:32] = '0;

gpio u_gpio(
  .clk(clk),
  .reset(reset),
  .gpio_select(gpio_select),
  .wr_enable(mem_write && gpio_select),
  .address_offset(gpio_address_offset[3:0]),
  .wr_data(data_write[31:0]),
  .rd_data(gpio_read_data[31:0]),
  .gpio_in(gpio_in),
  .gpio_out(gpio_out),
  .gpio_out_enable(gpio_out_enable)
);

// UART
uart u_uart(
  .clk(clk),
  .reset(reset),
  .wr_enable(mem_write && uart_select),
  .address(data_address),
  .wr_data(data_write),
  .rd_data(uart_read_data),
  .tx(uart_tx)
);

// address decoder
soc_address_decoder u_soc_address_decoder(
  .address(data_address),
  .ram_select(ram_select),
  .gpio_select(gpio_select),
  .uart_select(uart_select)
);

// read_data mux
always_comb begin
  unique case (1'b1)
    ram_select: 
      data_read = ram_read_data;
    gpio_select:
      data_read = gpio_read_data;
    uart_select:
      data_read = uart_read_data;
    default:
      data_read = 64'h00000000;
  endcase 
end 

//debug signals
assign debug_pc = u_cpu.pc;
assign debug_instruction = u_cpu.instruction;
assign debug_rf = u_cpu.u_rf.registers;
assign debug_ram = u_ram.memory;
assign debug_imm = u_cpu.u_imm_gen.immediate;
assign debug_jmp_addr = u_cpu.u_pc.jump_address;

endmodule 
