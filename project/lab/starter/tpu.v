// Your TPU: a unified buffer, a weight memory, accumulators, your week 1 grid
// and sequencer, and your week 2 rescale unit, run by instructions from a host.
//
// Host port: while the chip is idle, h_we writes one byte to the unified buffer
// (h_sel = 0) or the weight memory (h_sel = 1). h_rdata shows ub[h_addr].
//
// Instructions: accepted when i_valid is high and busy is low. busy must go high
// on that clock edge and stay high until the work is finished.
//   i_op = 1, MatrixMultiply:  A is i_rows x Kp at ub[i_src], B is Kp x Mp at
//           weight address i_dst. Kp and Mp are i_k and i_m rounded up to S.
//           The i_rows x Mp sums go to the accumulators (starting from zero).
//   i_op = 2, Activate: for each row r < i_rows and column c < i_m, rescale the
//           sum with (i_mult, i_shift), apply ReLU if i_relu, and write it to
//           ub[i_dst + r * i_stride + c]. Other bytes must not change.
// Simulation tip: avoid always @* around a memory; list the addresses instead.
// Memories may answer in the same cycle here. Real block RAM does not.
module tpu #(parameter S = 8) (
    input  wire        clk, rst,
    input  wire        h_we, h_sel,
    input  wire [15:0] h_addr,
    input  wire [7:0]  h_data,
    output wire [7:0]  h_rdata,
    input  wire        i_valid,
    input  wire [2:0]  i_op,
    input  wire [15:0] i_src, i_dst, i_rows, i_k, i_m, i_stride, i_mult,
    input  wire [5:0]  i_shift,
    input  wire        i_relu,
    output wire        busy
);
    // your design
endmodule
