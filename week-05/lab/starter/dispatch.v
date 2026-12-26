// Lab 5, Part A: hand instructions to three units.
//
// Instructions arrive in program order (in_valid / in_ready) with a unit number,
// a mask of the tokens to wait for and a mask of the tokens to give.
// Each unit runs its own instructions in order, and the units run side by side:
//  - go[u] high for one cycle starts the next instruction of unit u (tag on go_tag).
//    Only when the unit is idle and every token in its wait mask is available.
//    Starting consumes one of each.
//  - done[u] pulses when unit u finishes. Only then are its signal tokens given.
// Token b is a counter; see token() in common/isa.py for who uses which.
module dispatch(
  input             clk,
  input             rst,
  input             in_valid,
  output            in_ready,
  input       [1:0] in_unit,
  input       [5:0] in_wait,
  input       [5:0] in_signal,
  input      [15:0] in_tag,
  output      [2:0] go,
  output     [47:0] go_tag,     // unit u uses go_tag[u*16 +: 16]
  input       [2:0] done
);
  // Your code here.
  assign in_ready = 0, go = 0, go_tag = 0;
endmodule
