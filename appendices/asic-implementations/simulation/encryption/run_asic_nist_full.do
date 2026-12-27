# Run from repository root or appendices/asic-implementations:
# do appendices/asic-implementations/simulation/encryption/run_asic_nist_full.do
# or: do simulation/encryption/run_asic_nist_full.do
onerror {abort}
catch {quit -sim}

set root [pwd]
if {![file isfile [file join $root rtl encryption nist ascon_encryption.v]]} {
    set root [file join $root appendices asic-implementations]
}
if {![file isfile [file join $root rtl encryption nist ascon_encryption.v]]} {
    error "Open the repository root or ASIC appendix before running this DO file."
}
cd $root
file mkdir reports/simulation
set stamp [clock format [clock seconds] -format {%Y%m%d_%H%M%S}]
set log_file [file normalize [file join reports simulation asic_wrapper_nist_full_${stamp}.txt]]
transcript file $log_file
transcript on
echo "Variant: NIST SP 800-232 corrected core; original wrapper and KAT values unchanged"

# Separate work library; do not overwrite the existing VHDL work library.
set lib_dir [file normalize [file join simulation .work_asic_nist_full]]
if {![file isdirectory $lib_dir]} {vlib $lib_dir}
vmap asic_nist_kat_work $lib_dir

vlog -work asic_nist_kat_work rtl/common/ascon_round.v
vlog -work asic_nist_kat_work rtl/encryption/nist/ascon_encryption.v
vlog -work asic_nist_kat_work rtl/interfaces/tt_um_ascon.v
vlog -sv -work asic_nist_kat_work +incdir+simulation/encryption simulation/encryption/tb_asic_wrapper_full.sv

vsim -voptargs=+acc asic_nist_kat_work.tb_asic_wrapper_full
onfinish stop
run -all
echo "KAT transcript: $log_file"
