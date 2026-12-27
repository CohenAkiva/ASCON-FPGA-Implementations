# Run from the simulation/common directory (or adjust the RTL path).
vlib work
vmap work work
vcom -2008 ../../rtl/common/GPIO_HANDSHAKE.vhd
vcom -2008 tb_gpio_handshake.vhd
vsim -c work.tb_gpio_handshake
run -all
