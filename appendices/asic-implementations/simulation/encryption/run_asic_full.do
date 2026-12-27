# Run from repository root or appendices/asic-implementations:
# do appendices/asic-implementations/simulation/encryption/run_asic_full.do
# or: do simulation/encryption/run_asic_full.do
onerror {abort}
catch {quit -sim}

set root [pwd]
if {![file isfile [file join $root rtl encryption ascon_core.v]]} {
    set root [file join $root appendices asic-implementations]
}
if {![file isfile [file join $root rtl encryption ascon_core.v]]} {
    error "Open the repository root or ASIC appendix before running this DO file."
}
cd $root
file mkdir reports/simulation
set stamp [clock format [clock seconds] -format {%Y%m%d_%H%M%S}]
set log_file [file normalize [file join reports simulation asic_wrapper_shlomo_full_${stamp}.txt]]
transcript file $log_file
transcript on
echo "Upstream RTL: ShlomoAbrams/ascon 1660c3c3c377fb716d26f594bf8e45191114b750; official corrected version; same KAT suite"

# Separate work library; do not overwrite the existing VHDL work library.
set lib_dir [file normalize [file join simulation .work_asic_shlomo_full]]
if {![file isdirectory $lib_dir]} {vlib $lib_dir}
vmap asic_shlomo_kat_work $lib_dir

vlog -work asic_shlomo_kat_work rtl/common/ascon_round.v
vlog -work asic_shlomo_kat_work rtl/encryption/ascon_core.v
vlog -work asic_shlomo_kat_work rtl/interfaces/tt_um_ascon.v
vlog -sv -work asic_shlomo_kat_work +incdir+simulation/encryption simulation/encryption/tb_asic_wrapper_full.sv

vsim -voptargs=+acc asic_shlomo_kat_work.tb_asic_wrapper_full
onfinish stop
run -all
echo "KAT transcript: $log_file"
