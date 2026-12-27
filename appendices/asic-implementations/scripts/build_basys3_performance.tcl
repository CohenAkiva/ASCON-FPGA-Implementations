# ASCON instrumented ASIC-origin Performance encryption | Xilinx Basys3 automated build
# Run from the Vivado Tcl Console with NO project open.
# All Vivado project files/checkpoints are kept outside Git; reports and .bit go
# to the ASIC appendix with one shared timestamp. No Git commit/push is performed.

set appendix [file normalize [file join [file dirname [info script]] ..]]
set repo [file normalize [file join $appendix .. ..]]
set prefix appendices/asic-implementations
set part xc7a35tcpg236-1
set upstream 1660c3c3c377fb716d26f594bf8e45191114b750
set jobs 4
set rtl [list rtl/common/ascon_round.v rtl/encryption/ascon_core.v \
    rtl/performance/ascon_performance_monitor.v rtl/performance/tt_um_ascon_performance.v rtl/performance/wrapper_basys3_performance.v]
set xdc constraints/basys3/basys3_encrypt.xdc
set expected [dict create \
    rtl/common/ascon_round.v 04a43dda9dfd0ebfff16a680b05d508166f89149 \
    rtl/encryption/ascon_core.v 42eb61d234c6c6420b6a9436ce266656dfa9f525 \
    rtl/performance/ascon_performance_monitor.v 1bd3dd90177d23418fb13f853b0b7c8f5cec0463 \
    rtl/performance/tt_um_ascon_performance.v 7095597967f5552e751b5a395904d73f57e7693e \
    rtl/performance/wrapper_basys3_performance.v c17bb5530ac7ba89120970f9db9cb6c56fa49ebf \
    constraints/basys3/basys3_encrypt.xdc 3c4e73c2e47d83988dae2d05a6672eecc91aa03b]

if {![catch {current_project -quiet} active] && $active ne ""} {
    error "Close the currently open Vivado project (save it first), then source this script again."
}

# Find Git even when Vivado's PATH does not include Git for Windows.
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
# Reject any source differing from the reviewed measurement snapshot / Basys3 inputs.
set manifest {}
foreach rel [concat $rtl [list $xdc]] {
    set f [file join $appendix $rel]
    if {![file isfile $f]} {error "Missing source: $f"}
    set repo_rel "$prefix/$rel"
    set hash [string trim [exec $git -C $repo hash-object --path=$repo_rel $f]]
    if {$hash ne [dict get $expected $rel]} {
        error "Unexpected content in $rel: $hash (expected [dict get $expected $rel]). Pull the official source before building."
    }
    lappend manifest "$rel : $hash"
}

set stamp [clock format [clock seconds] -format {%Y%m%d_%H%M%S}]
set out [file join $appendix reports performance encryption basys3 $stamp]
set bits [file join $appendix bitstreams performance encryption basys3 $stamp]
set local [file normalize [file join $repo .. Xilinx_Projects automated_asic_performance $stamp]]
foreach dir [list $out $bits $local] {
    if {[file exists $dir]} {error "Build output already exists: $dir"}
}
foreach dir [list $out $bits $local] {file mkdir $dir}
set meta [file join $out build_info.txt]

proc asic_b3_append {path message} {
    set f [open $path a]
    puts $f $message
    close $f
}
proc asic_b3_report {cmd path args} {
    # A report failure is recorded, never silently ignored or called a pass.
    if {[catch {$cmd {*}$args -file $path} msg]} {
        puts "WARNING: $cmd failed: $msg"
        asic_b3_append "$path.error.txt" "$cmd: $msg"
        return 0
    }
    if {![file isfile $path] || [file size $path] == 0} {
        asic_b3_append "$path.error.txt" "$cmd did not create a nonempty report."
        return 0
    }
    return 1
}
proc asic_b3_run_ok {run} {
    set status [get_property STATUS [get_runs $run]]
    if {![string match {*Complete*} $status]} {
        error "$run failed or did not complete: $status"
    }
    return $status
}
proc asic_b3_sha256 {path} {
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

asic_b3_append $meta "Design: instrumented ASIC-origin Performance encryption on Basys3\nBranch: $branch\nSource commit: $commit\nUpstream RTL commit: $upstream\nVivado: [version -short]\nPart: $part\nTop: wrapper\nTarget clock: 100 MHz (10 ns)\nBuild ID: $stamp\nJobs: $jobs\nWorking tree changes at build start:\n$dirty\nSource inputs (Git blob SHA, with checkout filters):\n[join $manifest \n]\nLocal project/snapshot: $local\nVariant: instrumented measurement-only (exclude from uninstrumented area comparison)\nStatus: STARTED"
set report_errors {}
if {[catch {
    # Copy the verified input files to an immutable per-build local snapshot.
    foreach rel [concat $rtl [list $xdc]] {
        set dst [file join $local sources $rel]
        file mkdir [file dirname $dst]
        file copy [file join $appendix $rel] $dst
        set repo_rel "$prefix/$rel"
        if {[string trim [exec $git -C $repo hash-object --path=$repo_rel $dst]] ne [dict get $expected $rel]} {
            error "Source snapshot verification failed: $rel"
        }
    }

    create_project ASCON_ASIC_Performance_Basys3 [file join $local project] -part $part
    set_property target_language Verilog [current_project]
    foreach rel $rtl {add_files -norecurse [file join $local sources $rel]}
    add_files -fileset constrs_1 -norecurse [file join $local sources $xdc]
    set_property top wrapper [get_filesets sources_1]
    update_compile_order -fileset sources_1

    launch_runs synth_1 -jobs $jobs
    wait_on_run synth_1
    asic_b3_append $meta "Synthesis: [asic_b3_run_ok synth_1]"
    open_run synth_1
    foreach spec [list \
        [list report_utilization synth_utilization.rpt] \
        [list report_utilization synth_hierarchical_utilization.rpt -hierarchical] \
        [list report_timing_summary synth_timing_summary.rpt] \
        [list report_timing synth_timing_paths.rpt -max_paths 20] \
        [list report_control_sets synth_control_sets.rpt]] {
        lassign $spec cmd name
        if {![asic_b3_report $cmd [file join $out $name] {*}[lrange $spec 2 end]]} {
            lappend report_errors $name
        }
    }
    write_checkpoint -force [file join $local post_synth.dcp]
    close_design

    launch_runs impl_1 -to_step route_design -jobs $jobs
    wait_on_run impl_1
    asic_b3_append $meta "Implementation: [asic_b3_run_ok impl_1]"
    open_run impl_1
    foreach spec [list \
        [list report_utilization impl_utilization.rpt] \
        [list report_utilization impl_hierarchical_utilization.rpt -hierarchical] \
        [list report_timing_summary impl_timing_summary.rpt -report_unconstrained] \
        [list report_timing impl_timing_paths.rpt -max_paths 20] \
        [list report_control_sets impl_control_sets.rpt] \
        [list report_clock_utilization impl_clock_utilization.rpt] \
        [list report_io impl_io.rpt] \
        [list report_power impl_power.rpt] \
        [list report_drc impl_drc.rpt] \
        [list report_methodology impl_methodology.rpt] \
        [list report_cdc impl_cdc.rpt] \
        [list check_timing impl_check_timing.rpt]] {
        lassign $spec cmd name
        if {![asic_b3_report $cmd [file join $out $name] {*}[lrange $spec 2 end]]} {
            lappend report_errors $name
        }
    }
    write_checkpoint -force [file join $local post_route.dcp]

    # Bitstream generation does not prove timing, CDC or hardware correctness.
    set bitfile [file join $bits ascon_asic_performance_encrypt.bit]
    write_bitstream -force $bitfile
    if {![file isfile $bitfile] || [file size $bitfile] == 0} {error "Bitstream not generated"}
    set digest [asic_b3_sha256 $bitfile]
    asic_b3_append $meta "Bitstream: [file tail $bitfile]\nBitstream SHA-256: $digest"
    if {[llength $report_errors]} {
        asic_b3_append $meta "Report errors: [join $report_errors {, }]\nStatus: BUILD COMPLETE WITH REPORT ERRORS - review before sign-off"
    } else {
        asic_b3_append $meta "Report errors: none\nStatus: BUILD COMPLETE - review timing, DRC, CDC and power before sign-off"
    }
} message options]} {
    asic_b3_append $meta "Collected report errors: [join $report_errors {, }]\nStatus: BUILD FAILED\nError: $message"
    return -options $options $message
}
puts "BUILD FINISHED - review reports before sign-off."
puts "Reports: $out"
puts "Bitstream: $bitfile"
puts "Local project and source snapshot: $local"
puts "Report errors: [join $report_errors {, }]"
puts "No commit or push performed; use GitHub Desktop to review and publish the reports and bitstream."
