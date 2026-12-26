// Sends random compressed vectors to sparse_dot and counts cycles.
`timescale 1ns/1ns
module tb;
  parameter DENSITY = 30, RUNS = 3000;
  logic clk = 0, rst = 1, start = 0, done;
  logic [15:0] mask_a = 0, mask_w = 0;
  logic [127:0] vals_a = 0, vals_w = 0;
  logic signed [31:0] sum;
  always #5 clk = ~clk;
  sparse_dot dut (.*);

  integer r, i, na, nw, pairs, cycles, want, da, dw;
  integer wrong = 0, late = 0, total = 0, useful = 0;
  initial begin
    repeat (3) @(posedge clk);
    #1 rst = 0;
    for (r = 0; r < RUNS; r = r + 1) begin
      mask_a = 0; mask_w = 0; na = 0; nw = 0; pairs = 0; want = 0;
      for (i = 0; i < 16; i = i + 1) begin
        vals_a[8*i +: 8] = $urandom; vals_w[8*i +: 8] = $urandom;   // unused slots hold junk
      end
      for (i = 0; i < 16; i = i + 1) begin
        da = 0; dw = 0;
        if (($urandom % 100) < DENSITY) begin
          da = ($urandom % 2) ? 1 + ($urandom % 127) : -1 - ($urandom % 128);
          mask_a[i] = 1; vals_a[8*na +: 8] = da; na = na + 1;
        end
        if (($urandom % 100) < DENSITY) begin
          dw = ($urandom % 2) ? 1 + ($urandom % 127) : -1 - ($urandom % 128);
          mask_w[i] = 1; vals_w[8*nw +: 8] = dw; nw = nw + 1;
        end
        want = want + da * dw;
        if (da != 0 && dw != 0) pairs = pairs + 1;
      end
      start = 1; @(posedge clk); #1 start = 0;
      mask_a = $urandom; mask_w = $urandom;                          // inputs are gone now
      for (i = 0; i < 16; i = i + 1) begin vals_a[8*i +: 8] = $urandom; vals_w[8*i +: 8] = $urandom; end
      cycles = 0;
      while (done !== 1'b1 && cycles < 40) begin @(posedge clk); #1 cycles = cycles + 1; end
      if (done !== 1'b1 || sum !== want) wrong = wrong + 1;
      if (cycles > pairs + 2) late = late + 1;
      total = total + cycles; useful = useful + pairs;
      repeat ($urandom % 3) @(posedge clk);
      #1;
    end
    $display("WRONG %0d LATE %0d CYCLES %0d USEFUL %0d RUNS %0d", wrong, late, total, useful, RUNS);
    $finish;
  end
endmodule
