// Verilog measurement-only equivalent of Akiva Cohen's
// performance/rtl/common/ASCON_PERFORMANCE_MONITOR.vhd (2cdaf003).
// Dispatch and stop edges are excluded; stop captures pre-edge counts.
// A transaction reset clears totals; the board reset clears all counters.
`default_nettype none
module ascon_performance_monitor (
    input wire clk, rst_n,
    input wire cmd_start, cmd_active, cmd_stop, transaction_reset,
    input wire core_start, core_busy, core_stop, core_reset,
    output reg [31:0] last_cycles, total_cycles,
    output reg [31:0] core_last_latency, core_last_active, core_total_active
);
    reg [31:0] active_count, core_elapsed, core_active;
    reg core_running;
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            active_count <= 0;
            last_cycles <= 0;
            total_cycles <= 0;
        end else begin
            if (cmd_start)
                active_count <= 0;
            else if (cmd_active)
                active_count <= active_count + 32'd1;
            if (cmd_stop)
                last_cycles <= active_count;
            if (transaction_reset)
                total_cycles <= 0;
            else if (cmd_stop)
                total_cycles <= total_cycles + active_count;
        end
    end

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            core_running <= 1'b0;
            core_elapsed <= 0;
            core_active <= 0;
            core_last_latency <= 0;
            core_last_active <= 0;
            core_total_active <= 0;
        end else if (core_reset) begin
            core_running <= 1'b0;
            core_elapsed <= 0;
            core_active <= 0;
            core_last_latency <= 0;
            core_last_active <= 0;
            core_total_active <= 0;
        end else if (core_start) begin
            core_running <= 1'b1;
            core_elapsed <= 0;
            core_active <= 0;
        end else if (core_running) begin
            if (core_stop) begin
                core_last_latency <= core_elapsed;
                core_last_active <= core_active;
                core_total_active <= core_total_active + core_active;
                core_running <= 1'b0;
            end else begin
                core_elapsed <= core_elapsed + 32'd1;
                if (core_busy)
                    core_active <= core_active + 32'd1;
            end
        end
    end
endmodule
`default_nettype wire
