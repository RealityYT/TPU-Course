// Reads "x m shift" lines and writes the outputs of requant, one per line.
`timescale 1ns/1ns
module tb;
  reg clk = 0;
  reg signed [31:0] x;
  reg [15:0] m;
  reg [5:0] shift;
  wire signed [7:0] y;
  integer in, out, got;
  requant dut(.clk(clk), .x(x), .m(m), .shift(shift), .y(y));
  always #5 clk = ~clk;
  initial begin
    in = $fopen("in.txt", "r");
    out = $fopen("out.txt", "w");
    while (!$feof(in)) begin
      got = $fscanf(in, "%d %d %d\n", x, m, shift);
      if (got == 3) begin
        @(posedge clk); #1;
        $fwrite(out, "%0d\n", y);
      end
    end
    $finish;
  end
endmodule
