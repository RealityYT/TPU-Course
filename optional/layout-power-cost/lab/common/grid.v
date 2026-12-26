// An S x S weight-stationary grid of cells named `pe`. Weights are written one
// cell at a time; inputs are already skewed by the test bench. Do not edit.
module grid #(parameter S = 4)(
  input                 clk,
  input                 w_we,
  input      [7:0]      w_row,
  input      [7:0]      w_col,
  input signed [7:0]    w_data,
  input      [S*8-1:0]  a,      // row r uses a[r*8 +: 8]
  output     [S*32-1:0] sums    // column c uses sums[c*32 +: 32]
);
  wire signed [7:0]  h [0:S-1][0:S];
  wire signed [31:0] v [0:S][0:S-1];
  genvar r, c;
  generate
    for (r = 0; r < S; r = r + 1) begin : left
      assign h[r][0] = a[r*8 +: 8];
      assign v[0][r] = 32'sd0;
      assign sums[r*32 +: 32] = v[S][r];
    end
    for (r = 0; r < S; r = r + 1) begin : rows
      for (c = 0; c < S; c = c + 1) begin : cols
        pe u(.clk(clk), .w_we(w_we && w_row == r && w_col == c), .w_data(w_data),
             .a_in(h[r][c]), .s_in(v[r][c]), .a_out(h[r][c+1]), .s_out(v[r+1][c]));
      end
    end
  endgenerate
endmodule
