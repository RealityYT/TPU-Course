`timescale 1ns/1ns
module tb;
  reg signed [7:0] a, b;
  wire signed [15:0] p;
  integer i, wrong;
  reg signed [15:0] want;
  mult8 dut(.a(a), .b(b), .p(p));
  initial begin
    wrong = 0;
    for (i = 0; i < 65536; i = i + 1) begin
      {a, b} = i; #1;
      want = a * b;
      if (p !== want) begin
        if (wrong < 3) $display("      a=%0d b=%0d: got %0d, want %0d", a, b, p, want);
        wrong = wrong + 1;
      end
    end
    $display("WRONG %0d", wrong);
  end
endmodule
