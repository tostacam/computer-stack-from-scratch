module soc_test_device(
  input  logic clk,
  input  logic reset,
  input  logic wr_enable,
  input  logic [31:0] wr_data,
  output logic [1:0] status
);

always_ff @(posedge clk) begin
  if (reset)
    status <= 2'b00;
  else if (wr_enable)
    status <= wr_data[1:0];
end 

endmodule
