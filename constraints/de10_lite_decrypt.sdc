# ==================================================
# ASCON Performance Decryption - DE10-Lite
# FPGA: 10M50DAF484C7G
# Initial timing constraints
# ==================================================

# System clock: 50 MHz
create_clock -name CLK -period 20.000 [get_ports {CLK}]

# Clock uncertainty
derive_clock_uncertainty

# Asynchronous control inputs
set_false_path -from [get_ports {TO_WRITE}] -to [get_registers {write_sync1}]
set_false_path -from [get_ports {TO_READ}] -to [get_registers {read_sync1}]
