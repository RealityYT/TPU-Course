// One cell of the grid. YOUR JOB: Part A.
//
// Every output is a register. The cell holds two weights:
//   spare  - filled by shifting while the grid keeps computing
//   active - used for the multiply
//
// Rules
//   1. When shift is high, spare takes w_in at the clock edge. w_out is spare.
//   2. a, valid and swap move one cell to the right every cycle.
//   3. s_out <= s_in + a_in * weight, all signed.
//   4. When v_in and sw_in are both high, THIS value of a must already use
//      the spare weight, and active takes the spare value for later values.
//   5. rst clears v_out, sw_out and shift state. Data registers may be left alone.
`timescale 1ns/1ps
module pe (
    input  wire               clk, rst,
    input  wire               shift,
    input  wire signed [7:0]  w_in,
    output wire signed [7:0]  w_out,
    input  wire               v_in, sw_in,
    input  wire signed [7:0]  a_in,
    output reg                v_out, sw_out,
    output reg  signed [7:0]  a_out,
    input  wire signed [31:0] s_in,
    output reg  signed [31:0] s_out
);
    reg signed [7:0] spare, active;
    assign w_out = spare;

    always @(posedge clk) begin
        if (rst) begin
            v_out  <= 1'b0;
            sw_out <= 1'b0;
        end
        // TODO
    end
endmodule
