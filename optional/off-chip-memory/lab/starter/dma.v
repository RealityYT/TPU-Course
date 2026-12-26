// The off-chip memory lab: copy `len` words from slow memory into a buffer, as fast as the memory allows.
//
// Memory side: raise m_req with m_addr. The request is taken in a cycle where
// m_req && m_ready. Replies arrive later, in request order: m_valid with m_data,
// and you cannot refuse one.
// Never have more than MAX_OUT requests waiting for a reply.
//
// Buffer side: write word i of the block to address dst + i.
// Raise done for one cycle after the last word is written. start may follow at once.
module dma #(parameter MAX_OUT = 64)(
  input             clk,
  input             rst,
  input             start,
  input      [15:0] src,
  input      [15:0] dst,
  input      [15:0] len,       // 1 or more
  output            m_req,
  output     [15:0] m_addr,
  input             m_ready,
  input             m_valid,
  input      [31:0] m_data,
  output            b_we,
  output     [15:0] b_addr,
  output     [31:0] b_data,
  output reg        done
);
  // Your code here.
  assign m_req = 0, m_addr = 0, b_we = 0, b_addr = 0, b_data = 0;
  always @(posedge clk) done <= 0;
endmodule
