// Decides when weights shift in and when each pass starts. YOUR JOB: Part B.
//
// The job is `tiles` passes. Each pass multiplies `rows` rows of A by one
// S x S tile of weights.
//
// The version below is correct once your cell works, but slow. It loads a
// tile, streams A, waits for the grid to drain, then starts again, which takes
// 5,504 cycles for 64 x 64 matrices on an 8 x 8 grid. Load the next tile
// while the current pass runs instead.
//
// Outputs, all sampled by the grid in the cycle they are high:
//   w_shift, w_tile, w_row   shift in row w_row of tile w_tile.
//                            Send row S-1 first: it has the furthest to travel.
//   a_valid, a_tile, a_row   stream row a_row of A for tile a_tile
//   a_swap                   high only with row 0 of a pass
//
// G is how many cycles the weight memory needs per row of weights. Leave at
// least G-1 idle cycles between two w_shift pulses. G = 1 means no waiting. This
// lab keeps G <= S.
`timescale 1ns/1ps
module sequencer #(parameter S = 8, parameter G = 1) (
    input  wire        clk, rst, start,
    input  wire [15:0] rows, tiles,
    output wire        w_shift,
    output wire [15:0] w_tile, w_row,
    output wire        a_valid, a_swap,
    output wire [15:0] a_tile, a_row
);
    localparam LOAD = (S-1)*G + 1;            // first to last shift pulse
    reg        busy;
    reg [15:0] tile;
    reg [31:0] t;                             // cycle within this pass

    wire [31:0] pass_len = LOAD + rows + 2*S - 2;
    always @(posedge clk)
        if (rst)        begin busy <= 0; tile <= 0; t <= 0; end
        else if (start) begin busy <= 1; tile <= 0; t <= 0; end
        else if (busy) begin
            if (t == pass_len - 1) begin
                t    <= 0;
                tile <= tile + 1;
                if (tile == tiles - 1) busy <= 0;
            end else t <= t + 1;
        end

    assign w_shift = busy && t < LOAD && (t % G == 0);
    assign w_tile  = tile;
    assign w_row   = S - 1 - t / G;
    assign a_valid = busy && t >= LOAD && t < LOAD + rows;
    assign a_tile  = tile;
    assign a_row   = t - LOAD;
    assign a_swap  = a_valid && a_row == 0;
endmodule
