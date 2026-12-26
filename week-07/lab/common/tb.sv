// Streams random pictures through depthwise and checks every sum and its delay.
`timescale 1ns/1ns
module tb;
  parameter W = 16, H = 8, GAPS = 0, PICTURES = 6;
  logic clk = 0, rst = 1, in_valid = 0, out_valid;
  logic signed [7:0] pixel = 0;
  logic [71:0] coef = 0;
  logic signed [31:0] sum;
  always #5 clk = ~clk;
  depthwise #(.W(W), .H(H)) dut (.*);

  integer pic [0:H*W-1];
  integer want [0:H*W*PICTURES-1], due [0:H*W*PICTURES-1];
  integer now = 0, head = 0, tail = 0, wrong = 0, late = 0, extra = 0;
  integer p, r, c, i, j, s, q;

  always @(posedge clk) begin
    now = now + 1;
    #2;                                        // outputs have settled
    if (out_valid === 1'b1) begin
      if (head == tail) extra = extra + 1;
      else begin
        if (sum !== want[head]) wrong = wrong + 1;
        if (now > due[head]) late = late + 1;
        head = head + 1;
      end
    end else if (out_valid !== 1'b0 && now > 3) extra = extra + 1;
  end

  initial begin
    repeat (3) @(posedge clk);
    #1 rst = 0;
    for (p = 0; p < PICTURES; p = p + 1) begin
      if (p == 0) coef = {9{8'h80}};           // the largest possible sums
      else coef = {$urandom, $urandom, $urandom};
      for (r = 0; r < H; r = r + 1)
        for (c = 0; c < W; c = c + 1) begin
          while (GAPS && $urandom % 3 == 0) begin in_valid = 0; pixel = $urandom; @(posedge clk); #1; end
          pixel = p == 0 ? -128 : $urandom;
          pic[r*W + c] = pixel;
          in_valid = 1;
          if (r >= 2 && c >= 2) begin
            s = 0;
            for (i = 0; i < 3; i = i + 1)
              for (j = 0; j < 3; j = j + 1) begin
                q = $signed(coef[8*(3*i + j) +: 8]);
                s = s + q * pic[(r-2+i)*W + c-2+j];
              end
            want[tail] = s; due[tail] = now + 4; tail = tail + 1;
          end
          @(posedge clk); #1;
        end
      in_valid = 0;
      repeat (6) @(posedge clk);               // the filter may change now
      #1;
    end
    $display("WRONG %0d LATE %0d EXTRA %0d MISSING %0d TOTAL %0d", wrong, late, extra, tail - head, tail);
    $finish;
  end
endmodule
