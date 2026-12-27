# ASCON instrumented ASIC-origin Performance encryption | DE10-Lite automated build
# Run: quartus_sh -t appendices/asic-implementations/scripts/build_de10_lite_performance.tcl
# Independent project; no automatic commit or push.
package require ::quartus::project
package require ::quartus::flow
set appendix [file normalize [file join [file dirname [info script]] ..]]
set repo [file normalize [file join $appendix .. ..]]
set prefix appendices/asic-implementations
set expected_part 10M50DAF484C7G
set upstream 1660c3c3c377fb716d26f594bf8e45191114b750
set rtl {rtl/common/ascon_round.v rtl/encryption/ascon_core.v rtl/performance/ascon_performance_monitor.v rtl/performance/tt_um_ascon_performance.v rtl/performance/wrapper_de10_lite_performance.v}
set qsf constraints/de10-lite/de10_lite_encrypt_performance.qsf
set sdc constraints/de10-lite/de10_lite_encrypt.sdc
set inputs [concat $rtl [list $qsf $sdc]]
set expected [dict create \
    rtl/common/ascon_round.v 04a43dda9dfd0ebfff16a680b05d508166f89149 \
    rtl/encryption/ascon_core.v 42eb61d234c6c6420b6a9436ce266656dfa9f525 \
    rtl/performance/ascon_performance_monitor.v 1bd3dd90177d23418fb13f853b0b7c8f5cec0463 \
    rtl/performance/tt_um_ascon_performance.v 7095597967f5552e751b5a395904d73f57e7693e \
    rtl/performance/wrapper_de10_lite_performance.v ce79870e3c9a105ac456b983369d92141ee38fa2 \
    constraints/de10-lite/de10_lite_encrypt_performance.qsf a857decb26bbeee9df5640207c94f154333ad654 \
    constraints/de10-lite/de10_lite_encrypt.sdc 1a4cb29b3931f12a9570e850ddfb89202aed7af6]

# Find Git even when Quartus' PATH does not include Git for Windows.
set candidates [list git {C:/Program Files/Git/cmd/git.exe} \
    {C:/Program Files/Git/bin/git.exe} {C:/Program Files (x86)/Git/cmd/git.exe}]
if {[info exists ::env(LOCALAPPDATA)]} {
    set desktop [file join $::env(LOCALAPPDATA) GitHubDesktop]
    foreach exe [lsort -decreasing [glob -nocomplain -directory $desktop \
        app-*/resources/app/git/cmd/git.exe]] {lappend candidates $exe}
}
set git ""
foreach exe $candidates {
    if {![catch {exec $exe -C $repo rev-parse --is-inside-work-tree} result] \
        && [string trim $result] eq "true"} {
        set git $exe
        break
    }
}
if {$git eq ""} {error "Cannot find Git or the repository. Confirm Git for Windows is installed and the repo is checked out."}
set branch [string trim [exec $git -C $repo rev-parse --abbrev-ref HEAD]]
if {$branch ne "main"} {error "Expected main, found $branch. Switch to main and pull the official ASIC appendix first."}
set commit [string trim [exec $git -C $repo rev-parse HEAD]]
set dirty [exec $git -C $repo status --porcelain]
# Git hash-object --path applies the checkout's normal text filters (e.g. CRLF).
# Reject any source differing from the reviewed measurement snapshot / DE10-Lite inputs.
set manifest {}
foreach rel $inputs {
    set f [file join $appendix $rel]
    if {![file isfile $f]} {error "Missing source: $f"}
    set repo_rel "$prefix/$rel"
    set hash [string trim [exec $git -C $repo hash-object --path=$repo_rel $f]]
    if {$hash ne [dict get $expected $rel]} {
        error "Unexpected content in $rel: $hash (expected [dict get $expected $rel]). Pull the official source before building."
    }
    lappend manifest "$rel : $hash"
}


set stamp [clock format [clock seconds] -format %Y%m%d_%H%M%S]
set local [file normalize [file join $repo .. Altera_Projects automated_asic_performance $stamp]]
set out [file join $appendix reports performance encryption de10-lite $stamp]
set bits [file join $appendix bitstreams performance encryption de10-lite $stamp]
foreach dir [list $local $out $bits] {if {[file exists $dir]} {error "Already exists: $dir"}}
foreach dir [list $local $out $bits] {file mkdir $dir}
set meta [file join $out build_info.txt]
proc asic_max10_append {path message} {
    set f [open $path a]
    puts $f $message
    close $f
}
proc asic_max10_exe {bin name} {
    set p [file join $bin $name]
    if {$::tcl_platform(platform) eq "windows"} {append p .exe}
    return $p
}
proc asic_max10_sha256 {path} {
    # Windows CertUtil first, then sha256sum on other hosts.
    if {![catch {exec certutil -hashfile [file nativename $path] SHA256} output]} {
        foreach line [split $output "\n"] {
            set h [string map {" " "" "\t" "" "\r" ""} [string trim $line]]
            if {[regexp {^[0-9a-fA-F]{64}$} $h]} {return [string tolower $h]}
        }
    }
    if {![catch {exec sha256sum $path} output] && [regexp {^([0-9a-fA-F]{64})} $output -> h]} {
        return [string tolower $h]
    }
    return "UNAVAILABLE - calculate SHA-256 manually"
}
asic_max10_append $meta "Design: instrumented ASIC-origin Performance encryption on DE10-Lite\nBranch: $branch\nSource commit: $commit\nUpstream RTL commit: $upstream\nQuartus: $::quartus(version)\nDevice: $expected_part\nTarget clock: 50 MHz (20 ns)\nBuild ID: $stamp\nWorking tree changes at build start:\n$dirty\nSource inputs (Git blob SHA, with checkout filters):\n[join $manifest \n]\nLocal project and source snapshot: $local\nVariant: instrumented measurement-only (exclude from uninstrumented area comparison)\nStatus: STARTED"
set project_opened 0
if {[catch {
    foreach rel $inputs {
        set dst [file join $local sources $rel]
        file mkdir [file dirname $dst]
        file copy [file join $appendix $rel] $dst
        set repo_rel "$prefix/$rel"
        if {[string trim [exec $git -C $repo hash-object --path=$repo_rel $dst]] ne [dict get $expected $rel]} {
            error "Source snapshot verification failed: $rel"
        }
    }
    cd $local
    project_new wrapper -revision wrapper
    set project_opened 1
    # Apply the same QSF as the manual import. Quote literal bus indices
    # before Tcl evaluates the reviewed assignment lines.
    set f [open [file join $local sources $qsf] r]
    set assignments [read $f]
    close $f
    foreach line [split $assignments \n] {
        set line [string trim $line]
        if {$line eq "" || [string index $line 0] eq "#"} {continue}
        regsub -all {\[([0-9]+)\]} $line {\\[\1\\]} line
        uplevel #0 $line
    }
    if {[get_global_assignment -name DEVICE] ne $expected_part} {error "Incorrect FPGA device"}
    if {[get_global_assignment -name TOP_LEVEL_ENTITY] ne "wrapper"} {error "Incorrect top level"}
    foreach rel $rtl {set_global_assignment -name VERILOG_FILE [file join sources $rel]}
    set_global_assignment -name SDC_FILE [file join sources $sdc]
    set_global_assignment -name PROJECT_OUTPUT_DIRECTORY output_files
    export_assignments
    execute_flow -compile
    project_close
    set project_opened 0
    asic_max10_append $meta "Compilation: complete"

    set bin [file dirname [info nameofexecutable]]
    set power_failed [catch {exec [asic_max10_exe $bin quartus_pow] wrapper -c wrapper 2>@1} power_log]
    asic_max10_append [file join $out power_console.log] $power_log

    # Extra TimeQuest reports, from the same fitted revision.
    set f [open [file join $local extra_timing.tcl] w]
    puts $f {package require ::quartus::project
package require ::quartus::sta
project_open wrapper -revision wrapper
create_timing_netlist
read_sdc
update_timing_netlist
proc save_report {name args} {
    set path [file join output_files $name]
    if {[catch {{*}$args -file $path} msg] || ![file isfile $path] || [file size $path] == 0} {
        set f [open "$path.error.txt" w]
        puts $f "Report failed or empty: $msg"
        close $f
    }
}
save_report impl_timing_paths.rpt report_timing -setup -npaths 10 -detail full_path
save_report impl_metastability.rpt report_metastability -nchains 10
save_report impl_check_timing.rpt check_timing
set s1 [get_registers -nowarn {*|w_sync1}]
set s2 [get_registers -nowarn {*|w_sync2}]
if {[get_collection_size $s1] == 1 && [get_collection_size $s2] == 1} {
    save_report impl_cdc_write.rpt report_timing -setup -from $s1 -to $s2 -npaths 1
} else {
    set f [open output_files/impl_cdc_write.rpt.error.txt w]
    puts $f "Expected exactly one register per write synchronizer stage."
    close $f
}
# TO_READ is unused, so there is no read synchronizer report.
delete_timing_netlist
project_close}
    close $f
    set timing_failed [catch {exec [asic_max10_exe $bin quartus_sta] -t extra_timing.tcl 2>@1} timing_log]
    asic_max10_append [file join $out timing_console.log] $timing_log

    foreach pattern {*.rpt *.summary *.smsg *.pin *.error.txt} {
        foreach src [glob -nocomplain -directory [file join $local output_files] $pattern] {file copy $src $out}
    }
    set sof [file join $local output_files wrapper.sof]
    if {![file isfile $sof] || [file size $sof] == 0} {error "Missing or empty SOF: $sof"}
    set sofdst [file join $bits ascon_asic_performance_encrypt.sof]
    file copy $sof $sofdst
    set digest [asic_max10_sha256 $sofdst]
    set missing {}
    foreach name {wrapper.map.rpt wrapper.map.summary wrapper.fit.rpt wrapper.fit.summary wrapper.sta.rpt wrapper.sta.summary wrapper.asm.rpt wrapper.flow.rpt wrapper.pin wrapper.pow.rpt wrapper.pow.summary impl_timing_paths.rpt impl_metastability.rpt impl_check_timing.rpt impl_cdc_write.rpt} {
        set path [file join $out $name]
        if {![file isfile $path] || [file size $path] == 0} {lappend missing $name}
    }
    set report_errors {}
    foreach path [glob -nocomplain -directory $out *.error.txt] {lappend report_errors [file tail $path]}
    asic_max10_append $meta "SOF: [file tail $sofdst]\nSOF SHA-256: $digest\nPower command failed: $power_failed\nExtra timing command failed: $timing_failed\nMissing reports: $missing\nReport errors: $report_errors"
    if {$power_failed || $timing_failed || [llength $missing] || [llength $report_errors] || ![regexp {^[0-9a-f]{64}$} $digest]} {
        asic_max10_append $meta "Status: INCOMPLETE REPORTS OR HASH - review logs"
        error "SOF generated but reports or hash incomplete; review archive"
    }
    asic_max10_append $meta "Status: BUILD COMPLETE - review reports before sign-off"
} message options]} {
    if {$project_opened} {catch {project_close}}
    asic_max10_append $meta "Run error: $message"
    if {![info exists sofdst]} {asic_max10_append $meta "Status: BUILD FAILED"}
    puts "Reports: $out"
    return -options $options $message
}
puts "Reports: $out\nSOF: $sofdst\nLocal project: $local"
puts "BUILD COMPLETE - not timing, CDC or electrical sign-off. No Git commit or push performed."
