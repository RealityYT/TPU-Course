`timescale 1ns/1ns
module tb;
  parameter S = 4, N = 50;
  reg clk = 0, w_we = 0;
  always #5 clk = ~clk;
  reg [7:0] w_row = 0, w_col = 0;
  reg signed [7:0] w_data = 0;
  reg [S*8-1:0] a = 0;
  wire [S*32-1:0] sums;
  grid #(.S(S)) dut(.clk(clk), .w_we(w_we), .w_row(w_row), .w_col(w_col), .w_data(w_data), .a(a), .sums(sums));
  reg signed [7:0]  A [0:N*S-1];
  reg signed [7:0]  W [0:S*S-1];
  reg signed [31:0] C [0:N*S-1];
  reg [S*32-1:0] seen [0:N+4*S+8];
  integer t, r, c, lat, n, good, found;
  initial begin
    $readmemh("a.hex", A); $readmemh("w.hex", W); $readmemh("c.hex", C);
    for (r = 0; r < S; r = r + 1)
      for (c = 0; c < S; c = c + 1) begin
        w_we = 1; w_row = r; w_col = c; w_data = W[r*S + c];
        @(posedge clk); #1;
      end
    w_we = 0;
    for (t = 0; t < N + 4*S + 8; t = t + 1) begin
      for (r = 0; r < S; r = r + 1)
        a[r*8 +: 8] = (t - r >= 0 && t - r < N) ? A[(t-r)*S + r] : 8'sd0;
      @(posedge clk); #1;
      seen[t] = sums;
    end
    // Result (n, c) should appear at cycle n + c + S - 1 + lat, for one fixed lat.
    found = -1;
    for (lat = 0; lat <= 6; lat = lat + 1) begin
      good = 1;
      for (n = 0; n < N; n = n + 1)
        for (c = 0; c < S; c = c + 1)
          if (seen[n + c + S - 1 + lat][c*32 +: 32] !== C[n*S + c]) good = 0;
      if (good && found < 0) found = lat;
    end
    $display("LAT %0d", found);
    $finish;
  end
endmodule
