// Writes weights, starts multiplies, and changes the inputs right after start.
`timescale 1ns/1ns
module tb;
  parameter ROWS = 16, LOADS = 40, RUNS = 25;
  logic clk = 0, rst = 1, wr_en = 0, start = 0, done;
  logic [$clog2(ROWS)-1:0] wr_row = 0;
  logic signed [7:0] wr_data = 0;
  logic [8*ROWS-1:0] x = 0;
  logic signed [31:0] sum;
  always #5 clk = ~clk;
  cim_macro #(.ROWS(ROWS)) dut (.*);
  integer w [0:ROWS-1];
  integer l, n, r, v, want, cycles, wrong = 0, late = 0;
  initial begin
    repeat (3) @(posedge clk);
    #1 rst = 0;
    for (l = 0; l < LOADS; l = l + 1) begin
      for (r = 0; r < ROWS; r = r + 1) begin
        wr_en = 1; wr_row = r; wr_data = l < 2 ? -128 : $urandom; w[r] = wr_data;
        @(posedge clk); #1;
      end
      wr_en = 0;
      for (n = 0; n < RUNS; n = n + 1) begin
        want = 0;
        for (r = 0; r < ROWS; r = r + 1) begin
          x[8*r +: 8] = n == 0 ? 8'h80 : n == 1 ? 8'h7f : $urandom;
          v = $signed(x[8*r +: 8]);
          want = want + v * w[r];
        end
        start = 1; @(posedge clk); #1 start = 0;
        for (r = 0; r < ROWS; r = r + 1) x[8*r +: 8] = $urandom;
        cycles = 0;
        while (done !== 1'b1 && cycles < 40) begin @(posedge clk); #1 cycles = cycles + 1; end
        if (done !== 1'b1 || sum !== want) wrong = wrong + 1;
        if (cycles > 10) late = late + 1;
      end
    end
    $display("WRONG %0d LATE %0d TOTAL %0d", wrong, late, LOADS * RUNS);
    $finish;
  end
endmodule
