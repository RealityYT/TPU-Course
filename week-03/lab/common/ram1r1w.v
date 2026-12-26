// A block RAM: one read port and one write port, both clocked. Read data appears
// one cycle after the address. A read and a write of the same address in the same
// cycle return the OLD value. Contents start at zero. Do not edit.
module ram1r1w #(parameter AW = 3, parameter DW = 32)(
  input               clk,
  input      [AW-1:0] raddr,
  output reg [DW-1:0] rdata,
  input               we,
  input      [AW-1:0] waddr,
  input      [DW-1:0] wdata
);
  reg [DW-1:0] mem [0:(1<<AW)-1];
  integer i;
  initial for (i = 0; i < (1<<AW); i = i + 1) mem[i] = 0;
  always @(posedge clk) begin
    rdata <= mem[raddr];
    if (we) mem[waddr] <= wdata;
  end
endmodule
