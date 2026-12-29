module soc_test_device(
  input logic clk,
  input logic reset,

  input logic wr_enable,
  input logic [3:0] address_offset,
  input logic [31:0] wr_data,
  input logic [31:0] rd_data,

  output logic [31:0] test_status,
  output logic [31:0] test_code,
  output logic [31:0] test_actual,
  output logic [31:0] test_expected
);

localparam logic [3:0] STATUS_OFFSET    = 4'h0;
localparam logic [3:0] CODE_OFFSET      = 4'h4;
localparam logic [3:0] ACTUAL_OFFSET    = 4'h8;
localparam logic [3:0] EXPECTED_OFFSET  = 4'hC;



endmodule
