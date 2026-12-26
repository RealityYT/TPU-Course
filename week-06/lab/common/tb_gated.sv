`timescale 1ns/1ns
module tb;
  parameter ZERO = 50, CYCLES = 20000;
  reg clk = 0, rst = 1, valid = 0, clr = 0;
  reg signed [7:0] a = 0, w = 0;
  wire signed [31:0] acc;
  always #5 clk = ~clk;
  gated_mac dut(.clk(clk), .rst(rst), .valid(valid), .clr(clr), .a(a), .w(w), .acc(acc));

  reg signed [31:0] sum, history [0:7];
  integer t, i, wrong, moved, useful, toggles;
  integer match [0:4];
  reg [15:0] prev, curr, flipped;

  initial begin
    for (i = 0; i <= 4; i = i + 1) match[i] = 1;
    repeat (3) @(posedge clk);
    #1 rst = 0;
    sum = 0; moved = 0; useful = 0; toggles = 0;
    for (i = 0; i < 8; i = i + 1) history[i] = 0;
    for (t = 0; t < CYCLES; t = t + 1) begin
      valid = t == 0 || $urandom % 8 != 0;
      clr = t == 0 || $urandom % 40 == 0;
      a = ($urandom % 100) < ZERO ? 0 : $urandom;
      w = ($urandom % 100) < ZERO / 2 ? 0 : $urandom;
      if (valid) sum = (clr ? 0 : sum) + a * w;
      prev = {dut.mul_a, dut.mul_w};
      @(posedge clk); #1;
      // If an input is zero, the multiplier's inputs must not have changed.
      if ((a == 0 || w == 0 || !valid) && {dut.mul_a, dut.mul_w} !== prev && t > 8) moved = moved + 1;
      if (valid && a != 0 && w != 0) useful = useful + 1;
      curr = {dut.mul_a, dut.mul_w};
      flipped = curr ^ prev;
      for (i = 0; i < 16; i = i + 1)
        if (flipped[i] === 1'b1) toggles = toggles + 1;
      // acc after this edge should equal the sum as of `delay` cycles ago.
      for (i = 7; i > 0; i = i - 1) history[i] = history[i-1];
      history[0] = sum;
      for (i = 0; i <= 4; i = i + 1)
        if (t > 8 && acc !== history[i]) match[i] = 0;
    end
    wrong = !(match[0] || match[1] || match[2] || match[3] || match[4]);
    $display("WRONG %0d MOVED %0d TOGGLES %0d USEFUL %0d", wrong, moved, toggles, useful);
    $finish;
  end
endmodule
