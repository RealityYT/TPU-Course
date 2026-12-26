// Streams in.txt ("a b" per line) through the unit, with gaps, and writes out.txt.
`timescale 1ns/1ns
module tb;
  parameter OP = 0, WIDTH = 8;
  reg clk = 0, rst = 1;
  always #5 clk = ~clk;
  reg lut_we = 0, in_valid = 0;
  reg [7:0] lut_addr = 0;
  reg signed [7:0] lut_data = 0, a = 0, b = 0;
  wire out_valid;
  wire signed [7:0] y;
  reg [7:0] lut [0:255];
  vector_unit dut(.clk(clk), .rst(rst), .op(OP[1:0]), .width(WIDTH[7:0]), .lut_we(lut_we),
    .lut_addr(lut_addr), .lut_data(lut_data), .in_valid(in_valid), .a(a), .b(b),
    .out_valid(out_valid), .y(y));
  integer in, out, i, got, x1, x2;
  always @(posedge clk) if (!rst && out_valid === 1'b1) $fwrite(out, "%0d\n", y);
  initial begin
    $readmemh("lut.hex", lut);
    in = $fopen("in.txt", "r");
    out = $fopen("out.txt", "w");
    for (i = 0; i < 256; i = i + 1) begin
      @(posedge clk); #1;
      lut_we = 1; lut_addr = i; lut_data = lut[i];
    end
    @(posedge clk); #1;
    lut_we = 0;
    repeat (2) @(posedge clk);
    #1 rst = 0;
    while (!$feof(in)) begin
      got = $fscanf(in, "%d %d\n", x1, x2);
      if (got == 2) begin
        while ($urandom % 4 == 0) begin
          in_valid = 0; a = $urandom; b = $urandom;
          @(posedge clk); #1;
        end
        in_valid = 1; a = x1; b = x2;
        @(posedge clk); #1;
      end
    end
    in_valid = 0;
    repeat (20) @(posedge clk);
    $fclose(out);
    $finish;
  end
endmodule
