// Lab 3, Part B: a double accumulator. One half collects sums while the other is
// read out, then they trade places.
//  - add_valid adds add_value into entry add_idx of the half now collecting.
//    Adds can arrive every cycle, to the same entry too.
//  - swap trades the halves. An add in the same cycle as swap belongs to the new job.
//  - drain_valid reads entry drain_idx of the other half: drain_data holds it on
//    the next cycle, and the entry is cleared to zero.
//  - Draining starts no sooner than 2 cycles after a swap, and ends at least
//    2 cycles before the next one.
// Store the sums in two ram1r1w blocks; do not declare your own memory arrays.
module accum #(parameter AW = 3)(
  input                     clk,
  input                     rst,
  input                     add_valid,
  input          [AW-1:0]   add_idx,
  input  signed  [31:0]     add_value,
  input                     swap,
  input                     drain_valid,
  input          [AW-1:0]   drain_idx,
  output signed  [31:0]     drain_data
);
  // Your code here.
  assign drain_data = 0;
endmodule
