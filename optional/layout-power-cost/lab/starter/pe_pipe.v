// The layout, power and cost lab: cut the longest path with a register. Edit this cell, not the grid.
// It starts as a copy of common/pe_base.v. The sums may come out later than
// before, by the same number of cycles in every column.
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
