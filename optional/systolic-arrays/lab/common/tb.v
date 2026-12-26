// An S x S output-stationary grid running JOBS matrix products back to back.
// Each C[i][j] is read one cycle after its last multiply-add.
`timescale 1ns/1ns
module tb;
  parameter S = 4, K = 9, JOBS = 4;
  reg clk = 0, rst = 1;
  always #5 clk = ~clk;

  reg signed [7:0]  A [0:JOBS*S*K-1];
  reg signed [7:0]  B [0:JOBS*K*S-1];
  reg signed [31:0] C [0:JOBS*S*S-1];

  wire signed [7:0] a_h [0:S-1][0:S];
  wire signed [7:0] b_v [0:S][0:S-1];
  wire              v_h [0:S-1][0:S];
  wire              f_h [0:S-1][0:S];
  wire signed [31:0] acc [0:S-1][0:S-1];

  reg signed [7:0] a_edge [0:S-1], b_edge [0:S-1];
  reg              v_edge [0:S-1], f_edge [0:S-1];

  genvar r, c;
  generate
    for (r = 0; r < S; r = r + 1) begin : edges
      assign a_h[r][0] = a_edge[r];
      assign v_h[r][0] = v_edge[r];
      assign f_h[r][0] = f_edge[r];
      assign b_v[0][r] = b_edge[r];
    end
    for (r = 0; r < S; r = r + 1) begin : rows
      for (c = 0; c < S; c = c + 1) begin : cols
        os_pe u(.clk(clk), .rst(rst), .a_in(a_h[r][c]), .b_in(b_v[r][c]),
                .valid_in(v_h[r][c]), .first_in(f_h[r][c]),
                .a_out(a_h[r][c+1]), .b_out(b_v[r+1][c]),
                .valid_out(v_h[r][c+1]), .first_out(f_h[r][c+1]), .acc(acc[r][c]));
      end
    end
  endgenerate

  integer t, i, j, n, job, step, wrong, checked;
  initial begin
    $readmemh("a.hex", A);
    $readmemh("b.hex", B);
    $readmemh("c.hex", C);
    for (i = 0; i < S; i = i + 1) begin
      a_edge[i] = 0; b_edge[i] = 0; v_edge[i] = 0; f_edge[i] = 0;
    end
    repeat (3) @(posedge clk);
    #1 rst = 0;
    wrong = 0; checked = 0;
    for (t = 0; t < JOBS*K + 2*S + 1; t = t + 1) begin
      // Row i and column i are delayed by i cycles, so a[i][k] meets b[k][j] in cell (i,j).
      for (i = 0; i < S; i = i + 1) begin
        n = t - i;
        if (n >= 0 && n < JOBS*K) begin
          job = n / K; step = n % K;
          a_edge[i] = A[(job*S + i)*K + step];
          b_edge[i] = B[(job*K + step)*S + i];
          v_edge[i] = 1; f_edge[i] = (step == 0);
        end else begin
          a_edge[i] = 8'sh55; b_edge[i] = 8'sh55; v_edge[i] = 0; f_edge[i] = 0;
        end
      end
      @(posedge clk); #1;
      // Cell (i,j) does pair k of job q during cycle q*K + k + i + j.
      for (i = 0; i < S; i = i + 1)
        for (j = 0; j < S; j = j + 1) begin
          n = t - i - j;
          if (n >= 0 && n < JOBS*K && n % K == K-1) begin
            checked = checked + 1;
            if (acc[i][j] !== C[(n/K*S + i)*S + j]) begin
              if (wrong < 3) $display("      job %0d C[%0d][%0d]: got %0d, want %0d",
                                      n/K, i, j, acc[i][j], C[(n/K*S + i)*S + j]);
              wrong = wrong + 1;
            end
          end
        end
    end
    $display("WRONG %0d CHECKED %0d", wrong, checked);
    $finish;
  end
endmodule
