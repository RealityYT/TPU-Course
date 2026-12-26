// Feeds prog.hex to the dispatcher and plays the part of the three units.
// Each word of prog.hex: unit(2) wait(6) signal(6) duration(8), in program order.
`timescale 1ns/1ns
module tb;
  parameter COUNT = 1, LIMIT = 100000;
  reg clk = 0, rst = 1;
  always #5 clk = ~clk;
  reg [21:0] prog [0:COUNT-1];
  reg in_valid = 0;
  reg [1:0] in_unit;
  reg [5:0] in_wait, in_signal;
  reg [15:0] in_tag;
  reg [2:0] done = 0;
  wire in_ready;
  wire [2:0] go;
  wire [47:0] go_tag;
  dispatch dut(.clk(clk), .rst(rst), .in_valid(in_valid), .in_ready(in_ready), .in_unit(in_unit),
    .in_wait(in_wait), .in_signal(in_signal), .in_tag(in_tag), .go(go), .go_tag(go_tag), .done(done));

  integer next [0:2];          // next program index each unit must start
  integer left [0:2], cur [0:2];
  integer tok [0:5];
  integer sent, finished, t, u, b, wrong;
  reg [2:0] starting;

  function integer following(input integer from, input integer unit);
    integer i;
    begin
      following = COUNT;
      for (i = COUNT - 1; i >= from; i = i - 1)
        if (prog[i][21:20] == unit) following = i;
    end
  endfunction

  task fault(input [639:0] what);
    begin
      if (wrong < 3) $display("      cycle %0d: %0s", t, what);
      wrong = wrong + 1;
    end
  endtask

  initial begin
    $readmemh("prog.hex", prog);
    for (u = 0; u < 3; u = u + 1) begin next[u] = following(0, u); left[u] = 0; end
    for (b = 0; b < 6; b = b + 1) tok[b] = 0;
    repeat (3) @(posedge clk);
    #1 rst = 0;
    sent = 0; finished = 0; wrong = 0; t = 0;
    while (finished < COUNT && t < LIMIT && wrong < 20) begin
      for (u = 0; u < 3; u = u + 1) done[u] = (left[u] == 1);
      in_valid = sent < COUNT;
      if (in_valid) begin
        in_unit = prog[sent][21:20]; in_wait = prog[sent][19:14];
        in_signal = prog[sent][13:8]; in_tag = sent;
      end
      #2;
      starting = go;
      for (u = 0; u < 3; u = u + 1)
        if (go[u] === 1'b1) begin
          if (left[u] != 0) fault("started a unit that is busy");
          else if (next[u] >= COUNT || go_tag[u*16 +: 16] !== next[u]) fault("started the wrong instruction");
          else begin
            cur[u] = next[u];
            for (b = 0; b < 6; b = b + 1)
              if (prog[cur[u]][14+b]) begin
                if (tok[b] == 0) fault("started before its token arrived");
                else tok[b] = tok[b] - 1;
              end
          end
        end
      if (in_valid && in_ready === 1'b1) sent = sent + 1;
      @(posedge clk); #1;
      for (u = 0; u < 3; u = u + 1) begin
        if (done[u]) begin
          for (b = 0; b < 6; b = b + 1) if (prog[cur[u]][8+b]) tok[b] = tok[b] + 1;
          finished = finished + 1;
          next[u] = following(cur[u] + 1, u);
          left[u] = 0;
        end else if (left[u] > 1) left[u] = left[u] - 1;
        if (starting[u]) left[u] = prog[cur[u]][7:0];
      end
      t = t + 1;
    end
    if (finished < COUNT) fault("deadlock or too slow: not every instruction finished");
    $display("WRONG %0d CYCLES %0d", wrong, t);
    $finish;
  end
endmodule
