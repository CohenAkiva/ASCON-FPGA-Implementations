`default_nettype none
// Measurement-only derivative of Shlomo Abrams' tt_um_ascon.v.
// Upstream: 1660c3c3c377fb716d26f594bf8e45191114b750.
// The upstream wrapper remains untouched in rtl/interfaces. Core, round,
// write synchronizer, shared data buffer and cryptographic sequencing unchanged.
// New read map: 0x11..14 core last latency, 0x15..18 core last active,
// 0x19..1C core total active, 0x1D ID=A5, 0x1E version=1,
// 0x36..39 last command cycles, 0x3A..3D total command cycles.
// Canonical tag 0x20..2F is unchanged; 0x36..3D repurpose the tag mirror.
// Status bit 6 = measurement busy, lower six bits retain original meaning.

/**
 * ============================================================================
 * Tiny Tapeout Top-Level Module: tt_um_ascon
 * ============================================================================
 * 
 * ============================================================================
 * PIN & MEMORY MAP (uio_in = {unused, write_raw, read_tag, bank, byte_addr[3:0]})
 * ============================================================================
 * 
 *  read_tag | bank | byte_addr | Access | Description
 * ----------+------+-----------+--------+-------------------------------------
 *     0     |  0   | 0x0 - 0xF | R / W  | 128-bit Shared Buffer (16 Bytes)
 *           |      |           |        |   WRITE: Nonce, Key, AD, PT
 *           |      |           |        |   READ : Ciphertext (CT)
 *           |      |           |        |   Byte 0  (byte_addr=0)  = LSB [7:0]
 *           |      |           |        |   Byte 15 (byte_addr=15) = MSB [127:120]
 * ----------+------+-----------+--------+-------------------------------------
 *     0     |  1   | 0x0       | R / W  | Control & Status Register (0x10)
 *           |      |           |        |
 *           |      |           | WRITE  | Core Control:
 *           |      |           |        |   bit[0]   : load (1-cycle pulse)
 *           |      |           |        |   bit[1]   : last (1 = last block of AD/PT)
 *           |      |           |        |   bit[5:2] : data_length (0..15 bytes)
 *           |      |           |        |   bit[6]   : ad_empty (1 = skip AD phase)
 *           |      |           |        |   bit[7]   : unused
 *           |      |           |        |
 *           |      |           | READ   | Core Status:
 *           |      |           |        |   bit[0]   : ready_for_nonce
 *           |      |           |        |   bit[1]   : ready_for_key
 *           |      |           |        |   bit[2]   : ready_for_ad
 *           |      |           |        |   bit[3]   : ready_for_pt
 *           |      |           |        |   bit[4]   : ct_ready (CT in buffer)
 *           |      |           |        |   bit[5]   : finish_reg (Tag ready!)
 *           |      |           |        |   bit[6]   : measurement busy; bit[7] = 0
 * ----------+------+-----------+--------+-------------------------------------
 *     1     |  X   | 0x0 - 0xF | R-only | 128-bit Authentication Tag (T)
 *           |      |           |        |   Byte 0  (byte_addr=0)  = LSB [7:0]
 *           |      |           |        |   Byte 15 (byte_addr=15) = MSB [127:120]
 * ============================================================================
 */

module tt_um_ascon_performance (
    input  wire [7:0] ui_in,    // Dedicated inputs  : Write Data Bus [7:0]
    output wire [7:0] uo_out,   // Dedicated outputs : Read Data Bus  [7:0]
    input  wire [7:0] uio_in,   // Bidirectional in  : {unused, write_raw, read_tag, bank, byte_addr[3:0]}
    output wire [7:0] uio_out,  // Bidirectional out : Unused (tied to 0)
    output wire [7:0] uio_oe,   // Pin direction ctrl: Unused (all inputs)
    input  wire       ena,      // Tiny Tapeout enable (always 1)
    input  wire       clk,      // System clock
    input  wire       rst_n     // Active-low asynchronous reset
);

    // ========================================================================
    // 1. Pin Configuration & Unpacking
    // ========================================================================
    // Configure bidirectional pins as dedicated inputs
    assign uio_oe  = 8'b00000000;
    assign uio_out = 8'b00000000;

    // Unpack IO pins
    wire [3:0] byte_addr    = uio_in[3:0];  // Byte offset (0..15)
    wire bank               = uio_in[4];    // Memory bank selection (0: Buffer, 1: Control)
    wire read_tag           = uio_in[5];    // Tag read strobe from host
    wire write_raw          = uio_in[6];    // Raw write strobe from host

    // Output assignment
    reg [7:0] rdata;
    assign uo_out = rdata;

    wire _unused = &{ena, 1'b0, uio_in[7]}; // Avoid unused signal warnings

    // ========================================================================
    // 2. Host Write Synchronizer (Input Stage)
    // ========================================================================
    // Double-flop synchronizer + edge detector to generate 1-cycle write pulse
    reg w_sync1, w_sync2, w_prev;
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            w_sync1 <= 1'b0;
            w_sync2 <= 1'b0;
            w_prev  <= 1'b0;
        end else begin
            w_sync1 <= write_raw;
            w_sync2 <= w_sync1;
            w_prev  <= w_sync2;
        end
    end
    wire write_pulse = (w_sync2 == 1'b1) && (w_prev == 1'b0);

    // ========================================================================
    // 3. Registers & Internal Wires
    // ========================================================================
    
    // Shared 128-bit data buffer (for associated data, plaintext and ciphertext)
    reg [127:0] buffer;

    // Host-controlled registers to core
    reg       load;
    reg       last;
    reg [3:0] data_length;
    reg       ad_empty;

    // Sticky status flags for host polling
    reg ct_ready;
    reg finish_reg;

    // Output wires from Ascon core
    wire [127:0] ct;
    wire [127:0] t;
    wire         finish;
    wire         ct_valid;
    wire         ready_for_nonce;
    wire         ready_for_key;
    wire         ready_for_ad;
    wire         ready_for_pt;

    // ========================================================================
    // 4. Ascon Core Instantiation
    // ========================================================================
    ascon_core u_ascon_core (
        .clk            (clk),
        .reset_n        (rst_n),
        .data_in        (buffer),
        .load           (load),
        .last           (last),
        .data_length    (data_length),
        .ad_empty       (ad_empty),
        .ct             (ct),
        .t              (t),
        .finish         (finish),
        .ct_valid       (ct_valid),
        .ready_for_nonce(ready_for_nonce),
        .ready_for_key  (ready_for_key),
        .ready_for_ad   (ready_for_ad),
        .ready_for_pt   (ready_for_pt)
    );

    // Measurement taps only: no feedback into the original datapath.
    // Dispatch is the synchronized control-write edge; the core consumes
    // load/ad_empty on the next edge. A command completes at the first edge
    // after acceptance where any ready flag is asserted again. Even nonce
    // and AD-skip (ready->ready without a busy state) are counted correctly.
    wire any_ready = ready_for_nonce | ready_for_key | ready_for_ad | ready_for_pt;
    wire ctrl_write = write_pulse && !read_tag && bank && (byte_addr == 4'h0);
    reg command_running, core_pending;
    wire cmd_start = !command_running && ctrl_write &&
        ((ui_in[0] && any_ready) || (ui_in[6] && ready_for_ad));
    wire transaction_reset = cmd_start && ui_in[0] && ready_for_nonce;
    wire core_start = command_running && !core_pending &&
        ((load && any_ready) || (ad_empty && ready_for_ad));
    wire core_stop = core_pending && any_ready;
    wire core_busy = !any_ready;

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            command_running <= 1'b0;
            core_pending <= 1'b0;
        end else begin
            if (cmd_start)
                command_running <= 1'b1;
            else if (core_stop)
                command_running <= 1'b0;
            if (core_start)
                core_pending <= 1'b1;
            else if (core_stop)
                core_pending <= 1'b0;
        end
    end

    wire [31:0] last_cycles, total_cycles;
    wire [31:0] core_last_latency, core_last_active, core_total_active;
    ascon_performance_monitor u_performance_monitor (
        .clk(clk), .rst_n(rst_n),
        .cmd_start(cmd_start), .cmd_active(command_running), .cmd_stop(core_stop),
        .transaction_reset(transaction_reset),
        .core_start(core_start), .core_busy(core_busy), .core_stop(core_stop),
        .core_reset(transaction_reset),
        .last_cycles(last_cycles), .total_cycles(total_cycles),
        .core_last_latency(core_last_latency), .core_last_active(core_last_active),
        .core_total_active(core_total_active)
    );

    // ========================================================================
    // 5. Synchronous Updates (Host Writes & Core Events)
    // ========================================================================
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            buffer      <= 128'b0;
            load        <= 1'b0;
            last        <= 1'b0;
            data_length <= 4'd0;
            ad_empty    <= 1'b0;
            ct_ready    <= 1'b0;
            finish_reg  <= 1'b0;
        end else begin
            // ----------------------------------------------------------------
            // Core Hardware Events (Highest priority for capturing core results)
            // ----------------------------------------------------------------
            if (ct_valid) begin
                buffer   <= ct;       // Capture ciphertext block into buffer
                ct_ready <= 1'b1;     // Notify host that ciphertext is ready
            end

            if (finish) begin
                finish_reg <= 1'b1;   // Latch finished flag (Tag is ready)
            end

            // ----------------------------------------------------------------
            // Host Write Processing
            // ----------------------------------------------------------------
            if (write_pulse && !read_tag) begin
                case (bank)
                    1'b0: begin
                        // 0x00 - 0x0F: Write individual byte into 128-bit buffer
                        buffer[byte_addr*8 +: 8] <= ui_in;
                    end

                    1'b1: begin
                        if (byte_addr == 4'h0) begin // 0x10: Write control flags into Ascon core
                            load        <= ui_in[0];
                            last        <= ui_in[1];
                            data_length <= ui_in[5:2];
                            ad_empty    <= ui_in[6];

                            // Auto-clear flags when starting corresponding operations
                            if (ui_in[0] && ready_for_nonce) begin
                                finish_reg <= 1'b0; // Starting new packet
                            end
                            if (ui_in[0] && ready_for_pt) begin
                                ct_ready   <= 1'b0; // Loading new plaintext block
                            end
                        end
                    end
                endcase
            end else begin
                // Clear single-cycle trigger pulses when no write occurs
                load     <= 1'b0;
                ad_empty <= 1'b0;
            end
        end
    end

    // ========================================================================
    // 6. Host Read Multiplexer (Combinational Output Stage)
    // =====================================================================    ===
    wire [127:0] ct_or_tag      = read_tag ? t : buffer;
    wire   [7:0] ct_or_tag_byte = ct_or_tag[byte_addr*8 +: 8];

    always @(*) begin
        case ({read_tag, bank, byte_addr})
            6'h11: rdata = core_last_latency[7:0];
            6'h12: rdata = core_last_latency[15:8];
            6'h13: rdata = core_last_latency[23:16];
            6'h14: rdata = core_last_latency[31:24];
            6'h15: rdata = core_last_active[7:0];
            6'h16: rdata = core_last_active[15:8];
            6'h17: rdata = core_last_active[23:16];
            6'h18: rdata = core_last_active[31:24];
            6'h19: rdata = core_total_active[7:0];
            6'h1A: rdata = core_total_active[15:8];
            6'h1B: rdata = core_total_active[23:16];
            6'h1C: rdata = core_total_active[31:24];
            6'h36: rdata = last_cycles[7:0];
            6'h37: rdata = last_cycles[15:8];
            6'h38: rdata = last_cycles[23:16];
            6'h39: rdata = last_cycles[31:24];
            6'h3A: rdata = total_cycles[7:0];
            6'h3B: rdata = total_cycles[15:8];
            6'h3C: rdata = total_cycles[23:16];
            6'h3D: rdata = total_cycles[31:24];
            6'h1D: rdata = 8'hA5;
            6'h1E: rdata = 8'h01;
            default: begin
        case ({read_tag, bank})
            2'b00: begin
                // read_tag = 0, bank = 0 (0x00 - 0x0F): Read Ciphertext from buffer
                rdata = ct_or_tag_byte;
            end

            2'b01: begin
                // read_tag = 0, bank = 1 (0x10): Read status register
                if (byte_addr == 4'h0) begin
                    rdata = {1'b0, command_running, finish_reg, ct_ready, ready_for_pt, ready_for_ad, ready_for_key, ready_for_nonce};
                end else begin
                    rdata = 8'h00;
                end
            end

            2'b10, 2'b11: begin
                // read_tag = 1: Read 128-bit Authentication Tag
                rdata = ct_or_tag_byte;
            end

            default: begin
                rdata = 8'h00;
            end
        endcase
            end
        endcase
    end

endmodule
`default_nettype wire
