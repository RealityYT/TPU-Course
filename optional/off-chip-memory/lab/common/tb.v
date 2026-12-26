// A memory with a delay of LATENCY cycles (plus up to JITTER more) that accepts
// a request in READY percent of cycles. Runs JOBS copies back to back.
`timescale 1ns/1ns
module tb;
  parameter MAX_OUT = 64, LATENCY = 40, JITTER = 0, READY = 100, JOBS = 20, FIXED_LEN = 0;
  reg clk = 0, rst = 1;
  always #5 clk = ~clk;
  reg start = 0, m_ready = 0, m_valid = 0;
  reg [15:0] src = 0, dst = 0, len = 0;
  reg [31:0] m_data = 0;
  wire m_req, b_we, done;
  wire [15:0] m_addr, b_addr;
  wire [31:0] b_data;
  dma #(.MAX_OUT(MAX_OUT)) dut(.clk(clk), .rst(rst), .start(start), .src(src), .dst(dst),
    .len(len), .m_req(m_req), .m_addr(m_addr), .m_ready(m_ready), .m_valid(m_valid),
    .m_data(m_data), .b_we(b_we), .b_addr(b_addr), .b_data(b_data), .done(done));

  function [31:0] content(input [15:0] a);
    content = {a ^ 16'h5a5a, a * 16'd40503};
  endfunction

  reg [15:0] q_addr [0:1023];
  integer    q_due  [0:1023];
  integer head = 0, tail = 0, now = 0, last_due = 0;
  integer job, i, cycles, wrong, writes, total_cycles, finished;
  reg written [0:65535];

  task fault(input [639:0] what);
    begin
      if (wrong < 3) $display("      job %0d cycle %0d: %0s", job, cycles, what);
      wrong = wrong + 1;
    end
  endtask

  // One clock cycle of the memory and the checks.
  task tick;
    begin
      m_ready = ($urandom % 100) < READY;
      if (head != tail && q_due[head % 1024] <= now) begin
        m_valid = 1; m_data = content(q_addr[head % 1024]); head = head + 1;
      end else begin
        m_valid = 0; m_data = 32'hdeadbeef;
      end
      #2;
      if (m_req === 1'b1 && m_ready) begin
        q_addr[tail % 1024] = m_addr;
        last_due = (now + LATENCY + (JITTER ? $urandom % (JITTER + 1) : 0) > last_due)
                 ? now + LATENCY + (JITTER ? $urandom % (JITTER + 1) : 0) : last_due + 1;
        q_due[tail % 1024] = last_due;
        tail = tail + 1;
        if (tail - head > MAX_OUT) fault("more than MAX_OUT requests outstanding");
      end
      if (b_we === 1'b1) begin
        if (b_addr < dst || b_addr >= dst + len) fault("write outside the block");
        else if (written[b_addr]) fault("word written twice");
        else if (b_data !== content(src + (b_addr - dst))) fault("wrong data");
        else begin written[b_addr] = 1; writes = writes + 1; end
      end
      @(posedge clk); #1;
      now = now + 1; cycles = cycles + 1;
    end
  endtask

  initial begin
    for (i = 0; i < 65536; i = i + 1) written[i] = 0;
    repeat (3) @(posedge clk);
    #1 rst = 0;
    wrong = 0; total_cycles = 0;
    for (job = 0; job < JOBS; job = job + 1) begin
      len = FIXED_LEN ? FIXED_LEN : 1 + $urandom % 200;
      src = $urandom % 30000; dst = $urandom % 30000;
      for (i = 0; i < len; i = i + 1) written[dst + i] = 0;
      writes = 0; cycles = 0; finished = 0;
      start = 1; tick; start = 0;
      while (!finished && cycles < 200000) begin
        if (done === 1'b1) finished = 1; else tick;
      end
      if (!finished) begin fault("never finished"); job = JOBS; end
      else if (writes != len) fault("done before every word was written");
      total_cycles = total_cycles + cycles;
    end
    $display("WRONG %0d CYCLES %0d", wrong, total_cycles);
    $finish;
  end
endmodule
