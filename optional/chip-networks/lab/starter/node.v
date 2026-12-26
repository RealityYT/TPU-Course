// The networks of chips lab, Part A: one of four chips in a ring. Each holds a vector of L words.
// After the exchange, every chip must hold the element-wise sum of all four.
//
// Before start, the vector is written with load_we. All four chips see start in
// the same cycle. tx goes to the next chip (id+1) and arrives at its rx a fixed
// number of cycles later. One word per cycle on each link, no back-pressure.
// Raise done, and keep it high until the next start, when the sum is in place.
// The testbench then reads it back through rd_addr / rd_data (same cycle).
module node #(parameter L = 64)(
  input             clk,
  input             rst,
  input       [1:0] id,
  input             load_we,
  input      [15:0] load_addr,
  input      [31:0] load_data,
  input             start,
  output reg        done,
  input      [15:0] rd_addr,
  output     [31:0] rd_data,
  output reg        tx_valid,
  output reg [31:0] tx_data,
  input             rx_valid,
  input      [31:0] rx_data
);
  reg [31:0] mem [0:L-1];
  assign rd_data = mem[rd_addr];
  // Your code here.
  always @(posedge clk) begin done <= 0; tx_valid <= 0; tx_data <= 0; end
endmodule
