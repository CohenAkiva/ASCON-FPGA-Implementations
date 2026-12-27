`timescale 1ns/1ps
// Measurement-only sibling of the full KAT regression; official RTL is the oracle.
// Same 1089 vectors, byte values and ordering as tb_wrapper_v2_full.vhd.
// Independent expected ciphertext/tag; no use of DUT internal state.
module tb_asic_wrapper_performance;
  localparam integer CLK_PERIOD_NS = 10;
  localparam integer EXPECTED_CASES = 1089;
  localparam integer STATUS_TIMEOUT = 500;
  localparam logic [5:0] CTRL_STATUS = 6'h10;
  localparam logic [7:0] READY_NONCE = 8'h01;
  localparam logic [7:0] READY_KEY   = 8'h02;
  localparam logic [7:0] READY_AD    = 8'h04;
  localparam logic [7:0] READY_PT    = 8'h08;
  localparam logic [7:0] CT_READY    = 8'h10;
  localparam logic [7:0] FINISHED    = 8'h20;
  localparam string KEY_HEX   = "000102030405060708090A0B0C0D0E0F";
  localparam string NONCE_HEX = "101112131415161718191A1B1C1D1E1F";

  logic clk = 1'b0;
  logic rst_n = 1'b0;
  logic [7:0] ui_in = 8'h00;
  logic [7:0] uio_in = 8'h00;
  wire [7:0] uo_out, uio_out, uio_oe;
  tt_um_ascon_performance dut (
    .clk(clk), .rst_n(rst_n), .ena(1'b1),
    .ui_in(ui_in), .uo_out(uo_out), .uio_in(uio_in),
    .uio_out(uio_out), .uio_oe(uio_oe)
  );
  // Lockstep comparison: send identical traffic to unmodified official wrapper.
  wire [7:0] original_out;
  tt_um_ascon original_dut (
    .clk(clk), .rst_n(rst_n), .ena(1'b1),
    .ui_in(ui_in), .uo_out(original_out), .uio_in(uio_in),
    .uio_out(), .uio_oe()
  );
  localparam logic [5:0] LAST_CYCLES = 6'h36, TOTAL_CYCLES = 6'h3A;
  localparam logic [5:0] CORE_LAST_LATENCY = 6'h11, CORE_LAST_ACTIVE = 6'h15,
                         CORE_TOTAL_ACTIVE = 6'h19;
  integer init_cycles, ad_cycles, pt_cycles, core_cycles;
  integer csv_fd;
  string csv_path;
  always #(CLK_PERIOD_NS/2) clk = ~clk;

  integer case_count = 0;
  integer pass_count = 0;
  integer fail_count = 0;
  integer ct_fail_count = 0;
  integer tag_fail_count = 0;
  integer protocol_fail_count = 0;
  integer reset_recoveries = 0;
  logic [7:0] last_status;

  function automatic integer hex_nibble(input byte c);
    if ((c >= 8'h30) && (c <= 8'h39)) return c - 8'h30;
    if ((c >= 8'h41) && (c <= 8'h46)) return c - 8'h41 + 10;
    if ((c >= 8'h61) && (c <= 8'h66)) return c - 8'h61 + 10;
    return -1;
  endfunction

  function automatic logic [7:0] hex_byte(input string s, input integer i);
    integer hi, lo;
    if ((i < 0) || (2*i+1 >= s.len())) begin
      $fatal(1, "KAT hex_byte index out of range: %0d", i);
      return 8'hxx;
    end
    hi = hex_nibble(s[2*i]);
    lo = hex_nibble(s[2*i+1]);
    if ((hi < 0) || (lo < 0)) begin
      $fatal(1, "Invalid KAT hexadecimal data at byte %0d", i);
      return 8'hxx;
    end
    return (hi*16 + lo);
  endfunction

  // The three-bit write synchronizer/edge detector needs stable address/data
  // until the write pulse has been consumed. Drive on falling clock edges.
  task automatic wr(input logic [5:0] addr, input logic [7:0] value);
    @(negedge clk);
    ui_in = value;
    uio_in = {2'b00, addr};
    repeat (2) @(negedge clk);
    uio_in[6] = 1'b1;
    repeat (4) @(negedge clk);
    uio_in[6] = 1'b0;
    repeat (4) @(negedge clk);
  endtask

  // Reads are combinational in the original RTL; there is no read strobe.
  task automatic rd(input logic [5:0] addr, output logic [7:0] value);
    @(negedge clk);
    uio_in = {2'b00, addr};
    #1;
    value = uo_out;
    if (addr == CTRL_STATUS) begin
      if (value[5:0] !== original_out[5:0])
        $fatal(1, "Status changed relative to official RTL");
    end else if ((addr < 6'h10) || ((addr >= 6'h20) && (addr < 6'h30))) begin
      if (value !== original_out)
        $fatal(1, "Canonical read differs from official RTL: addr=%h", addr);
    end
    @(negedge clk);
  endtask

  task automatic reset_dut;
    @(negedge clk);
    rst_n = 1'b0;
    ui_in = 8'h00;
    uio_in = 8'h00;
    repeat (5) @(negedge clk);
    rst_n = 1'b1;
    repeat (10) @(negedge clk);
  endtask

  task automatic wait_status(input logic [7:0] mask,
                             output bit ok);
    logic [7:0] status;
    ok = 1'b0;
    for (integer poll = 0; poll < STATUS_TIMEOUT; poll++) begin
      rd(CTRL_STATUS, status);
      last_status = status;
      if (((status & mask) === mask) && (status[6] === 1'b0)) begin
        ok = 1'b1;
        return;
      end
    end
    $display("  TIMEOUT status_mask=0x%02h last_status=0x%02h", mask, last_status);
  endtask

  // Read latched 32-bit counters in the same byte order as Akiva Performance.
  task automatic rd_u32(input logic [5:0] base, output logic [31:0] value);
    logic [7:0] b;
    for (integer j=0; j<4; j++) begin
      rd(base+j, b);
      value[8*j +: 8] = b;
    end
  endtask

  task automatic check_last(input integer expected_cmd, input integer expected_core,
                            inout integer phase_sum);
    logic [31:0] n, elapsed, active;
    rd_u32(LAST_CYCLES, n);
    rd_u32(CORE_LAST_LATENCY, elapsed);
    rd_u32(CORE_LAST_ACTIVE, active);
    if (n !== expected_cmd || elapsed !== expected_core || active !== expected_core)
      $fatal(1, "Count=%0d counter mismatch cmd=%0d/%0d core latency=%0d active=%0d expected=%0d",
             case_count, n, expected_cmd, elapsed, active, expected_core);
    phase_sum += n;
    core_cycles += active;
  endtask

  // Write all 16 bytes of the shared buffer. Never leave old data beyond n.
  task automatic write_block(input string s, input integer off, input integer n);
    logic [7:0] value;
    for (integer i = 0; i < 16; i++) begin
      if (i < n) value = hex_byte(s, off+i);
      else       value = 8'h00;
      wr(i[5:0], value);
    end
  endtask

  // Original control layout: bit0=load, bit1=last, bits5:2=length,
  // bit6=ad_empty. Length is meaningful for last partial (0..15 bytes).
  task automatic load_block(input integer n, input bit last);
    logic [7:0] ctrl;
    if ((n < 0) || (n > 16) || (last && n == 16))
      $fatal(1, "Invalid block: n=%0d last=%0d", n, last);
    ctrl = 8'h01;
    if (last) begin
      ctrl[1] = 1'b1;
      ctrl[5:2] = n[3:0];
    end
    wr(CTRL_STATUS, ctrl);
  endtask

  task automatic init_transaction(output bit ok);
    wait_status(READY_NONCE, ok);
    if (!ok) return;
    write_block(NONCE_HEX, 0, 16);
    wr(CTRL_STATUS, 8'h01);
    wait_status(READY_KEY, ok);
    if (!ok) return;
    check_last(1, 0, init_cycles);
    write_block(KEY_HEX, 0, 16);
    wr(CTRL_STATUS, 8'h01);
    wait_status(READY_AD, ok);
    if (ok) check_last(13, 12, init_cycles);
  endtask

  task automatic block_send_ad(input string ad, input integer off,
                               input integer n, input bit last,
                               output bit ok);
    wait_status(READY_AD, ok);
    if (!ok) return;
    write_block(ad, off, n);
    load_block(n, last);
    wait_status(last ? READY_PT : READY_AD, ok);
    if (ok) check_last(9, 8, ad_cycles);
  endtask

  task automatic block_send_pt(input string pt, input integer off,
                               input integer n, input bit last,
                               input string ct_tag, output bit ok,
                               inout bit ct_ok, inout string actual_ct,
                               inout integer first_ct_bad_byte);
    logic [7:0] value;
    wait_status(READY_PT, ok);
    if (!ok) return;
    write_block(pt, off, n);
    load_block(n, last);
    wait_status(CT_READY | (last ? FINISHED : READY_PT), ok);
    if (!ok) return;
    check_last(last ? 13 : 9, last ? 12 : 8, pt_cycles);
    for (integer i = 0; i < n; i++) begin
      rd(i[5:0], value);
      actual_ct = {actual_ct, $sformatf("%02h", value)};
      if (value !== hex_byte(ct_tag, off+i)) begin
        if (first_ct_bad_byte < 0) first_ct_bad_byte = off+i;
        ct_ok = 1'b0;
      end
    end
  endtask

  task automatic run_case(input integer id, input string ad, input string pt,
                          input string ct_tag);
    integer adlen, ptlen, off, n, first_ct_bad_byte, first_tag_bad_byte;
    bit ok, ct_ok, tag_ok, protocol_ok;
    logic [7:0] value;
    logic [31:0] measured_total, measured_core, idle_total;
    integer expected_total, expected_core;
    string actual_ct, actual_tag, expected_ct, expected_tag, failed_phase;

    if (id != case_count+1) $fatal(1, "Unexpected KAT Count=%0d", id);
    if ((ad.len()%2 != 0) || (pt.len()%2 != 0) ||
        (ct_tag.len() != pt.len()+32))
      $fatal(1, "Malformed KAT Count=%0d", id);
    adlen = ad.len()/2;
    ptlen = pt.len()/2;
    case_count++;
    init_cycles=0; ad_cycles=0; pt_cycles=0; core_cycles=0;
    ct_ok = 1'b1;
    tag_ok = 1'b1;
    protocol_ok = 1'b0;
    actual_ct = "";
    actual_tag = "";
    expected_ct = "";
    if (ptlen != 0) expected_ct = ct_tag.substr(0, 2*ptlen-1);
    expected_tag = ct_tag.substr(2*ptlen, 2*ptlen+31);
    first_ct_bad_byte = -1;
    first_tag_bad_byte = -1;

    begin : transaction
      failed_phase = "init";
      init_transaction(ok);
      if (!ok) disable transaction;

      failed_phase = "AD";
      if (adlen == 0) begin
        // No AD: skip the absorption phase (no padding block).
        wr(CTRL_STATUS, 8'h40);
        wait_status(READY_PT, ok);
        if (!ok) disable transaction;
        check_last(1, 0, init_cycles);
      end else begin
        off = 0;
        while (adlen-off >= 16) begin
          // Full AD blocks are non-last; a final 0-byte block supplies
          // padding when the AD length is a multiple of 16.
          block_send_ad(ad, off, 16, 1'b0, ok);
          if (!ok) disable transaction;
          off += 16;
        end
        block_send_ad(ad, off, adlen-off, 1'b1, ok);
        if (!ok) disable transaction;
      end

      failed_phase = "PT/CT";
      off = 0;
      while (ptlen-off >= 16) begin
        block_send_pt(pt, off, 16, 1'b0, ct_tag, ok,
                      ct_ok, actual_ct, first_ct_bad_byte);
        if (!ok) disable transaction;
        off += 16;
      end
      // Always send a last block, including empty plaintext or an aligned
      // message whose final full block has been processed above.
      n = ptlen-off;
      block_send_pt(pt, off, n, 1'b1, ct_tag, ok,
                    ct_ok, actual_ct, first_ct_bad_byte);
      if (!ok) disable transaction;

      failed_phase = "finish/tag";
      wait_status(FINISHED, ok);
      if (!ok) disable transaction;
      for (integer i = 0; i < 16; i++) begin
        rd(6'h20 + i[5:0], value);
        actual_tag = {actual_tag, $sformatf("%02h", value)};
        if (value !== hex_byte(ct_tag, ptlen+i)) begin
          if (first_tag_bad_byte < 0) first_tag_bad_byte = i;
          tag_ok = 1'b0;
        end
      end
      // Formula derives from accepted nonce/key, explicit AD padding/skip,
      // full PT blocks and final padded PT command; no GPIO waiting is counted.
      expected_total = 14 + ((adlen==0) ? 1 : 9*(adlen/16+1)) + 9*(ptlen/16) + 13;
      expected_core = 24 + ((adlen==0) ? 0 : 8*(adlen/16+1)) + 8*(ptlen/16);
      rd_u32(TOTAL_CYCLES, measured_total);
      rd_u32(CORE_TOTAL_ACTIVE, measured_core);
      if (measured_total !== expected_total ||
          measured_total !== init_cycles+ad_cycles+pt_cycles ||
          measured_core !== expected_core || measured_core !== core_cycles)
        $fatal(1, "Count=%0d cumulative counters wrong: total=%0d expected=%0d core=%0d expected=%0d",
               id, measured_total, expected_total, measured_core, expected_core);
      repeat (37) @(negedge clk);
      rd_u32(TOTAL_CYCLES, idle_total);
      if (idle_total !== measured_total) $fatal(1, "Idle clocks counted");
      protocol_ok = 1'b1;
    end

    if (!protocol_ok) begin
      fail_count++;
      protocol_fail_count++;
      $display("Count=%0d AD=%0d PT=%0d FAIL PROTOCOL phase=%s",
               id, adlen, ptlen, failed_phase);
      // Recover only after timeout, so normal completed transactions test
      // back-to-back operation without reset, just as the reference does.
      reset_recoveries++;
      reset_dut();
    end else if (ct_ok && tag_ok) begin
      pass_count++;
      $display("Count=%0d AD=%0d PT=%0d PASS INIT=%0d AD_CYC=%0d PT_CYC=%0d TOTAL=%0d CORE_ACTIVE=%0d",
               id, adlen, ptlen, init_cycles, ad_cycles, pt_cycles, measured_total, measured_core);
      $fdisplay(csv_fd, "%0d,%0d,%0d,True,%0d,%0d,%0d,%0d,%0d",
                id, adlen, ptlen, init_cycles, ad_cycles, pt_cycles, measured_total, measured_core);
    end else begin
      fail_count++;
      if (!ct_ok) ct_fail_count++;
      if (!tag_ok) tag_fail_count++;
      $display("Count=%0d AD=%0d PT=%0d FAIL CT_OK=%0d TAG_OK=%0d",
               id, adlen, ptlen, ct_ok, tag_ok);
      if (!ct_ok)
        $display("  CT first_bad_byte=%0d expected=%s actual=%s",
                 first_ct_bad_byte, expected_ct, actual_ct);
      if (!tag_ok)
        $display("  TAG first_bad_byte=%0d expected=%s actual=%s",
                 first_tag_bad_byte, expected_tag, actual_tag);
    end
  endtask

  initial begin
    logic [7:0] signature, version;
    logic [31:0] reset_total, reset_core;
    $display("ASIC-origin Performance: full NIST KAT + independent cycle checks");
    if (!$value$plusargs("CSV=%s", csv_path)) csv_path = "asic_performance_simulation.csv";
    csv_fd = $fopen(csv_path, "w");
    if (csv_fd == 0) $fatal(1, "Cannot open CSV %s", csv_path);
    $fdisplay(csv_fd, "count,ad_bytes,pt_bytes,passed,init_cycles,ad_cycles,pt_cycles,total_cycles,core_total_active");
    $display("Expected %0d vectors; clock period %0d ns", EXPECTED_CASES, CLK_PERIOD_NS);
    reset_dut();
    rd(6'h1D, signature); rd(6'h1E, version);
    if (signature !== 8'hA5 || version !== 8'h01)
      $fatal(1, "Wrong Performance ID/version");
    rd_u32(TOTAL_CYCLES, reset_total); rd_u32(CORE_TOTAL_ACTIVE, reset_core);
    if (reset_total !== 0 || reset_core !== 0) $fatal(1, "Reset counter failure");
`include "kat_vectors_full.svh"
    $display("==========================================================");
    $display("FINAL SUMMARY: %0d PASS, %0d FAIL, %0d EXECUTED; %0d KAT vectors selected",
             pass_count, fail_count, case_count, EXPECTED_CASES);
    $display("CT mismatch cases=%0d; TAG mismatch cases=%0d; protocol failures=%0d; reset recoveries=%0d",
             ct_fail_count, tag_fail_count, protocol_fail_count, reset_recoveries);
    // Check physical reset after many consecutive transactions.
    reset_dut();
    rd_u32(TOTAL_CYCLES, reset_total); rd_u32(CORE_TOTAL_ACTIVE, reset_core);
    if (reset_total !== 0 || reset_core !== 0) $fatal(1, "Reset did not clear totals");
    $fclose(csv_fd);
    if ((case_count == EXPECTED_CASES) && (pass_count == EXPECTED_CASES) && (fail_count == 0))
      $display("ALL 1089 ASIC PERFORMANCE KAT AND COUNTER CASES PASSED");
    else
      $fatal(1, "ASIC PERFORMANCE KAT SUITE FAILED");
    $display("==========================================================");
    $finish;
  end
endmodule
