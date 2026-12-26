// Lab 3, Part A: PORTS requesters share a buffer split into BANKS banks.
// Address a lives in bank a % BANKS (BANKS is a power of two).
//  - Each bank serves at most one port per cycle, and never sits idle while wanted.
//  - grant[p] is combinational: high means port p's request is taken this cycle.
//  - A granted read returns its data on rdata, for that port, on the NEXT cycle.
//  - A port holds its request until granted. It must wait at most PORTS-1 cycles.
// Use one ram1r1w per bank; do not declare your own memory arrays.
module banked_buffer #(parameter PORTS = 4, parameter BANKS = 4,
                       parameter AW = 8, parameter DW = 8)(
  input                     clk,
  input                     rst,
  input      [PORTS-1:0]    req,
  input      [PORTS-1:0]    we,
  input      [PORTS*AW-1:0] addr,     // port p uses addr[p*AW +: AW]
  input      [PORTS*DW-1:0] wdata,
  output     [PORTS-1:0]    grant,
  output     [PORTS*DW-1:0] rdata
);
  // Your code here.
  assign grant = 0;
  assign rdata = 0;
endmodule
