`default_nettype none

// Thin DE10-Lite board adapter: same external ports and pinout as Akiva's Basic.
// Measurement-only adapter; original board pins and core are unchanged.
module wrapper (
    input  wire        CLK,
    input  wire        RESET_N,
    input  wire        TO_READ,  // retained for connector compatibility; not used
    input  wire        TO_WRITE,
    input  wire [5:0]  ADDRESS,
    input  wire [7:0]  DATA_IN,
    output wire [7:0]  DATA_OUT
);

    // DE10-Lite KEY0 and Tiny Tapeout reset are both active low.
    // No clock divider: the board's 50 MHz clock is passed through unchanged.
    // ADDRESS[5] is read_tag, ADDRESS[4] is bank, ADDRESS[3:0] is byte_addr.
    // The original wrapper has combinational reads, so TO_READ is ignored.
    tt_um_ascon_performance u_tt (
        .ui_in   (DATA_IN),
        .uo_out  (DATA_OUT),
        .uio_in  ({1'b0, TO_WRITE, ADDRESS}),
        .uio_out (),
        .uio_oe  (),
        .ena     (1'b1),
        .clk     (CLK),
        .rst_n   (RESET_N)
    );

endmodule

`default_nettype wire
