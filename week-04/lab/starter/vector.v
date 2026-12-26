// Lab 4, Part A: one lane of the vector unit. Values are signed 8-bit.
//   op 0  ReLU:     y = max(a, 0)
//   op 1  add:      y = a + b, clamped to -128..127
//   op 2  table:    y = table[a], with `a` read as an unsigned index 0..255
//   op 3  max pool: the stream is an image, row by row, `width` pixels wide
//                   (width and height even, width <= 64). Output the maximum of
//                   each 2 x 2 block, in row order. Images follow each other.
// Inputs arrive on cycles where in_valid is high, possibly with gaps. Give one
// out_valid pulse per result, in order. Any fixed delay is fine.
// op and width only change while rst is high. The table is written with lut_we.
module vector_unit(
  input                   clk,
  input                   rst,
  input            [1:0]  op,
  input            [7:0]  width,
  input                   lut_we,
  input            [7:0]  lut_addr,
  input  signed    [7:0]  lut_data,
  input                   in_valid,
  input  signed    [7:0]  a,
  input  signed    [7:0]  b,
  output reg              out_valid,
  output reg signed [7:0] y
);
  // Your code here.
  always @(posedge clk) begin out_valid <= 0; y <= 0; end
endmodule
