# Lab C1 starter: one GPU lane

- `lane.v`: a 32-bit lane with 8 operations and an active bit
- `lane_tb.v`: a test that checks 10,000 random cycles against a reference
- `config.json`: settings for LibreLane, with a 16 ns clock

## 1. Test it

With Icarus Verilog:

    iverilog -g2012 -o lane_test lane.v lane_tb.v
    vvp lane_test

You should see `PASS: 4359 writes checked`. You can also add both files to a
Vivado project and run a behavioral simulation with `lane_tb` as the top.
The random numbers may differ in Vivado, so the count may too.

## 2. Turn it into a chip layout

Install LibreLane (AppImage guide):
https://librelane.readthedocs.io/en/latest/installation/appimage_installation/index.html

Start its environment, go to this folder, then run:

    librelane config.json

The first run also downloads the SkyWater 130 nm process files. The run itself
took about 6 minutes on a 4-core machine. It should end with no errors.
Signals that change slowly on slow chips (max slew) give a warning you can
ignore for this lab.

## 3. Look at the result

    librelane --last-run --flow openinklayout config.json

The numbers are in `runs/<latest>/final/metrics.csv`. Each numbered folder in
`runs/<latest>/` is one step of the flow.

## 4. Break it on purpose

Two settings in `config.json` make the tools design for slow chips:

- `PNR_CORNERS` picks the chip condition to check during place and route.
  `max_ss_100C_1v60` means slow transistors, thick wiring delays, 100 C, 1.60 V.
- `PL_RESIZER_SETUP_SLACK_MARGIN` keeps 2 ns in reserve for wiring delays.

Delete both lines and run again (remove the comma left before the final brace). The flow now ends with setup violations in the
slow corners. I also tried 10, 12 and 14 ns with those lines deleted, and all
of them fail by about the same amount. Read the timing report, find the slowest
path, and explain why more time alone doesn't fix it.
