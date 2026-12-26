// The arithmetic circuits lab, Part B: two products that share one operand, from ONE hardware multiplier.
//   p0 = a * b0     p1 = a * b1
// Use exactly one * operator. The FPGA's DSP48E1 multiplier takes 25 x 18 bits.
module dual_mult(
  input  signed  [7:0] a,
  input  signed  [7:0] b0,
  input  signed  [7:0] b1,
  output signed [15:0] p0,
  output signed [15:0] p1
);
  // Your code here.
  assign p0 = 0;
  assign p1 = 0;
endmodule
