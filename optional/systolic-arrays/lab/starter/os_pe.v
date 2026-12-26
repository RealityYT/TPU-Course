// The systolic arrays lab, Part B: one cell of an output-stationary grid.
// a moves right and b moves down, one register per cell. The sum stays here.
// `first` arrives with the k = 0 pair of a job, `valid` with every pair of a job.
module os_pe(
  input                    clk,
  input                    rst,
  input  signed      [7:0] a_in,
  input  signed      [7:0] b_in,
  input                    valid_in,
  input                    first_in,
  output reg signed  [7:0] a_out,
  output reg signed  [7:0] b_out,
  output reg               valid_out,
  output reg               first_out,
  output reg signed [31:0] acc
);
  // Your code here.
endmodule
