// Lab 8, Part C: digital compute in memory, one column group of it.
//
// The memory holds ROWS signed 8-bit weights. A multiply takes one signed 8-bit
// input per row and returns sum(x[r] * weight[r]). There is NO multiplier: the
// inputs go in one bit per cycle, each weight is ANDed with its input bit, an
// adder tree adds the ROWS results, and you shift and add over the 8 bits.
//
// Think about the last bit: in two's complement the top bit counts as -128.
//
//   wr_en writes wr_data to weight wr_row at the clock edge.
//   start: x is valid in this cycle only. x[r] is bits [8*r +: 8].
//   done:  high for one cycle when sum is right, at most 10 cycles after start.
module cim_macro #(parameter int ROWS = 16) (
  input  logic                    clk, rst,
  input  logic                    wr_en,
  input  logic [$clog2(ROWS)-1:0] wr_row,
  input  logic signed [7:0]       wr_data,
  input  logic                    start,
  input  logic [8*ROWS-1:0]       x,
  output logic                    done,
  output logic signed [31:0]      sum
);
  // Your code here. The checker looks for the * operator and rejects it.
  always_ff @(posedge clk) begin
    done <= 1'b0;
    sum  <= '0;
  end
endmodule
