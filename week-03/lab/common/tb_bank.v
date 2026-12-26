`timescale 1ns/1ns
module tb;
  parameter PORTS = 4, BANKS = 4, AW = 8, DW = 8, CYCLES = 20000, FLOOD = 0;
  reg clk = 0, rst = 1;
  always #5 clk = ~clk;
  reg  [PORTS-1:0]    req = 0, we = 0;
  reg  [PORTS*AW-1:0] addr = 0;
  reg  [PORTS*DW-1:0] wdata = 0;
  wire [PORTS-1:0]    grant;
  wire [PORTS*DW-1:0] rdata;
  banked_buffer #(.PORTS(PORTS), .BANKS(BANKS), .AW(AW), .DW(DW)) dut(
    .clk(clk), .rst(rst), .req(req), .we(we), .addr(addr), .wdata(wdata),
    .grant(grant), .rdata(rdata));

  reg [DW-1:0] mirror [0:(1<<AW)-1];
  reg [DW-1:0] expect_data [0:PORTS-1];
  reg          expect_read [0:PORTS-1];
  reg [PORTS-1:0] got;
  integer waited [0:PORTS-1];
  integer t, p, b, wanted, taken, wrong, granted, worst;

  task fault(input [639:0] what);
    begin
      if (wrong < 3) $display("      cycle %0d: %0s", t, what);
      wrong = wrong + 1;
    end
  endtask

  initial begin
    for (p = 0; p < (1<<AW); p = p + 1) mirror[p] = 0;
    for (p = 0; p < PORTS; p = p + 1) begin expect_read[p] = 0; waited[p] = 0; end
    repeat (3) @(posedge clk);
    #1 rst = 0;
    wrong = 0; granted = 0; worst = 0;
    for (t = 0; t < CYCLES; t = t + 1) begin
      for (p = 0; p < PORTS; p = p + 1)
        if (!req[p] && (FLOOD || $urandom % 4 != 0)) begin
          req[p] = 1;
          we[p] = !FLOOD && ($urandom % 3 == 0);
          // Half the time use a few low addresses, so reads see earlier writes.
          addr[p*AW +: AW] = ($urandom % 2) ? $urandom % 16 : $urandom;
          wdata[p*DW +: DW] = $urandom;
        end
      #2;
      got = grant;
      if ((got & ~req) !== 0) fault("grant to a port that is not asking");
      for (b = 0; b < BANKS; b = b + 1) begin
        wanted = 0; taken = 0;
        for (p = 0; p < PORTS; p = p + 1)
          if (req[p] && addr[p*AW +: AW] % BANKS == b) begin
            wanted = wanted + 1;
            if (got[p] === 1'b1) taken = taken + 1;
          end
        if (wanted > 0 && taken != 1) fault("a wanted bank did not serve exactly one port");
      end
      for (p = 0; p < PORTS; p = p + 1) begin
        expect_read[p] = got[p] === 1'b1 && !we[p];
        if (expect_read[p]) expect_data[p] = mirror[addr[p*AW +: AW]];
      end
      for (p = 0; p < PORTS; p = p + 1)
        if (got[p] === 1'b1) begin
          granted = granted + 1;
          if (we[p]) mirror[addr[p*AW +: AW]] = wdata[p*DW +: DW];
          waited[p] = 0;
        end else if (req[p]) begin
          waited[p] = waited[p] + 1;
          if (waited[p] > worst) worst = waited[p];
        end
      @(posedge clk); #1;
      for (p = 0; p < PORTS; p = p + 1) begin
        if (expect_read[p] && rdata[p*DW +: DW] !== expect_data[p]) fault("wrong read data");
        if (got[p] === 1'b1) req[p] = 0;
      end
    end
    if (worst > PORTS - 1) fault("a port waited too long");
    $display("WRONG %0d RATE %0d WORST %0d", wrong, (granted * 100) / CYCLES, worst);
    $finish;
  end
endmodule
