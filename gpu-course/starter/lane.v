`timescale 1ns/1ps
// One GPU lane: a 32-bit ALU with an int8 multiply and an active bit.
// All lanes in a warp receive the same op; only active lanes write a result.
module lane (
    input  wire        clk,
    input  wire        rst_n,
    input  wire        valid,    // an instruction issues this cycle
    input  wire        active,   // this lane's bit of the warp's mask
    input  wire [2:0]  op,
    input  wire [31:0] a,
    input  wire [31:0] b,
    output reg  [31:0] y,
    output reg         we        // write y back to the register file
);
    localparam ADD = 3'd0, SUB = 3'd1, AND_ = 3'd2, OR_ = 3'd3,
               XOR_ = 3'd4, SLT = 3'd5, MUL8 = 3'd6, SHL = 3'd7;

    // Register the inputs, so timing is measured from flip-flop to flip-flop.
    reg        v_q, act_q;
    reg [2:0]  op_q;
    reg [31:0] a_q, b_q;
    always @(posedge clk) begin
        if (!rst_n) begin
            v_q   <= 1'b0;
            act_q <= 1'b0;
        end else begin
            v_q   <= valid;
            act_q <= active;
        end
        op_q <= op;
        a_q  <= a;
        b_q  <= b;
    end

    wire signed [7:0]  a8 = a_q[7:0];
    wire signed [7:0]  b8 = b_q[7:0];
    wire signed [15:0] p8 = a8 * b8;

    reg [31:0] r;
    always @* begin
        case (op_q)
            ADD:     r = a_q + b_q;
            SUB:     r = a_q - b_q;
            AND_:    r = a_q & b_q;
            OR_:     r = a_q | b_q;
            XOR_:    r = a_q ^ b_q;
            SLT:     r = {31'd0, $signed(a_q) < $signed(b_q)};
            MUL8:    r = {{16{p8[15]}}, p8};
            SHL:     r = a_q << b_q[4:0];
            default: r = 32'd0;
        endcase
    end

    always @(posedge clk) begin
        if (!rst_n) we <= 1'b0;
        else        we <= v_q & act_q;
        if (v_q & act_q) y <= r;
    end
endmodule
