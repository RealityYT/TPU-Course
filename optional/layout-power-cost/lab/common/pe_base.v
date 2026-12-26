// The plain cell: multiply and add between one pair of registers.
module pe(
  input                    clk,
  input                    w_we,
  input  signed      [7:0] w_data,
  input  signed      [7:0] a_in,
  input  signed     [31:0] s_in,
  output reg signed  [7:0] a_out,
  output reg signed [31:0] s_out
);
  reg signed [7:0] weight;
  always @(posedge clk) begin
    if (w_we) weight <= w_data;
    a_out <= a_in;
    s_out <= s_in + a_in * weight;
  end
endmodule
