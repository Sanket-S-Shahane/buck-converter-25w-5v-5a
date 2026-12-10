# Prompt used for this design

This design was produced with Claude Code (Claude Opus 5.5) from the prompt below.

> Act as a Senior Power Electronics & PCB Design Engineer. Design a synchronous 25W Buck Converter (5V, 5A) with a wide 6V to 60V input (covering 12V/24V automotive cold-crank/load-dump and 24V/48V industrial rails).
>
> Apply these standard design rules:
> - Inductor Ripple (dI_L): 30% to 40% of I_out(max) at 24V nominal.
> - Output Ripple (dV_out_pp): <= 50mVpp (1%), DC accuracy within +/- 2% using 1% resistors.
> - Input Ripple (dV_in_pp): <= 100mVpp.
> - Derating: Inductor I_sat >= 1.3x I_L(peak); capacitors rated >= 1.5x V_max (accounting for MLCC DC bias); MOSFETs/IC rated >= 80V to 100V.
>
> Beyond this if anything is important consider it while designing and also make one file where mention all design inputs and considerations.
>
> Deliverables:
> 1. Recommended automotive/industrial buck IC and key component values (L, C_in, C_out, feedback divider, TVS protection). Choose components which are easily available in the market.
> 2. BOM table part numbers and tolerances.
> 3. Final PCB Design, Ready for fabrication and testing
