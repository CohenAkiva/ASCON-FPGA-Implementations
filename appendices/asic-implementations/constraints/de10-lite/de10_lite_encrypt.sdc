# ASIC-origin ASCON encryption on DE10-Lite
# Native board oscillator; same clock as altera-basic.
create_clock -name CLK -period 20.000 [get_ports {CLK}]
derive_clock_uncertainty

# The write strobe is asynchronous. Exclude ONLY its path to the
# first synchronizer register, never the stage-to-stage timing path.
# Confirm a unique match in Timing Analyzer after compilation.
set write_first_stage [get_registers -nowarn {*|w_sync1}]
if {[get_collection_size $write_first_stage] == 1} {
    set_false_path -from [get_ports {TO_WRITE}] -to $write_first_stage
} else {
    puts "WARNING: Expected exactly one w_sync1 register; write CDC exception NOT applied. Review synthesized hierarchy."
}

# TO_READ has no logic fanout in the official wrapper.
# Bundled ADDRESS/DATA_IN, combinational read output, and reset release
# are not fully constrained by this internal-clock benchmark.
