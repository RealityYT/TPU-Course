// S x S weight-stationary grid. Given: you do not need to change this file.
//
// It delays (skews) the inputs so your cells can stay simple:
//   - row r of A, with its valid and swap bits, arrives r cycles late
//   - the weight shift for column c arrives c cycles late
// So cell (r,c) sees the first value of a pass r+c cycles after cell (0,0).
`timescale 1ns/1ps
module grid #(parameter S = 8) (
    input  wire             clk, rst,
    input  wire             w_shift,          // shift the spare weights down one row
    input  wire [8*S-1:0]   w_data,           // one row of weights, column 0 in bits 7:0
    input  wire             a_valid, a_swap,
    input  wire [8*S-1:0]   a_data,           // one row of A, grid row 0 in bits 7:0
    output wire [S-1:0]     out_valid,        // column c finishes c cycles after column 0
    output wire [32*S-1:0]  out_data
);
    // Skewed inputs. Delay line d[k] holds the value from k+1 cycles ago.
    genvar r, c;
    wire [9:0] row_in [0:S-1];                // {valid, swap, a}
    wire [8:0] col_in [0:S-1];                // {shift, w}
    generate
        for (r = 0; r < S; r = r + 1) begin : skew
            wire [9:0] x = {a_valid, a_swap, a_data[8*r +: 8]};
            wire [8:0] y = {w_shift, w_data[8*r +: 8]};
            if (r == 0) begin : none
                assign row_in[r] = x;
                assign col_in[r] = y;
            end else begin : dly
                reg [10*r-1:0] dx;
                reg [9*r-1:0]  dy;
                always @(posedge clk)
                    if (rst) begin dx <= 0; dy <= 0; end
                    else     begin dx <= {dx, x}; dy <= {dy, y}; end
                assign row_in[r] = dx[10*r-1 -: 10];
                assign col_in[r] = dy[9*r-1 -: 9];
            end
        end
    endgenerate

    // Wires between cells. h: left to right. v: top to bottom.
    wire [9:0]  h  [0:S*(S+1)-1];
    wire [31:0] vs [0:S*(S+1)-1];
    wire [7:0]  vw [0:S*(S+1)-1];
    generate
        for (r = 0; r < S; r = r + 1) begin : edge_in
            assign h[r*(S+1)] = row_in[r];
            assign vs[r]      = 32'd0;
            assign vw[r]      = col_in[r][7:0];
        end
        for (r = 0; r < S; r = r + 1) begin : row
            for (c = 0; c < S; c = c + 1) begin : col
                pe cell_i (
                    .clk(clk), .rst(rst),
                    .shift(col_in[c][8]),
                    .w_in (vw[r*S+c]),        .w_out (vw[(r+1)*S+c]),
                    .v_in (h[r*(S+1)+c][9]),  .v_out (h[r*(S+1)+c+1][9]),
                    .sw_in(h[r*(S+1)+c][8]),  .sw_out(h[r*(S+1)+c+1][8]),
                    .a_in (h[r*(S+1)+c][7:0]),.a_out (h[r*(S+1)+c+1][7:0]),
                    .s_in (vs[r*S+c]),        .s_out (vs[(r+1)*S+c])
                );
            end
        end
        for (c = 0; c < S; c = c + 1) begin : edge_out
            assign out_valid[c]         = h[(S-1)*(S+1)+c+1][9];
            assign out_data[32*c +: 32] = vs[S*S+c];
        end
    endgenerate
endmodule
