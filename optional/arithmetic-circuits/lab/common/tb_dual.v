// Every value of a with every value of b0, against a set of b1 values that
// includes all the extremes; then the same with b0 and b1 swapped.
`timescale 1ns/1ns
module tb;
  reg signed [7:0] a, b0, b1;
  wire signed [15:0] p0, p1;
  integer i, j, k, wrong, edge_value [0:7];
  reg signed [15:0] w0, w1;
  dual_mult dut(.a(a), .b0(b0), .b1(b1), .p0(p0), .p1(p1));
  task check;
    begin
      #1;
      w0 = a * b0; w1 = a * b1;
      if (p0 !== w0 || p1 !== w1) begin
        if (wrong < 3) $display("      a=%0d b0=%0d b1=%0d: got %0d %0d, want %0d %0d",
                                a, b0, b1, p0, p1, w0, w1);
        wrong = wrong + 1;
      end
    end
  endtask
  initial begin
    edge_value[0] = -128; edge_value[1] = -127; edge_value[2] = -2; edge_value[3] = -1;
    edge_value[4] = 0;    edge_value[5] = 1;    edge_value[6] = 126; edge_value[7] = 127;
    wrong = 0;
    for (i = -128; i < 128; i = i + 1)
      for (j = -128; j < 128; j = j + 1)
        for (k = 0; k < 8; k = k + 1) begin
          a = i; b0 = j; b1 = edge_value[k]; check;
          b0 = edge_value[k]; b1 = j; check;
        end
    $display("WRONG %0d", wrong);
  end
endmodule
