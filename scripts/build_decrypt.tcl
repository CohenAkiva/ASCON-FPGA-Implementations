# ASCON Extended Decryption - DE10-Lite / Quartus Prime
# Run: quartus_sh -t scripts/build_decrypt.tcl
package require ::quartus::project
package require ::quartus::flow
set root [file normalize [file join [file dirname [info script]] ..]]
set expected_branch altera-extended-decryption
set expected_part 10M50DAF484C7G
set branch [exec git -C $root rev-parse --abbrev-ref HEAD]
if {$branch ne $expected_branch} {error "Expected $expected_branch, found $branch"}
set commit [exec git -C $root rev-parse HEAD]
set dirty [exec git -C $root status --porcelain]
set rtl {rtl/common/ascon_pack.vhd rtl/common/ASCON_ROUND.vhd rtl/common/ASCON_PERMUTATION.vhd rtl/decryption/ASCON_DECRYPT_TOP_LEVEL.vhd rtl/interfaces/wrapper_decrypt_two_pass_draft.vhd}
set qsf constraints/de10_lite_decrypt.qsf
set sdc constraints/de10_lite_decrypt.sdc
set inputs [concat $rtl [list $qsf $sdc]]
foreach rel $inputs {if {![file isfile [file join $root $rel]]} {error "Missing $rel"}}
# Prevent a build with the inherited active-high reset port and active-low KEY0 constraint.
set f [open [file join $root rtl/interfaces/wrapper_decrypt_two_pass_draft.vhd] r]
set wrapper_source [read $f]
close $f
if {![regexp -nocase {\mRESET_N\M[ \t]*:[ \t]*in\M} $wrapper_source]} {
    error "Complete the KEY0 RESET_N adaptation before building Extended decryption."
}
set stamp [clock format [clock seconds] -format %Y%m%d_%H%M%S]
set local [file join [file dirname $root] Altera_Projects automated_extended_decrypt $stamp]
set out [file join $root reports decryption $stamp]
set bits [file join $root bitstreams decryption $stamp]
foreach dir [list $local $out $bits] {if {[file exists $dir]} {error "Already exists: $dir"}}
foreach dir [list $local $out $bits] {file mkdir $dir}
set meta [open [file join $out build_info.txt] w]
puts $meta "Branch: $branch\nSource commit: $commit\nQuartus: $::quartus(version)\nDevice: $expected_part\nTarget clock: 50 MHz\nWorking tree changes at build start:\n$dirty\nStatus: STARTED"
close $meta
foreach rel $inputs {
    set dst [file join $local sources $rel]
    file mkdir [file dirname $dst]
    file copy [file join $root $rel] $dst
}
cd $local
project_new wrapper -revision wrapper
# Apply the QSF template as Tcl assignments.
source [file join $local sources $qsf]
if {[get_global_assignment -name DEVICE] ne $expected_part} {error "Incorrect FPGA device"}
if {[get_global_assignment -name TOP_LEVEL_ENTITY] ne "wrapper"} {error "Incorrect top level"}
foreach rel $rtl {set_global_assignment -name VHDL_FILE [file join sources $rel]}
set_global_assignment -name SDC_FILE [file join sources $sdc]
set_global_assignment -name PROJECT_OUTPUT_DIRECTORY output_files
export_assignments
execute_flow -compile
project_close
# Run Power Analyzer separately; retain its console log.
set bin [file dirname [info nameofexecutable]]
proc quartus_exe {bin name} {
    set p [file join $bin $name]
    if {$::tcl_platform(platform) eq "windows"} {append p .exe}
    return $p
}
set power_failed [catch {exec [quartus_exe $bin quartus_pow] wrapper -c wrapper 2>@1} power_log]
set f [open [file join $out power_console.log] w]; puts $f $power_log; close $f
# Extra TimeQuest reports, using the same fitted design.
set f [open [file join $local extra_timing.tcl] w]
puts $f {package require ::quartus::project
package require ::quartus::sta
project_open wrapper -revision wrapper
create_timing_netlist
read_sdc
update_timing_netlist
proc save_report {name args} {
    if {[catch {{*}$args -file [file join output_files $name]} msg]} {
        set f [open [file join output_files ${name}.error.txt] w]
        puts $f $msg
        close $f
    }
}
save_report impl_timing_paths.rpt report_timing -setup -npaths 10 -detail full_path
save_report impl_metastability.rpt report_metastability -nchains 10
save_report impl_check_timing.rpt check_timing
save_report impl_cdc_write.rpt report_timing -setup -from [get_registers {write_sync1}] -to [get_registers {write_sync2}] -npaths 1
save_report impl_cdc_read.rpt report_timing -setup -from [get_registers {read_sync1}] -to [get_registers {read_sync2}] -npaths 1
delete_timing_netlist
project_close}
close $f
set timing_failed [catch {exec [quartus_exe $bin quartus_sta] -t extra_timing.tcl 2>@1} timing_log]
set f [open [file join $out timing_console.log] w]; puts $f $timing_log; close $f
foreach pattern {*.rpt *.summary *.smsg *.pin *.error.txt} {
    foreach src [glob -nocomplain -directory [file join $local output_files] $pattern] {file copy $src $out}
}
set sof [file join $local output_files wrapper.sof]
if {![file isfile $sof]} {error "Missing SOF: $sof"}
file copy $sof [file join $bits ascon_extended_decrypt.sof]
set missing {}
foreach name {wrapper.map.rpt wrapper.fit.rpt wrapper.sta.rpt wrapper.asm.rpt wrapper.flow.rpt wrapper.pin wrapper.pow.rpt wrapper.pow.summary impl_timing_paths.rpt impl_metastability.rpt impl_check_timing.rpt impl_cdc_write.rpt impl_cdc_read.rpt} {
    if {![file isfile [file join $out $name]]} {lappend missing $name}
}
set f [open [file join $out build_info.txt] a]
puts $f "Local project and source snapshot: $local\nPower command failed: $power_failed\nExtra timing command failed: $timing_failed\nMissing reports: $missing"
if {$power_failed || $timing_failed || [llength $missing]} {puts $f "Status: INCOMPLETE REPORTS"} else {puts $f "Status: BUILD COMPLETE - review reports before sign-off"}
close $f
puts "Reports: $out\nSOF: $bits\nLocal project: $local"
if {$power_failed || $timing_failed || [llength $missing]} {error "Build produced SOF but report generation is incomplete; review logs and build_info.txt"}
puts "BUILD COMPLETE - not timing, CDC or electrical sign-off."
