// Self-checking test: random inputs, compared with a reference two cycles later.
`timescale 1ns/1ps
module lane_tb;
    reg clk = 0, rst_n = 0, valid = 0, active = 0;
    reg [2:0] op = 0;
    reg [31:0] a = 0, b = 0;
    wire [31:0] y;
    wire we;
    lane dut (.clk(clk), .rst_n(rst_n), .valid(valid), .active(active),
              .op(op), .a(a), .b(b), .y(y), .we(we));
    always #5 clk = ~clk;

    function [31:0] ref_op(input [2:0] o, input [31:0] x, input [31:0] z);
        integer i;
        reg signed [31:0] sx, sz;
        begin
            sx = $signed(x[7:0]);
            sz = $signed(z[7:0]);
            case (o)
                3'd0: ref_op = x + z;
                3'd1: ref_op = x - z;
                3'd2: ref_op = x & z;
                3'd3: ref_op = x | z;
                3'd4: ref_op = x ^ z;
                3'd5: ref_op = ($signed(x) < $signed(z)) ? 1 : 0;
                3'd6: ref_op = sx * sz;
                default: begin
                    ref_op = x;
                    for (i = 0; i < z[4:0]; i = i + 1) ref_op = ref_op * 2;
                end
            endcase
        end
    endfunction

    // Expected results travel through the same two-cycle delay as the lane.
    reg [31:0] e1 = 0, e2 = 0;
    reg w1 = 0, w2 = 0;
    integer n, errors = 0, writes = 0;
    initial begin
        repeat (3) @(negedge clk);
        rst_n = 1;
        for (n = 0; n < 10002; n = n + 1) begin
            @(negedge clk);
            if (we !== w2 || (w2 && y !== e2)) begin
                errors = errors + 1;
                if (errors <= 5) $display("n=%0d we=%b exp=%b y=%h exp=%h", n, we, w2, y, e2);
            end
            if (we) writes = writes + 1;
            e2 = e1; w2 = w1;
            valid  = (n < 10000) && ($random % 8 != 0);
            active = $random;
            op     = $random;
            a      = $random;
            b      = $random;
            e1 = ref_op(op, a, b);
            w1 = valid & active;
        end
        if (errors == 0) $display("PASS: %0d writes checked", writes);
        else             $display("FAIL: %0d errors", errors);
        $finish;
    end
endmodule
