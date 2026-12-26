`timescale 1ns/1ns
module tb;
  parameter L = 64, D = 10, ROUNDS = 3;
  reg clk = 0, rst = 1, start = 0;
  always #5 clk = ~clk;
  reg [3:0] load_we = 0;
  reg [15:0] load_addr = 0, rd_addr = 0;
  reg [31:0] load_data = 0;
  wire [3:0] done, tx_valid;
  wire [31:0] tx_data [0:3], rd_data [0:3];
  reg        link_v [0:3][1:D];
  reg [31:0] link_d [0:3][1:D];

  genvar g;
  generate
    for (g = 0; g < 4; g = g + 1) begin : chips
      node #(.L(L)) chip(.clk(clk), .rst(rst), .id(g[1:0]), .load_we(load_we[g]),
        .load_addr(load_addr), .load_data(load_data), .start(start), .done(done[g]),
        .rd_addr(rd_addr), .rd_data(rd_data[g]), .tx_valid(tx_valid[g]), .tx_data(tx_data[g]),
        .rx_valid(link_v[(g+3)%4][D]), .rx_data(link_d[(g+3)%4][D]));
    end
  endgenerate

  integer c, k;
  always @(posedge clk)
    for (c = 0; c < 4; c = c + 1) begin
      for (k = D; k > 1; k = k - 1) begin link_v[c][k] <= link_v[c][k-1]; link_d[c][k] <= link_d[c][k-1]; end
      link_v[c][1] <= tx_valid[c] === 1'b1;
      link_d[c][1] <= tx_data[c];
    end

  reg [31:0] total [0:L-1];
  integer round, i, j, cycles, worst, wrong;
  reg [31:0] v;
  initial begin
    for (c = 0; c < 4; c = c + 1) for (k = 1; k <= D; k = k + 1) begin link_v[c][k] = 0; link_d[c][k] = 0; end
    repeat (3) @(posedge clk);
    #1 rst = 0;
    wrong = 0; worst = 0;
    for (round = 0; round < ROUNDS; round = round + 1) begin
      for (i = 0; i < L; i = i + 1) total[i] = 0;
      for (j = 0; j < 4; j = j + 1)
        for (i = 0; i < L; i = i + 1) begin
          v = $urandom; total[i] = total[i] + v;
          load_we = 4'b1 << j; load_addr = i; load_data = v;
          @(posedge clk); #1;
        end
      load_we = 0;
      start = 1; @(posedge clk); #1; start = 0;
      cycles = 1;
      while (done !== 4'b1111 && cycles < 20 * L + 20 * D + 200) begin @(posedge clk); #1; cycles = cycles + 1; end
      if (done !== 4'b1111) begin $display("      never finished"); wrong = wrong + 1; end
      if (cycles > worst) worst = cycles;
      for (i = 0; i < L; i = i + 1) begin
        rd_addr = i; #1;
        for (j = 0; j < 4; j = j + 1)
          if (rd_data[j] !== total[i]) begin
            if (wrong < 3) $display("      round %0d chip %0d word %0d: got %h, want %h", round, j, i, rd_data[j], total[i]);
            wrong = wrong + 1;
          end
      end
      repeat (D + 2) @(posedge clk);
      #1;
    end
    $display("WRONG %0d CYCLES %0d", wrong, worst);
    $finish;
  end
endmodule
