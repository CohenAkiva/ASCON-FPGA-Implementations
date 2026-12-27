# From repo root: do appendices/asic-implementations/simulation/encryption/run_asic_performance.do
onerror {abort}
catch {quit -sim}
set root [pwd]
if {![file isfile [file join $root rtl performance tt_um_ascon_performance.v]]} {
    set root [file join $root appendices asic-implementations]
}
if {![file isfile [file join $root rtl performance tt_um_ascon_performance.v]]} {
    error "Open repository root or ASIC appendix before running this DO file."
}
cd $root
file mkdir reports/performance/simulation
set stamp [clock format [clock seconds] -format {%Y%m%d_%H%M%S}]
set log_file [file normalize [file join reports performance simulation asic_performance_${stamp}.txt]]
set csv_file [file normalize [file join reports performance simulation asic_performance_${stamp}.csv]]
transcript file $log_file
transcript on
echo "Performance-only derivative of upstream 1660c3c3c377fb716d26f594bf8e45191114b750; official wrapper lockstep"
set lib_dir [file normalize [file join simulation .work_asic_performance]]
if {![file isdirectory $lib_dir]} {vlib $lib_dir}
vmap asic_performance_work $lib_dir
vlog -work asic_performance_work rtl/common/ascon_round.v
vlog -work asic_performance_work rtl/encryption/ascon_core.v
vlog -work asic_performance_work rtl/interfaces/tt_um_ascon.v
vlog -work asic_performance_work rtl/performance/ascon_performance_monitor.v
vlog -work asic_performance_work rtl/performance/tt_um_ascon_performance.v
vlog -sv -work asic_performance_work +incdir+simulation/encryption simulation/encryption/tb_asic_wrapper_performance.sv
vsim -voptargs=+acc asic_performance_work.tb_asic_wrapper_performance "+CSV=$csv_file"
onfinish stop
run -all
echo "Transcript: $log_file"
echo "Cycle CSV (passing cases): $csv_file"
