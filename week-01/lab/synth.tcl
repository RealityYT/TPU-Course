# Part D. Area and clock speed of the grid alone, on the Urbana's FPGA.
# Run from this folder:  vivado -mode batch -source synth.tcl
# Check that the part name matches the marking on your board's chip.
set part xc7s50csga324-1
read_verilog common/grid.v
read_verilog starter/pe.v
synth_design -top grid -part $part -mode out_of_context
create_clock -name clk -period 10.0 [get_ports clk]
opt_design
place_design
route_design
report_utilization -file utilization.txt
report_timing_summary -file timing.txt
report_timing -max_paths 1
