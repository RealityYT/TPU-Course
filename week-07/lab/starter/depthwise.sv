// Lab 7, Part B: a depthwise 3 x 3 filter that keeps up with one pixel a cycle.
//
// Pixels of a W-wide picture arrive in row order, one per cycle while in_valid
// is high. Once three rows are under the filter, one sum leaves per pixel:
//
//   out(r, c) = sum over i, j in 0..2 of  coef[3*i + j] * pixel(r - 2 + i, c - 2 + j)
//
// for r >= 2 and c >= 2. So an H x W picture gives (H-2) x (W-2) sums, in order.
// Each sum must leave within 4 cycles of the pixel that completes it. Pictures
// follow each other without a reset, and a new one starts right after H rows.
//
// You may store at most two rows of pixels, plus the nine under the filter.
// coef[n] is bits [8*n +: 8], signed, and does not change during a picture.
module depthwise #(parameter int W = 16, parameter int H = 8) (
  input  logic               clk, rst,
  input  logic               in_valid,
  input  logic signed  [7:0] pixel,
  input  logic        [71:0] coef,
  output logic               out_valid,
  output logic signed [31:0] sum
);
  // Your code here.
  always_ff @(posedge clk) begin
    out_valid <= 1'b0;
    sum       <= '0;
  end
endmodule
