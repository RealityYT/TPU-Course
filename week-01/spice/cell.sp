* One TPU cell (Lab T1) at transistor level, for ngspice
* The models are simple placeholders: fine for checking logic, not for real delays.
.model N NMOS (level=1 vto=0.45 kp=250u)
.model P PMOS (level=1 vto=-0.45 kp=100u)
.param L=180n WN=500n WP=1u

.subckt inv a y vdd
MP y a vdd vdd P W={WP} L={L}
MN y a 0   0   N W={WN} L={L}
.ends

* transmission gate: conducts when en=1 and enb=0
.subckt tg a b en enb vdd
MN b en  a 0   N W={WN} L={L}
MP b enb a vdd P W={WP} L={L}
.ends

* rising-edge D flip-flop, 16 transistors (clkb comes from one shared inverter)
.subckt dff d q clk clkb vdd
Xin  d   x  clkb clk  vdd tg
Xm1  x   xb vdd inv
Xm2  xb  fm vdd inv
Xmk  fm  x  clk  clkb vdd tg
Xtr  xb  y  clk  clkb vdd tg
Xs1  y   q  vdd inv
Xs2  q   fs vdd inv
Xsk  fs  y  clkb clk  vdd tg
C1 x 0 2f
C2 y 0 2f
.ends

* 2:1 selector, 6 transistors: y = s ? b : a
.subckt mux2 a b s y vdd
Xi s sb vdd inv
Xa a y sb s  vdd tg
Xb b y s  sb vdd tg
.ends

* mirror full adder, 28 transistors
.subckt fa a b ci s co vdd
* carry, inverted (10 T)
MP1 p1 a  vdd vdd P W={2*WP} L={L}
MP2 p1 b  vdd vdd P W={2*WP} L={L}
MP3 cob ci p1 vdd P W={2*WP} L={L}
MP4 p2 a  vdd vdd P W={2*WP} L={L}
MP5 cob b p2  vdd P W={2*WP} L={L}
MN1 n1 a  0 0 N W={2*WN} L={L}
MN2 n1 b  0 0 N W={2*WN} L={L}
MN3 cob ci n1 0 N W={2*WN} L={L}
MN4 n2 a  0 0 N W={2*WN} L={L}
MN5 cob b n2  0 N W={2*WN} L={L}
* sum, inverted (14 T)
MP6  p3 a  vdd vdd P W={2*WP} L={L}
MP7  p3 b  vdd vdd P W={2*WP} L={L}
MP8  p3 ci vdd vdd P W={2*WP} L={L}
MP9  sb cob p3 vdd P W={2*WP} L={L}
MP10 p4 a  vdd vdd P W={3*WP} L={L}
MP11 p5 b  p4  vdd P W={3*WP} L={L}
MP12 sb ci p5  vdd P W={3*WP} L={L}
MN6  n3 a  0 0 N W={2*WN} L={L}
MN7  n3 b  0 0 N W={2*WN} L={L}
MN8  n3 ci 0 0 N W={2*WN} L={L}
MN9  sb cob n3 0 N W={2*WN} L={L}
MN10 n4 a  0 0 N W={3*WN} L={L}
MN11 n5 b  n4 0 N W={3*WN} L={L}
MN12 sb ci n5 0 N W={3*WN} L={L}
* output inverters (4 T)
Xco cob co vdd inv
Xs  sb  s  vdd inv
.ends


* 2-input NAND (4 T) and AND (6 T)
.subckt nand2 a b y vdd
MP1 y a vdd vdd P W={WP} L={L}
MP2 y b vdd vdd P W={WP} L={L}
MN1 y a m 0 N W={2*WN} L={L}
MN2 m b 0 0 N W={2*WN} L={L}
.ends
.subckt and2 a b y vdd
X1 a b n vdd nand2
X2 n y vdd inv
.ends

* ---------- the cell ----------
X1_inv clk clkb vdd inv
X2_and2 v_in sw_in take vdd and2
X3_inv rst rstb vdd inv
X4_and2 v_in rstb v_d vdd and2
X5_and2 sw_in rstb sw_d vdd and2
X6_dff v_d v_out clk clkb vdd dff
X7_dff sw_d sw_out clk clkb vdd dff
X8_mux2 w_out0 w_in0 shift spd0 vdd mux2
X9_dff spd0 w_out0 clk clkb vdd dff
X10_mux2 act0 w_out0 take w0 vdd mux2
X11_dff w0 act0 clk clkb vdd dff
X12_dff a_in0 a_out0 clk clkb vdd dff
X13_mux2 w_out1 w_in1 shift spd1 vdd mux2
X14_dff spd1 w_out1 clk clkb vdd dff
X15_mux2 act1 w_out1 take w1 vdd mux2
X16_dff w1 act1 clk clkb vdd dff
X17_dff a_in1 a_out1 clk clkb vdd dff
X18_mux2 w_out2 w_in2 shift spd2 vdd mux2
X19_dff spd2 w_out2 clk clkb vdd dff
X20_mux2 act2 w_out2 take w2 vdd mux2
X21_dff w2 act2 clk clkb vdd dff
X22_dff a_in2 a_out2 clk clkb vdd dff
X23_mux2 w_out3 w_in3 shift spd3 vdd mux2
X24_dff spd3 w_out3 clk clkb vdd dff
X25_mux2 act3 w_out3 take w3 vdd mux2
X26_dff w3 act3 clk clkb vdd dff
X27_dff a_in3 a_out3 clk clkb vdd dff
X28_mux2 w_out4 w_in4 shift spd4 vdd mux2
X29_dff spd4 w_out4 clk clkb vdd dff
X30_mux2 act4 w_out4 take w4 vdd mux2
X31_dff w4 act4 clk clkb vdd dff
X32_dff a_in4 a_out4 clk clkb vdd dff
X33_mux2 w_out5 w_in5 shift spd5 vdd mux2
X34_dff spd5 w_out5 clk clkb vdd dff
X35_mux2 act5 w_out5 take w5 vdd mux2
X36_dff w5 act5 clk clkb vdd dff
X37_dff a_in5 a_out5 clk clkb vdd dff
X38_mux2 w_out6 w_in6 shift spd6 vdd mux2
X39_dff spd6 w_out6 clk clkb vdd dff
X40_mux2 act6 w_out6 take w6 vdd mux2
X41_dff w6 act6 clk clkb vdd dff
X42_dff a_in6 a_out6 clk clkb vdd dff
X43_mux2 w_out7 w_in7 shift spd7 vdd mux2
X44_dff spd7 w_out7 clk clkb vdd dff
X45_mux2 act7 w_out7 take w7 vdd mux2
X46_dff w7 act7 clk clkb vdd dff
X47_dff a_in7 a_out7 clk clkb vdd dff
X48_and2 a_in0 w0 pp0_0 vdd and2
X49_and2 a_in0 w1 pp0_1 vdd and2
X50_and2 a_in0 w2 pp0_2 vdd and2
X51_and2 a_in0 w3 pp0_3 vdd and2
X52_and2 a_in0 w4 pp0_4 vdd and2
X53_and2 a_in0 w5 pp0_5 vdd and2
X54_and2 a_in0 w6 pp0_6 vdd and2
X55_nand2 a_in0 w7 pp0_7 vdd nand2
X56_and2 a_in1 w0 pp1_0 vdd and2
X57_and2 a_in1 w1 pp1_1 vdd and2
X58_and2 a_in1 w2 pp1_2 vdd and2
X59_and2 a_in1 w3 pp1_3 vdd and2
X60_and2 a_in1 w4 pp1_4 vdd and2
X61_and2 a_in1 w5 pp1_5 vdd and2
X62_and2 a_in1 w6 pp1_6 vdd and2
X63_nand2 a_in1 w7 pp1_7 vdd nand2
X64_and2 a_in2 w0 pp2_0 vdd and2
X65_and2 a_in2 w1 pp2_1 vdd and2
X66_and2 a_in2 w2 pp2_2 vdd and2
X67_and2 a_in2 w3 pp2_3 vdd and2
X68_and2 a_in2 w4 pp2_4 vdd and2
X69_and2 a_in2 w5 pp2_5 vdd and2
X70_and2 a_in2 w6 pp2_6 vdd and2
X71_nand2 a_in2 w7 pp2_7 vdd nand2
X72_and2 a_in3 w0 pp3_0 vdd and2
X73_and2 a_in3 w1 pp3_1 vdd and2
X74_and2 a_in3 w2 pp3_2 vdd and2
X75_and2 a_in3 w3 pp3_3 vdd and2
X76_and2 a_in3 w4 pp3_4 vdd and2
X77_and2 a_in3 w5 pp3_5 vdd and2
X78_and2 a_in3 w6 pp3_6 vdd and2
X79_nand2 a_in3 w7 pp3_7 vdd nand2
X80_and2 a_in4 w0 pp4_0 vdd and2
X81_and2 a_in4 w1 pp4_1 vdd and2
X82_and2 a_in4 w2 pp4_2 vdd and2
X83_and2 a_in4 w3 pp4_3 vdd and2
X84_and2 a_in4 w4 pp4_4 vdd and2
X85_and2 a_in4 w5 pp4_5 vdd and2
X86_and2 a_in4 w6 pp4_6 vdd and2
X87_nand2 a_in4 w7 pp4_7 vdd nand2
X88_and2 a_in5 w0 pp5_0 vdd and2
X89_and2 a_in5 w1 pp5_1 vdd and2
X90_and2 a_in5 w2 pp5_2 vdd and2
X91_and2 a_in5 w3 pp5_3 vdd and2
X92_and2 a_in5 w4 pp5_4 vdd and2
X93_and2 a_in5 w5 pp5_5 vdd and2
X94_and2 a_in5 w6 pp5_6 vdd and2
X95_nand2 a_in5 w7 pp5_7 vdd nand2
X96_and2 a_in6 w0 pp6_0 vdd and2
X97_and2 a_in6 w1 pp6_1 vdd and2
X98_and2 a_in6 w2 pp6_2 vdd and2
X99_and2 a_in6 w3 pp6_3 vdd and2
X100_and2 a_in6 w4 pp6_4 vdd and2
X101_and2 a_in6 w5 pp6_5 vdd and2
X102_and2 a_in6 w6 pp6_6 vdd and2
X103_nand2 a_in6 w7 pp6_7 vdd nand2
X104_nand2 a_in7 w0 pp7_0 vdd nand2
X105_nand2 a_in7 w1 pp7_1 vdd nand2
X106_nand2 a_in7 w2 pp7_2 vdd nand2
X107_nand2 a_in7 w3 pp7_3 vdd nand2
X108_nand2 a_in7 w4 pp7_4 vdd nand2
X109_nand2 a_in7 w5 pp7_5 vdd nand2
X110_nand2 a_in7 w6 pp7_6 vdd nand2
X111_and2 a_in7 w7 pp7_7 vdd and2
X112_fa pp0_1 pp1_0 0 ms1 mc1 vdd fa
X113_fa pp0_2 pp1_1 pp2_0 ms2 mc2 vdd fa
X114_fa mc1 ms2 0 ms3 mc3 vdd fa
X115_fa pp0_3 pp1_2 pp2_1 ms4 mc4 vdd fa
X116_fa pp3_0 mc2 mc3 ms5 mc5 vdd fa
X117_fa ms4 ms5 0 ms6 mc6 vdd fa
X118_fa pp0_4 pp1_3 pp2_2 ms7 mc7 vdd fa
X119_fa pp3_1 pp4_0 mc4 ms8 mc8 vdd fa
X120_fa mc5 mc6 ms7 ms9 mc9 vdd fa
X121_fa ms8 ms9 0 ms10 mc10 vdd fa
X122_fa pp0_5 pp1_4 pp2_3 ms11 mc11 vdd fa
X123_fa pp3_2 pp4_1 pp5_0 ms12 mc12 vdd fa
X124_fa mc7 mc8 mc9 ms13 mc13 vdd fa
X125_fa mc10 ms11 ms12 ms14 mc14 vdd fa
X126_fa ms13 ms14 0 ms15 mc15 vdd fa
X127_fa pp0_6 pp1_5 pp2_4 ms16 mc16 vdd fa
X128_fa pp3_3 pp4_2 pp5_1 ms17 mc17 vdd fa
X129_fa pp6_0 mc11 mc12 ms18 mc18 vdd fa
X130_fa mc13 mc14 mc15 ms19 mc19 vdd fa
X131_fa ms16 ms17 ms18 ms20 mc20 vdd fa
X132_fa ms19 ms20 0 ms21 mc21 vdd fa
X133_fa pp0_7 pp1_6 pp2_5 ms22 mc22 vdd fa
X134_fa pp3_4 pp4_3 pp5_2 ms23 mc23 vdd fa
X135_fa pp6_1 pp7_0 mc16 ms24 mc24 vdd fa
X136_fa mc17 mc18 mc19 ms25 mc25 vdd fa
X137_fa mc20 mc21 ms22 ms26 mc26 vdd fa
X138_fa ms23 ms24 ms25 ms27 mc27 vdd fa
X139_fa ms26 ms27 0 ms28 mc28 vdd fa
X140_fa pp1_7 pp2_6 pp3_5 ms29 mc29 vdd fa
X141_fa pp4_4 pp5_3 pp6_2 ms30 mc30 vdd fa
X142_fa pp7_1 vdd mc22 ms31 mc31 vdd fa
X143_fa mc23 mc24 mc25 ms32 mc32 vdd fa
X144_fa mc26 mc27 mc28 ms33 mc33 vdd fa
X145_fa ms29 ms30 ms31 ms34 mc34 vdd fa
X146_fa ms32 ms33 ms34 ms35 mc35 vdd fa
X147_fa pp2_7 pp3_6 pp4_5 ms36 mc36 vdd fa
X148_fa pp5_4 pp6_3 pp7_2 ms37 mc37 vdd fa
X149_fa mc29 mc30 mc31 ms38 mc38 vdd fa
X150_fa mc32 mc33 mc34 ms39 mc39 vdd fa
X151_fa mc35 ms36 ms37 ms40 mc40 vdd fa
X152_fa ms38 ms39 ms40 ms41 mc41 vdd fa
X153_fa pp3_7 pp4_6 pp5_5 ms42 mc42 vdd fa
X154_fa pp6_4 pp7_3 mc36 ms43 mc43 vdd fa
X155_fa mc37 mc38 mc39 ms44 mc44 vdd fa
X156_fa mc40 mc41 ms42 ms45 mc45 vdd fa
X157_fa ms43 ms44 ms45 ms46 mc46 vdd fa
X158_fa pp4_7 pp5_6 pp6_5 ms47 mc47 vdd fa
X159_fa pp7_4 mc42 mc43 ms48 mc48 vdd fa
X160_fa mc44 mc45 mc46 ms49 mc49 vdd fa
X161_fa ms47 ms48 ms49 ms50 mc50 vdd fa
X162_fa pp5_7 pp6_6 pp7_5 ms51 mc51 vdd fa
X163_fa mc47 mc48 mc49 ms52 mc52 vdd fa
X164_fa mc50 ms51 ms52 ms53 mc53 vdd fa
X165_fa pp6_7 pp7_6 mc51 ms54 mc54 vdd fa
X166_fa mc52 mc53 ms54 ms55 mc55 vdd fa
X167_fa pp7_7 mc54 mc55 ms56 mc56 vdd fa
X168_fa vdd mc56 0 ms57 mc57 vdd fa
X169_fa s_in0 pp0_0 0 sum0 c0 vdd fa
X170_dff sum0 s_out0 clk clkb vdd dff
X171_fa s_in1 ms1 c0 sum1 c1 vdd fa
X172_dff sum1 s_out1 clk clkb vdd dff
X173_fa s_in2 ms3 c1 sum2 c2 vdd fa
X174_dff sum2 s_out2 clk clkb vdd dff
X175_fa s_in3 ms6 c2 sum3 c3 vdd fa
X176_dff sum3 s_out3 clk clkb vdd dff
X177_fa s_in4 ms10 c3 sum4 c4 vdd fa
X178_dff sum4 s_out4 clk clkb vdd dff
X179_fa s_in5 ms15 c4 sum5 c5 vdd fa
X180_dff sum5 s_out5 clk clkb vdd dff
X181_fa s_in6 ms21 c5 sum6 c6 vdd fa
X182_dff sum6 s_out6 clk clkb vdd dff
X183_fa s_in7 ms28 c6 sum7 c7 vdd fa
X184_dff sum7 s_out7 clk clkb vdd dff
X185_fa s_in8 ms35 c7 sum8 c8 vdd fa
X186_dff sum8 s_out8 clk clkb vdd dff
X187_fa s_in9 ms41 c8 sum9 c9 vdd fa
X188_dff sum9 s_out9 clk clkb vdd dff
X189_fa s_in10 ms46 c9 sum10 c10 vdd fa
X190_dff sum10 s_out10 clk clkb vdd dff
X191_fa s_in11 ms50 c10 sum11 c11 vdd fa
X192_dff sum11 s_out11 clk clkb vdd dff
X193_fa s_in12 ms53 c11 sum12 c12 vdd fa
X194_dff sum12 s_out12 clk clkb vdd dff
X195_fa s_in13 ms55 c12 sum13 c13 vdd fa
X196_dff sum13 s_out13 clk clkb vdd dff
X197_fa s_in14 ms56 c13 sum14 c14 vdd fa
X198_dff sum14 s_out14 clk clkb vdd dff
X199_fa s_in15 ms57 c14 sum15 c15 vdd fa
X200_dff sum15 s_out15 clk clkb vdd dff
X201_fa s_in16 ms57 c15 sum16 c16 vdd fa
X202_dff sum16 s_out16 clk clkb vdd dff
X203_fa s_in17 ms57 c16 sum17 c17 vdd fa
X204_dff sum17 s_out17 clk clkb vdd dff
X205_fa s_in18 ms57 c17 sum18 c18 vdd fa
X206_dff sum18 s_out18 clk clkb vdd dff
X207_fa s_in19 ms57 c18 sum19 c19 vdd fa
X208_dff sum19 s_out19 clk clkb vdd dff
X209_fa s_in20 ms57 c19 sum20 c20 vdd fa
X210_dff sum20 s_out20 clk clkb vdd dff
X211_fa s_in21 ms57 c20 sum21 c21 vdd fa
X212_dff sum21 s_out21 clk clkb vdd dff
X213_fa s_in22 ms57 c21 sum22 c22 vdd fa
X214_dff sum22 s_out22 clk clkb vdd dff
X215_fa s_in23 ms57 c22 sum23 c23 vdd fa
X216_dff sum23 s_out23 clk clkb vdd dff
X217_fa s_in24 ms57 c23 sum24 c24 vdd fa
X218_dff sum24 s_out24 clk clkb vdd dff
X219_fa s_in25 ms57 c24 sum25 c25 vdd fa
X220_dff sum25 s_out25 clk clkb vdd dff
X221_fa s_in26 ms57 c25 sum26 c26 vdd fa
X222_dff sum26 s_out26 clk clkb vdd dff
X223_fa s_in27 ms57 c26 sum27 c27 vdd fa
X224_dff sum27 s_out27 clk clkb vdd dff
X225_fa s_in28 ms57 c27 sum28 c28 vdd fa
X226_dff sum28 s_out28 clk clkb vdd dff
X227_fa s_in29 ms57 c28 sum29 c29 vdd fa
X228_dff sum29 s_out29 clk clkb vdd dff
X229_fa s_in30 ms57 c29 sum30 c30 vdd fa
X230_dff sum30 s_out30 clk clkb vdd dff
X231_fa s_in31 ms57 c30 sum31 c31 vdd fa
X232_dff sum31 s_out31 clk clkb vdd dff

* ---------- test bench: 8 clock cycles ----------
Vdd vdd 0 1.8
Vclk clk 0 PULSE(0 1.8 20n 0.1n 0.1n 19.9n 40n)
Vrst rst 0 PWL(0 1.8 40n 1.8 40.1n 0.0)
Vshift shift 0 PWL(0 0.0 40n 0.0 40.1n 1.8 80n 1.8 80.1n 0.0 160n 0.0 160.1n 1.8 200n 1.8 200.1n 0.0)
Vw_in0 w_in0 0 PWL(0 0.0 40n 0.0 40.1n 1.8 80n 1.8 80.1n 0.0)
Vw_in1 w_in1 0 PWL(0 0.0)
Vw_in2 w_in2 0 PWL(0 0.0)
Vw_in3 w_in3 0 PWL(0 0.0 40n 0.0 40.1n 1.8 80n 1.8 80.1n 0.0)
Vw_in4 w_in4 0 PWL(0 0.0 40n 0.0 40.1n 1.8 80n 1.8 80.1n 0.0)
Vw_in5 w_in5 0 PWL(0 0.0 40n 0.0 40.1n 1.8 80n 1.8 80.1n 0.0)
Vw_in6 w_in6 0 PWL(0 0.0 40n 0.0 40.1n 1.8 80n 1.8 80.1n 0.0)
Vw_in7 w_in7 0 PWL(0 0.0 40n 0.0 40.1n 1.8 80n 1.8 80.1n 0.0 160n 0.0 160.1n 1.8 200n 1.8 200.1n 0.0)
Vv_in v_in 0 PWL(0 0.0 80n 0.0 80.1n 1.8)
Vsw_in sw_in 0 PWL(0 0.0 80n 0.0 80.1n 1.8 120n 1.8 120.1n 0.0 200n 0.0 200.1n 1.8 240n 1.8 240.1n 0.0)
Va_in0 a_in0 0 PWL(0 0.0 80n 0.0 80.1n 1.8 120n 1.8 120.1n 0.0 160n 0.0 160.1n 1.8 200n 1.8 200.1n 0.0 240n 0.0 240.1n 1.8)
Va_in1 a_in1 0 PWL(0 0.0 160n 0.0 160.1n 1.8 200n 1.8 200.1n 0.0 240n 0.0 240.1n 1.8)
Va_in2 a_in2 0 PWL(0 0.0 80n 0.0 80.1n 1.8 120n 1.8 120.1n 0.0 160n 0.0 160.1n 1.8 200n 1.8 200.1n 0.0 280n 0.0 280.1n 1.8)
Va_in3 a_in3 0 PWL(0 0.0 160n 0.0 160.1n 1.8 200n 1.8 200.1n 0.0 280n 0.0 280.1n 1.8)
Va_in4 a_in4 0 PWL(0 0.0 160n 0.0 160.1n 1.8 200n 1.8 200.1n 0.0 280n 0.0 280.1n 1.8)
Va_in5 a_in5 0 PWL(0 0.0 160n 0.0 160.1n 1.8 200n 1.8 200.1n 0.0 280n 0.0 280.1n 1.8)
Va_in6 a_in6 0 PWL(0 0.0 160n 0.0 160.1n 1.8 200n 1.8 200.1n 0.0 280n 0.0 280.1n 1.8)
Va_in7 a_in7 0 PWL(0 0.0 120n 0.0 120.1n 1.8 160n 1.8 160.1n 0.0 200n 0.0 200.1n 1.8 240n 1.8 240.1n 0.0 280n 0.0 280.1n 1.8)
Vs_in0 s_in0 0 PWL(0 0.0 240n 0.0 240.1n 1.8)
Vs_in1 s_in1 0 PWL(0 0.0 240n 0.0 240.1n 1.8)
Vs_in2 s_in2 0 PWL(0 0.0 80n 0.0 80.1n 1.8 120n 1.8 120.1n 0.0 280n 0.0 280.1n 1.8)
Vs_in3 s_in3 0 PWL(0 0.0 120n 0.0 120.1n 1.8 160n 1.8 160.1n 0.0 240n 0.0 240.1n 1.8)
Vs_in4 s_in4 0 PWL(0 0.0 120n 0.0 120.1n 1.8 160n 1.8 160.1n 0.0 240n 0.0 240.1n 1.8)
Vs_in5 s_in5 0 PWL(0 0.0 80n 0.0 80.1n 1.8 120n 1.8 120.1n 0.0 240n 0.0 240.1n 1.8)
Vs_in6 s_in6 0 PWL(0 0.0 80n 0.0 80.1n 1.8 120n 1.8 120.1n 0.0 240n 0.0 240.1n 1.8)
Vs_in7 s_in7 0 PWL(0 0.0 240n 0.0 240.1n 1.8)
Vs_in8 s_in8 0 PWL(0 0.0 240n 0.0 240.1n 1.8)
Vs_in9 s_in9 0 PWL(0 0.0 240n 0.0 240.1n 1.8)
Vs_in10 s_in10 0 PWL(0 0.0 120n 0.0 120.1n 1.8 160n 1.8 160.1n 0.0 200n 0.0 200.1n 1.8)
Vs_in11 s_in11 0 PWL(0 0.0 120n 0.0 120.1n 1.8 160n 1.8 160.1n 0.0 240n 0.0 240.1n 1.8)
Vs_in12 s_in12 0 PWL(0 0.0 120n 0.0 120.1n 1.8 160n 1.8 160.1n 0.0 200n 0.0 200.1n 1.8)
Vs_in13 s_in13 0 PWL(0 0.0 120n 0.0 120.1n 1.8 160n 1.8 160.1n 0.0 240n 0.0 240.1n 1.8)
Vs_in14 s_in14 0 PWL(0 0.0 120n 0.0 120.1n 1.8 160n 1.8 160.1n 0.0 240n 0.0 240.1n 1.8)
Vs_in15 s_in15 0 PWL(0 0.0 120n 0.0 120.1n 1.8 160n 1.8 160.1n 0.0 200n 0.0 200.1n 1.8)
Vs_in16 s_in16 0 PWL(0 0.0 120n 0.0 120.1n 1.8 160n 1.8 160.1n 0.0 200n 0.0 200.1n 1.8)
Vs_in17 s_in17 0 PWL(0 0.0 120n 0.0 120.1n 1.8 160n 1.8 160.1n 0.0 240n 0.0 240.1n 1.8)
Vs_in18 s_in18 0 PWL(0 0.0 120n 0.0 120.1n 1.8 160n 1.8 160.1n 0.0 200n 0.0 200.1n 1.8)
Vs_in19 s_in19 0 PWL(0 0.0 120n 0.0 120.1n 1.8 160n 1.8 160.1n 0.0 240n 0.0 240.1n 1.8)
Vs_in20 s_in20 0 PWL(0 0.0 120n 0.0 120.1n 1.8 160n 1.8 160.1n 0.0 200n 0.0 200.1n 1.8)
Vs_in21 s_in21 0 PWL(0 0.0 120n 0.0 120.1n 1.8 160n 1.8 160.1n 0.0 200n 0.0 200.1n 1.8)
Vs_in22 s_in22 0 PWL(0 0.0 120n 0.0 120.1n 1.8 160n 1.8 160.1n 0.0 240n 0.0 240.1n 1.8)
Vs_in23 s_in23 0 PWL(0 0.0 120n 0.0 120.1n 1.8 160n 1.8 160.1n 0.0 240n 0.0 240.1n 1.8)
Vs_in24 s_in24 0 PWL(0 0.0 120n 0.0 120.1n 1.8 160n 1.8 160.1n 0.0 200n 0.0 200.1n 1.8)
Vs_in25 s_in25 0 PWL(0 0.0 120n 0.0 120.1n 1.8 160n 1.8 160.1n 0.0 200n 0.0 200.1n 1.8)
Vs_in26 s_in26 0 PWL(0 0.0 120n 0.0 120.1n 1.8 160n 1.8 160.1n 0.0 200n 0.0 200.1n 1.8)
Vs_in27 s_in27 0 PWL(0 0.0 120n 0.0 120.1n 1.8 160n 1.8 160.1n 0.0 240n 0.0 240.1n 1.8)
Vs_in28 s_in28 0 PWL(0 0.0 120n 0.0 120.1n 1.8 160n 1.8 160.1n 0.0 200n 0.0 200.1n 1.8)
Vs_in29 s_in29 0 PWL(0 0.0 120n 0.0 120.1n 1.8 160n 1.8 160.1n 0.0 200n 0.0 200.1n 1.8)
Vs_in30 s_in30 0 PWL(0 0.0 120n 0.0 120.1n 1.8 160n 1.8 160.1n 0.0 200n 0.0 200.1n 1.8)
Vs_in31 s_in31 0 PWL(0 0.0 120n 0.0 120.1n 1.8 160n 1.8 160.1n 0.0 240n 0.0 240.1n 1.8)

.options klu method=gear reltol=0.01 abstol=1n vntol=1m cshunt=0.5f rshunt=1e12 itl4=100
.save v(v_out) v(sw_out) v(a_out0) v(a_out1) v(a_out2) v(a_out3) v(a_out4) v(a_out5) v(a_out6) v(a_out7) v(w_out0) v(w_out1) v(w_out2) v(w_out3) v(w_out4) v(w_out5) v(w_out6) v(w_out7) v(s_out0) v(s_out1) v(s_out2) v(s_out3) v(s_out4) v(s_out5) v(s_out6) v(s_out7) v(s_out8) v(s_out9) v(s_out10) v(s_out11) v(s_out12) v(s_out13) v(s_out14) v(s_out15) v(s_out16) v(s_out17) v(s_out18) v(s_out19) v(s_out20) v(s_out21) v(s_out22) v(s_out23) v(s_out24) v(s_out25) v(s_out26) v(s_out27) v(s_out28) v(s_out29) v(s_out30) v(s_out31)
.control
tran 0.2n 320n
set filetype=ascii
wrdata out.txt v(v_out) v(sw_out) v(a_out0) v(a_out1) v(a_out2) v(a_out3) v(a_out4) v(a_out5) v(a_out6) v(a_out7) v(w_out0) v(w_out1) v(w_out2) v(w_out3) v(w_out4) v(w_out5) v(w_out6) v(w_out7) v(s_out0) v(s_out1) v(s_out2) v(s_out3) v(s_out4) v(s_out5) v(s_out6) v(s_out7) v(s_out8) v(s_out9) v(s_out10) v(s_out11) v(s_out12) v(s_out13) v(s_out14) v(s_out15) v(s_out16) v(s_out17) v(s_out18) v(s_out19) v(s_out20) v(s_out21) v(s_out22) v(s_out23) v(s_out24) v(s_out25) v(s_out26) v(s_out27) v(s_out28) v(s_out29) v(s_out30) v(s_out31)
.endc
.end
