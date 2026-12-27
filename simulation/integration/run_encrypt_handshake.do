# Run from simulation/common (paths are relative to that folder).
vlib work
vmap work work
vcom -2008 ../../rtl/encryption/ascon_pack.vhd
vcom -2008 ../../rtl/encryption/ASCON_ROUND.vhd
vcom -2008 ../../rtl/encryption/ASCON_PERMUTATION.vhd
vcom -2008 ../../rtl/encryption/ASCON_TOP_LEVEL.vhd
vcom -2008 ../../rtl/common/ASCON_PERFORMANCE_MONITOR.vhd
vcom -2008 ../../rtl/common/GPIO_HANDSHAKE.vhd
vcom -2008 ../../rtl/interfaces/wrapper_encrypt_handshake.vhd
vcom -2008 ../integration/tb_wrapper_encrypt_handshake.vhd
vsim -t 1ps work.tb_wrapper_encrypt_handshake
run -all
