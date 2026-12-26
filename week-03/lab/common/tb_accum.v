`timescale 1ns/1ns
module tb;
  parameter AW = 3, JOBS = 300;
  localparam N = 1 << AW;
  reg clk = 0, rst = 1;
  always #5 clk = ~clk;
  reg add_valid = 0, swap = 0, drain_valid = 0;
  reg [AW-1:0] add_idx = 0, drain_idx = 0;
  reg signed [31:0] add_value = 0;
  wire signed [31:0] drain_data;
  accum #(.AW(AW)) dut(.clk(clk), .rst(rst), .add_valid(add_valid), .add_idx(add_idx),
    .add_value(add_value), .swap(swap), .drain_valid(drain_valid), .drain_idx(drain_idx),
    .drain_data(drain_data));

  reg signed [31:0] half [0:1][0:N-1];
  integer job, t, len, cur, i, wrong, checked, hot, dt;
  reg pending;
  reg signed [31:0] want;

  initial begin
    for (i = 0; i < N; i = i + 1) begin half[0][i] = 0; half[1][i] = 0; end
    repeat (3) @(posedge clk);
    #1 rst = 0;
    wrong = 0; checked = 0; cur = 0;
    for (job = 0; job < JOBS; job = job + 1) begin
      len = N + 4 + $urandom % 30;
      pending = 0; dt = 0;
      hot = $urandom % N;
      for (t = 0; t < len; t = t + 1) begin
        swap = (t == 0 && job > 0);
        if (swap) cur = 1 - cur;
        add_valid = $urandom % 5 != 0;
        add_idx = ($urandom % 2) ? hot : $urandom;      // often the same entry twice running
        add_value = $signed($urandom) >>> 8;
        drain_valid = job > 0 && t >= 2 && t < len - 2 && dt < N && ($urandom % 4 != 0 || len - 2 - t <= N - dt);
        drain_idx = dt;
        if (add_valid) half[cur][add_idx] = half[cur][add_idx] + add_value;
        if (drain_valid) begin
          want = half[1-cur][dt];
          half[1-cur][dt] = 0;
          dt = dt + 1;
        end
        pending = drain_valid;
        @(posedge clk); #1;
        if (pending) begin
          checked = checked + 1;
          if (drain_data !== want) begin
            if (wrong < 3) $display("      job %0d entry %0d: got %0d, want %0d", job, dt-1, drain_data, want);
            wrong = wrong + 1;
          end
        end
      end
    end
    $display("WRONG %0d CHECKED %0d", wrong, checked);
    $finish;
  end
endmodule
