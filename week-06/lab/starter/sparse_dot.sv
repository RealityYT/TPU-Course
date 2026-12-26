// Lab 6, Part C: a dot product that visits only the useful pairs.
//
// Two 16-element vectors arrive compressed. Bit i of a mask says whether
// element i is nonzero. The values array holds only the nonzero values, packed
// together: the first nonzero element is in slot 0, the next in slot 1, and so on.
//
//   dense     0  7  0  0 -3  ...        mask  bit 1 and bit 4 set
//   values    7 -3  ...                 slot 0 is element 1, slot 1 is element 4
//
// A pair is useful when BOTH masks have the bit set. Do one multiply per cycle,
// and spend no cycle on a pair that is not useful.
//
// Protocol: the inputs are valid in the cycle start is high, and may change
// afterwards. Raise done for one cycle when sum is right. With n useful pairs,
// done must come at most n + 2 cycles after start.
module sparse_dot (
  input  logic               clk, rst, start,
  input  logic        [15:0] mask_a, mask_w,
  input  logic       [127:0] vals_a, vals_w,   // slot s is bits [8*s +: 8]
  output logic               done,
  output logic signed [31:0] sum
);
  // Your code here. You will need two things:
  //   which useful pair is next (find the lowest set bit)
  //   which slot holds it (count the set bits below it)
  always_ff @(posedge clk) begin
    done <= 1'b0;
    sum  <= '0;
  end
endmodule
