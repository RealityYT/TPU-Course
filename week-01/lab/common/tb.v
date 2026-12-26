// Runs C = A * B on the grid, checks every element and prints the cycle count.
// A is N x K, B is K x M. K and M are padded with zeros up to multiples of S.
// Tile t covers K-block t % (K/S) and M-block t / (K/S).
`timescale 1ns/1ps
module tb;
    parameter S = 8, G = 1, N = 64, K = 64, M = 64;
    localparam KB = (K + S - 1) / S, MB = (M + S - 1) / S, T = KB * MB;

    reg clk = 0, rst = 1, start = 0;
    always #5 clk = ~clk;

    reg [7:0]  A [0:N*KB*S-1];
    reg [7:0]  B [0:KB*S*MB*S-1];
    reg [31:0] C [0:N*MB*S-1];                // expected
    reg signed [31:0] R [0:N*MB*S-1];         // accumulated result

    wire        w_shift, a_valid, a_swap;
    wire [15:0] w_tile, w_row, a_tile, a_row;
    sequencer #(.S(S), .G(G)) seq (
        .clk(clk), .rst(rst), .start(start), .rows(N[15:0]), .tiles(T[15:0]),
        .w_shift(w_shift), .w_tile(w_tile), .w_row(w_row),
        .a_valid(a_valid), .a_swap(a_swap), .a_tile(a_tile), .a_row(a_row));

    // Memories answer in the same cycle. The arithmetic circuits lab of the course uses real ones.
    reg [8*S-1:0] w_data, a_data;
    integer i;
    always @* begin
        w_data = 0; a_data = 0;
        for (i = 0; i < S; i = i + 1) begin
            if (w_shift === 1'b1)
                w_data[8*i +: 8] = B[((w_tile % KB)*S + w_row)*MB*S + (w_tile / KB)*S + i];
            if (a_valid === 1'b1)
                a_data[8*i +: 8] = A[a_row*KB*S + (a_tile % KB)*S + i];
        end
    end

    wire [S-1:0]    out_valid;
    wire [32*S-1:0] out_data;
    grid #(.S(S)) dut (
        .clk(clk), .rst(rst), .w_shift(w_shift), .w_data(w_data),
        .a_valid(a_valid), .a_swap(a_swap), .a_data(a_data),
        .out_valid(out_valid), .out_data(out_data));

    integer c, seen [0:S-1], total, cycle, first_shift, last_shift, bad, idx;
    initial begin
        $readmemh("a.hex", A); $readmemh("b.hex", B); $readmemh("c.hex", C);
        for (c = 0; c < N*MB*S; c = c + 1) R[c] = 0;
        for (c = 0; c < S; c = c + 1) seen[c] = 0;
        total = 0; cycle = 0; first_shift = -1; last_shift = -1; bad = 0;
        repeat (3) @(negedge clk);
        rst = 0; start = 1; @(negedge clk); start = 0;
    end

    // Sample just before each rising edge, when all values have settled.
    always @(negedge clk) if (!rst) begin
        cycle = cycle + 1;
        if (w_shift === 1'b1) begin
            if (first_shift < 0) first_shift = cycle;
            else if (cycle - last_shift < G) begin
                $display("FAIL weight rows %0d cycles apart, memory needs %0d", cycle - last_shift, G);
                $finish(0);
            end
            last_shift = cycle;
        end
        for (c = 0; c < S; c = c + 1) if (out_valid[c] === 1'b1) begin
            if (seen[c] < N*T) begin
                idx = (seen[c] % N)*MB*S + (seen[c] / N / KB)*S + c;
                R[idx] = R[idx] + $signed(out_data[32*c +: 32]);
            end
            seen[c] = seen[c] + 1;
            total   = total + 1;
        end
        if (total == N*T*S) begin
            for (c = 0; c < N*MB*S; c = c + 1) if (R[c] !== C[c]) begin
                if (bad < 5) $display("  C[%0d][%0d] is %0d, expected %0d",
                                      c/(MB*S), c%(MB*S), R[c], $signed(C[c]));
                bad = bad + 1;
            end
            // Results are registered, so the last multiply was one cycle ago.
            if (bad) $display("FAIL %0d of %0d results wrong", bad, N*MB*S);
            else     $display("PASS cycles=%0d", cycle - first_shift);
            $finish(0);
        end
        if (cycle > 40*T*(N + S*G + 4*S) + 1000) begin
            $display("FAIL timed out with %0d of %0d results", total, N*T*S);
            $finish(0);
        end
    end
endmodule
