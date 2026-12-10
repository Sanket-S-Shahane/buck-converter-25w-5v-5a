# Bill of Materials - BUCK_25W_5V5A

Generated from `hardware/scripts/design_data.py` (single source of truth for schematic, PCB and BOM).

**59 placed parts on 38 BOM lines**, plus DNP options and mechanical items listed at the end. All MLCCs are X7R/X7S/C0G automotive grade (AEC-Q200). Semiconductors are AEC-Q101/Q100 where an automotive grade exists. Capacitance values are nominal; see the design document for the DC-bias derating.

| # | Qty | References | Value | Description | Package | Manufacturer | MPN | Alternate | Tol. | Rating | Fit |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 12 | C1 C2 C4 C5 C6 C7 C8 C9 C10 C11 C12 C13 | 4.7u/100V | MLCC 4.7 uF 100 V X7S 1210 AEC-Q200 (pi-filter CF) | 1210 | TDK | CGA6M3X7S2A475K200AB | Murata GCM32DC72A475KE02L | 10% | 100 V | FIT |
| 2 | 1 | C3 | 100u/100V | Al-electrolytic 100 uF 100 V 105 C low-ESR, D10 x 20 mm, P5.0 (input damping / bulk) | Radial D10 P5 | Panasonic | EEU-FR2A101 | Nichicon UPW2A101MPD | 20% | 100 V | FIT |
| 3 | 2 | C14 C25 | 100n/100V | MLCC 0.1 uF 100 V X7R 0603 AEC-Q200 (HF decoupling at Q1 drain) | 0603 | Murata | GCM188R72A104KA64D | TDK CGA3E3X7S2A104K080AB | 10% | 100 V | FIT |
| 4 | 1 | C15 | 100n/25V | MLCC 0.1 uF 25 V X7R 0603 AEC-Q200 (bootstrap) | 0603 | Murata | GCM188R71E104KA57D |  | 10% | 25 V | FIT |
| 5 | 8 | C17 C18 C19 C20 C21 C22 C23 C24 | 22u/25V | MLCC 22 uF 25 V X7R 1210 AEC-Q200 (COUT) | 1210 | Murata | GCM32EC71E226KE36L | TDK CGA6P1X7R1E226M250AC | 10% | 25 V | FIT |
| 6 | 1 | C26 | 68n | CSS 68 nF 50 V X7R 0603 -> 5.4 ms | 0603 | Murata | GCM188R71H683KA57D |  | 10% |  | FIT |
| 7 | 1 | C27 | 2u2/25V | CVCC 2.2 uF 25 V X7R 0805 AEC-Q200 | 0805 | Murata | GCM21BR71E225KA73L |  | 10% | 25 V | FIT |
| 8 | 1 | C28 | 15p | CILIM 15 pF 50 V C0G | 0603 | Murata | GCM1885C1H150JA16D |  | 5% |  | FIT |
| 9 | 1 | C29 | 12n | CC1 12 nF 50 V X7R | 0603 | Murata | GCM188R71H123KA37D |  | 10% |  | FIT |
| 10 | 1 | C30 | 180p | CC2 180 pF 50 V C0G | 0603 | Murata | GCM1885C1H181JA16D |  | 5% |  | FIT |
| 11 | 1 | C31 | 2n7 | CC3 2.7 nF 50 V C0G | 0603 | Murata | GCM1885C1H272JA16D |  | 5% |  | FIT |
| 12 | 1 | D1 | TPSMD60CA-E | TVS bidirectional 3000 W, VRWM 60 V, VBR 66.7-73.7 V, Vc 96.8 V, AEC-Q101, DO-214AB | SMC (DO-214AB) | Littelfuse | TPSMD60CA-E | Littelfuse SMCJ60CA (1500 W, industrial) |  | 60 V VRWM | FIT |
| 13 | 1 | D2 | BZT52C12 | Zener 12 V 500 mW SOD-123 AEC-Q101 (Q3 VGS clamp) | SOD-123 | Diodes Inc. | BZT52C12Q-7-F | Nexperia BZT52H-C12 | 5% |  | FIT |
| 14 | 1 | D3 | SMAJ6.0A | TVS unidirectional 400 W VRWM 6.0 V SMA (output over-voltage / ESD clamp) | SMA (DO-214AC) | Littelfuse | SMAJ6.0A | Vishay SMA6J6.0A |  | 6 V VRWM | FIT |
| 15 | 1 | D4 | GREEN | LED green 0603 (VOUT present) | 0603 | Lite-On | LTST-C191KGKT | Wurth 150060GS75000 |  |  | FIT |
| 16 | 1 | F1 | 8A T | Fuse 5x20 mm time-lag 8 A 250 V (AC/DC); holder Schurter 0031.8201 (2 clips) | 5x20 mm clips (THT) | Littelfuse | 0215008.MXP | Bel Fuse 5HT 8-R |  | 8 A / 250 V | FIT |
| 17 | 1 | J1 | VIN 6-60V | Terminal block MKDS 1,5/2-5,08, 2-pos, 5.08 mm, 13.5 A | THT 2P 5.08 mm | Phoenix Contact | 1715721 | Wurth 691137710002 |  | 13.5 A / 320 V | FIT |
| 18 | 1 | J2 | VOUT 5V 5A | Terminal block MKDS 1,5/2-5,08, 2-pos, 5.08 mm, 13.5 A | THT 2P 5.08 mm | Phoenix Contact | 1715721 | Wurth 691137710002 |  | 13.5 A | FIT |
| 19 | 1 | J3 | CTRL | Pin header 1x03 2.54 mm (GND, EN [pull low = off], PGOOD) | THT 1x3 2.54 mm | Wurth | 61300311121 |  |  |  | FIT |
| 20 | 1 | L1 | 6.8uH | Shielded power inductor 6.8 uH 20 %, DCR 8.9 mOhm max, Isat 14 A, Irms 14 A, AEC-Q200 | XAL1010 10x11 mm | Coilcraft | XAL1010-682MED | Cyntec VCHA105D-6R8MS6 (different land pattern) | 20% | 14 A sat | FIT |
| 21 | 1 | L2 | 2.2uH | Shielded inductor 2.2 uH 20 %, 14.5 mOhm max, Isat 9.2 A, Irms 7.2 A (EMI pi-filter) | XAL5030 5.3x5.5 mm | Coilcraft | XAL5030-222MEC | Wurth 74438357022 | 20% | 9.2 A sat | FIT |
| 22 | 1 | Q1 | NVMFS6B25NLWFT1G | N-MOSFET 100 V 24 mOhm, Qg 12 nC, SO-8FL WF, AEC-Q101 (high side) | SO-8FL / 5x6 DFN | onsemi | NVMFS6B25NLWFT1G | Infineon BSC160N10NS3G |  | 100 V | FIT |
| 23 | 2 | Q2 Q3 | NVMFS6B14NLWFT1G | N-MOSFET 100 V 13 mOhm SO-8FL WF, AEC-Q101 - reverse-polarity protection (low side) | SO-8FL / 5x6 DFN | onsemi | NVMFS6B14NLWFT1G | Infineon BSC123N10LSG (industrial) |  | 100 V | FIT |
| 24 | 1 | R1 | 47k | Thick film 47 k 1 % 1206 AEC-Q200 (200 V) | 1206 | Yageo | AC1206FR-0747KL |  | 1% | 0.25 W / 200 V | FIT |
| 25 | 2 | R2 R3 | 0R | Jumper 0 Ohm 0603 (HO gate resistor, tune 2.2 Ohm for EMI) | 0603 | Yageo | AC0603JR-070RL |  | jumper <= 50 mOhm | 0.1 W / 75 V | FIT |
| 26 | 1 | R5 | 2k2 | Thick film 2.2 k 1 % 0603 | 0603 | Yageo | AC0603FR-072K2L |  | 1% | 0.1 W / 75 V | FIT |
| 27 | 1 | R6 | 49k9 | RUV1 49.9 k 1 % 1206 (200 V) - UVLO on 5.7 V / off 5.2 V | 1206 | Yageo | AC1206FR-0749K9L |  | 1% | 0.25 W / 200 V | FIT |
| 28 | 1 | R7 | 13k3 | RUV2 13.3 k 1 % 0603 | 0603 | Yageo | AC0603FR-0713K3L |  | 1% | 0.1 W / 75 V | FIT |
| 29 | 1 | R8 | 28k7 | RRT 28.7 k 1 % -> 348 kHz | 0603 | Yageo | AC0603FR-0728K7L |  | 1% | 0.1 W / 75 V | FIT |
| 30 | 1 | R9 | 422R | RILIM 422 Ohm 1 % (valley ILIM, RDS(on) sense) -> ~8.9 A nom | 0603 | Yageo | AC0603FR-07422RL |  | 1% | 0.1 W / 75 V | FIT |
| 31 | 1 | R10 | 10k5 | RFB1 10.5 k 0.1 % 25 ppm 0603 AEC-Q200 | 0603 | Panasonic | ERA-3VEB1052V | Susumu RG1608P-1052-B-T5 | 0.1% | 0.1 W / 75 V | FIT |
| 32 | 1 | R11 | 2k00 | RFB2 2.00 k 0.1 % 25 ppm 0603 AEC-Q200 | 0603 | Panasonic | ERA-3VEB202V | Susumu RG1608P-202-B-T5 | 0.1% | 0.1 W / 75 V | FIT |
| 33 | 1 | R12 | 10R | RINJ 10 Ohm 1 % (loop-gain injection point between TP3 and TP6) | 0603 | Yageo | AC0603FR-0710RL |  | 1% | 0.1 W / 75 V | FIT |
| 34 | 1 | R13 | 4k75 | RC1 4.75 k 1 % | 0603 | Yageo | AC0603FR-074K75L |  | 1% | 0.1 W / 75 V | FIT |
| 35 | 1 | R14 | 330R | RC2 330 Ohm 1 % | 0603 | Yageo | AC0603FR-07330RL |  | 1% | 0.1 W / 75 V | FIT |
| 36 | 1 | R15 | 20k | PGOOD pull-up 20 k 1 % | 0603 | Yageo | AC0603FR-0720KL |  | 1% | 0.1 W / 75 V | FIT |
| 37 | 1 | R16 | 10k | SYNCIN pull-up -> FPWM (fixed frequency). External clock via J3 overrides | 0603 | Yageo | AC0603FR-0710KL |  | 1% | 0.1 W / 75 V | FIT |
| 38 | 1 | U1 | LM5146-Q1 | 100 V synchronous buck controller, VQFN-20 3.5x4.5 wettable flank, AEC-Q100 | VQFN-20 3.5x4.5 (RGY) | Texas Instruments | LM5146QRGYRQ1 |  |  |  | FIT |
| 39 | 1 | C16 | 220p/100V | RC snubber C 220 pF 100 V C0G 0805 - DNP (0.28 W in R4 at 60 V; tune to 2-4x Coss(Q2) on the bench) | 0805 | Murata | GCM2165C2A221JA16D |  | 5% | 100 V | DNP |
| 40 | 1 | R4 | 2R2 | RC snubber R 2.2 Ohm 1206 anti-surge 0.66 W - DNP, fit only if SW ringing needs damping (P = C*VIN^2*fsw) | 1206 | Panasonic | ERJ-P08J2R2V |  | 5% | 0.66 W | DNP |
| 41 | 1 | R17 | 0R | DNP - fit (and remove R16) for diode-emulation; R17 pad = external SYNC clock input point | 0603 | Yageo | AC0603JR-070RL |  | jumper <= 50 mOhm | 0.1 W / 75 V | DNP |
| 42 | 4 | H1 H2 H3 H4 | M3 | Mounting hole M3 (NPTH) (mechanical - no part) | NPTH 3.2 mm | - | - |  |  |  | - |
| 43 | 1 | TP1 | VIN | Test pad D2.0/1.0 mm (bare test pad - no part (probe / wire loop)) | pad D2 / 1.0 drill | - | - |  |  |  | - |
| 44 | 1 | TP2 | SW | Test pad D2.0/1.0 mm (bare test pad - no part (probe / wire loop)) | pad D2 / 1.0 drill | - | - |  |  |  | - |
| 45 | 1 | TP3 | VOUT | Test pad - loop injection A (bare test pad - no part (probe / wire loop)) | pad D2 / 1.0 drill | - | - |  |  |  | - |
| 46 | 2 | TP4 TP5 | GND | Test pad D2.0/1.0 mm (bare test pad - no part (probe / wire loop)) | pad D2 / 1.0 drill | - | - |  |  |  | - |
| 47 | 1 | TP6 | FB_TOP | Test pad - loop injection B (bare test pad - no part (probe / wire loop)) | pad D2 / 1.0 drill | - | - |  |  |  | - |

DNP = footprint present, part not fitted by default (see design document section on options).
