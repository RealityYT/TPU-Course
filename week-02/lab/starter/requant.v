// Lab 2, Part A: turn a 32-bit sum back into 8 bits.
//   y = round(x * m / 2^shift), halves rounding up, then clamped to -128..127
// shift is between 1 and 47. Register the output.
module requant(
  input                    clk,
  input  signed     [31:0] x,
  input             [15:0] m,      // 16384..32767, always positive
  input              [5:0] shift,
  output reg signed  [7:0] y
);
  // Your code here.
  always @(posedge clk) y <= 0;
endmodule
