`default_nettype none

// Thin Basys3 board adapter: same external ports and pinout as Akiva's Basic.
// Measurement-only adapter; original board pins and core are unchanged.
module wrapper (
    input  wire        CLK,
    input  wire        RESET,
    input  wire        TO_READ,  // retained for connector compatibility; not used
    input  wire        TO_WRITE,
    input  wire [5:0]  ADDRESS,
    input  wire [7:0]  DATA_IN,
    output wire [7:0]  DATA_OUT
);

    // Basys3 BTNC is active high; Tiny Tapeout reset is active low.
    // No clock divider: the board's 100 MHz clock is passed through unchanged.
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
        .rst_n   (~RESET)
    );

endmodule

`default_nettype wire
