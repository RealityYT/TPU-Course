// The sparsity lab, Part A: a multiply-accumulate unit that does not wake its multiplier for zeros.
// Every cycle with valid high adds a * w to acc. clr (with valid) starts a new sum.
// acc shows the sum including an input one or more cycles after it was given
// (any fixed delay up to 4).
//
// The multiplier must be fed from two registers called mul_a and mul_w. When a
// or w is zero, BOTH registers keep their old values, so nothing inside the
// multiplier switches. The sum must still be right.
module gated_mac(
  input                    clk,
  input                    rst,
  input                    valid,
  input                    clr,
  input  signed      [7:0] a,
  input  signed      [7:0] w,
  output reg signed [31:0] acc
);
  reg signed [7:0] mul_a, mul_w;
  wire signed [15:0] product = mul_a * mul_w;
  // Your code here.
  always @(posedge clk) acc <= 0;
endmodule
