// Plays the host: loads memory, issues the instructions in prog.txt, prints the outputs.
`timescale 1ns/1ps
module tb;
    reg clk = 0, rst = 1;
    always #5 clk = ~clk;
    reg h_we = 0, h_sel = 0, i_valid = 0, i_relu = 0;
    reg [15:0] h_addr = 0, i_src = 0, i_dst = 0, i_rows = 0, i_k = 0, i_m = 0, i_stride = 0, i_mult = 0;
    reg [7:0]  h_data = 0;
    reg [2:0]  i_op = 0;
    reg [5:0]  i_shift = 0;
    wire [7:0] h_rdata;
    wire       busy;
    tpu #(.S(8)) dut (.clk(clk), .rst(rst), .h_we(h_we), .h_sel(h_sel), .h_addr(h_addr), .h_data(h_data),
        .h_rdata(h_rdata), .i_valid(i_valid), .i_op(i_op), .i_src(i_src), .i_dst(i_dst), .i_rows(i_rows),
        .i_k(i_k), .i_m(i_m), .i_stride(i_stride), .i_mult(i_mult), .i_shift(i_shift), .i_relu(i_relu), .busy(busy));
    integer f, code, kind, a0, a1, a2, a3, a4, a5, a6, a7, a8, cycles = 0, waited;
    initial begin
        repeat (3) @(negedge clk);
        rst = 0;
        f = $fopen("prog.txt", "r");
        while ($fscanf(f, "%d %d %d %d %d %d %d %d %d %d", kind, a0, a1, a2, a3, a4, a5, a6, a7, a8) == 10) begin
            if (kind == 0) begin                     // write: sel addr byte
                h_we = 1; h_sel = a0; h_addr = a1; h_data = a2;
                @(negedge clk); h_we = 0;
            end else if (kind == 1) begin            // instruction
                i_op = a0; i_src = a1; i_dst = a2; i_rows = a3; i_k = a4; i_m = a5; i_stride = a6;
                i_mult = a7; i_shift = a8 % 64; i_relu = a8 / 64; i_valid = 1;
                @(negedge clk); i_valid = 0;
                waited = 0;
                while (busy !== 1'b0) begin
                    @(negedge clk); cycles = cycles + 1; waited = waited + 1;
                    if (waited > 200000) begin $display("TIMEOUT"); $finish(0); end
                end
            end else begin                           // read: addr
                h_addr = a0; #1;
                $display("R %0d", h_rdata);
                @(negedge clk);
            end
        end
        $display("CYCLES %0d", cycles);
        $finish(0);
    end
endmodule
