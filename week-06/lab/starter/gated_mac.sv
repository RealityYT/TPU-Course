// Lab 6, Part A: a multiply-accumulate unit that does not wake its multiplier for zeros.
// Every cycle with valid high adds a * w to acc. clr (with valid) starts a new sum.
// acc shows the sum including an input one or more cycles after it was given
// (any fixed delay up to 4).
//
// The multiplier must be fed from two registers called mul_a and mul_w. When a
// or w is zero, BOTH registers keep their old values, so nothing inside the
// multiplier switches. The sum must still be right.
module gated_mac(
  input  logic              clk,
  input  logic              rst,
  input  logic              valid,
  input  logic              clr,
  input  logic signed [7:0] a,
  input  logic signed [7:0] w,
  output logic signed [31:0] acc
);
  logic signed [7:0] mul_a, mul_w;
  logic signed [15:0] product;
  assign product = mul_a * mul_w;
  // Your code here.
  always_ff @(posedge clk) acc <= 0;
endmodule
