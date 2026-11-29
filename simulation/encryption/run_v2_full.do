
# ---------------------------------------------------------------------------
# ASCON Performance - Full Encryption KAT Regression
# Run from repository root:
# do simulation/encryption/run_v2_full.do
# ---------------------------------------------------------------------------

onerror {quit -code 1}

# Unload any previously loaded simulation.
catch {quit -sim}

# Create and map the simulation library.
if {![file exists work]} {
    vlib work
}
vmap work work

# Compile shared ASCON components.
vcom -2008 rtl/common/ascon_pack.vhd
vcom -2008 rtl/common/ASCON_ROUND.vhd
vcom -2008 rtl/common/ASCON_PERMUTATION.vhd

# Compile the performance monitor.
vcom -2008 rtl/common/ASCON_PERFORMANCE_MONITOR.vhd

# Compile the encryption core and wrapper.
vcom -2008 rtl/encryption/ASCON_TOP_LEVEL.vhd
vcom -2008 rtl/interfaces/wrapper_encrypt.vhd

# Compile the full encryption KAT testbench.
vcom -2008 simulation/encryption/tb_wrapper_v2_full.vhd

# Load and run the simulation.
vsim work.tb_wrapper_v2
run -all
