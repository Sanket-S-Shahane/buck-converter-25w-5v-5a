# 25 W Synchronous Buck, 6–60 V in → 5 V / 5 A — Design Inputs and Considerations

| | |
|---|---|
| Project | `BUCK_25W_5V5A`, Rev A |
| Controller | TI **LM5146-Q1** (100 V synchronous buck controller, AEC-Q100) |
| Board | 104 × 65 mm, 4-layer FR-4, 1.6 mm |
| Status | Schematic ERC 0/0, PCB DRC 0 (all severities), schematic↔PCB parity 0, Gerbers/drill/P&P/BOM/STEP generated |
| Calculations | `calc/design_calcs.py` → `calc/design_calcs_report.txt` (every number below comes from it) |
| Single source of truth | `hardware/scripts/design_data.py` (parts, nets, MPNs; schematic, PCB and BOM are generated from it) |

---

## 1. Design inputs

### 1.1 Requirements given

| # | Requirement | Value |
|---|---|---|
| R1 | Output | 5.0 V, 5 A continuous (25 W) |
| R2 | Input range | 6–60 V: 12 V / 24 V automotive (cold crank and suppressed load dump), 24 V / 48 V industrial rails |
| R3 | Inductor ripple ΔIL | 30–40 % of IOUT(max) at 24 V nominal |
| R4 | Output ripple | ≤ 50 mVpp (1 %) |
| R5 | DC accuracy | within ±2 % using 1 % resistors |
| R6 | Input ripple | ≤ 100 mVpp |
| R7 | Inductor derating | Isat ≥ 1.3 × IL(peak) |
| R8 | Capacitor derating | rated ≥ 1.5 × Vmax, MLCC DC-bias loss accounted for |
| R9 | Semiconductor rating | MOSFETs and IC rated 80–100 V |
| R10 | Parts | automotive/industrial parts that are easy to buy |
| R11 | Deliverable | PCB ready for fabrication and test |

### 1.2 Inputs I added (engineering assumptions)

| # | Input | Value / basis |
|---|---|---|
| A1 | Ambient temperature | −40 to +85 °C (components chosen for 105–125 °C) |
| A2 | 12 V system transients | Cold crank to 6 V (ISO 16750-2 starting profile). **Suppressed** load dump ≤ 35 V. |
| A3 | 24 V system transients | **Suppressed** load dump ≤ 58 V (ISO 16750-2 test B with central clamp). ISO 7637-2 pulse 2a, up to +112 V / 2 Ω. |
| A4 | Unsuppressed load dump | Not covered (up to 202 V / 350 ms on 24 V). It needs a central clamp or a surge-stopper front end; see §11. |
| A5 | Reverse battery | −60 V continuous, no fuse blow, no damage |
| A6 | Input fuse | Board-level 8 A time-lag 5×20 mm. Also protects the TVS during an over-voltage event that lasts too long. |
| A7 | Load | Resistive or electronic load, up to 141 µF effective on board. External capacitance ≤ 1000 µF (soft-start 5.4 ms). |
| A8 | EMI target | Practical CISPR 25-friendly layout: input π-filter, tight hot loop, fsw below the AM band. Formal compliance needs lab test. |
| A9 | Switching frequency | 348 kHz. Fundamental is below the AM broadcast band (530 kHz). tON at 60 V is 239 ns, far above tON(min) of 60 ns. |
| A10 | Operating mode | FPWM (forced PWM: constant frequency, can sink current). Diode-emulation option on R17. |

---

## 2. IC selection: why the LM5146-Q1

| Criterion | LM5146-Q1 | Why it matters here |
|---|---|---|
| VIN abs max | 100 V (VIN, SW, ILIM, EN) | 60 V operating plus the TVS clamp (~80–97 V) without exceeding ratings. Meets the 80–100 V rule. |
| Qualification | AEC-Q100, wettable-flank VQFN-20 (RGY) | Automotive; solder joints can be inspected optically. |
| Architecture | Synchronous **controller**, external FETs | 25 W from a 60 V input dissipates ~2–2.6 W. External 5×6 mm FETs spread that heat; integrated-switch 60 V parts are at their thermal and current limit at 5 A. |
| Control | Voltage mode with **input feed-forward** (kFF = 15) | Loop bandwidth stays constant across the 10:1 input range (fc = 33 kHz from 6 V to 60 V; see §4.10). |
| tON(min) | 60 ns max | Duty cycle at 60 V is 8.3 % → tON = 239 ns. Plenty of margin at 348 kHz. |
| Low-dropout operation | tOFF(min) 200 ns; Dmax ~ 90 % | 6 V cold crank works (§4.7). |
| Current limit | Valley, RDS(on) sensing, temperature-compensated (+4500 ppm/°C), hiccup | No shunt, so no shunt loss. Tracks the FET's RDS(on) temperature coefficient. |
| Housekeeping | Precision EN/UVLO with hysteresis, SS/TRK, PGOOD, SYNCIN/SYNCOUT | Everything needed for automotive start-up sequencing. |
| Availability | TI direct and all major distributors; the non-Q1 LM5146 is a footprint-compatible fallback | Meets R10. |

**Alternatives considered:**
- **LM5145** (75 V): rejected. Too little margin above 60 V plus transients.
- **LM25148 / LM25149** (42 V): cannot cover a 60 V input.
- **Integrated-FET 60–65 V converters:** usually rated 60–70 V abs max (no transient margin) and ≤ 3–3.5 A.

---

## 3. Key component values

| Function | Ref | Value | Part (primary / alternate) | Key rating vs need |
|---|---|---|---|---|
| Controller | U1 | — | TI LM5146QRGYRQ1 | 100 V |
| High-side FET | Q1 | 100 V, 24 mΩ, Qg 12 nC | onsemi NVMFS6B25NLWFT1G / Infineon BSC160N10NS3G | 100 V ≥ 1.67 × 60 V |
| Low-side FET | Q2 | 100 V, 13 mΩ | onsemi NVMFS6B14NLWFT1G / Infineon BSC123N10LSG | 100 V |
| Power inductor | L1 | **6.8 µH**, 8.9 mΩ max, Isat 14 A | Coilcraft XAL1010-682MED (AEC-Q200) | Isat / IL,pk = 2.35 ≥ 1.3 |
| Output caps | C17–C24 | **8 × 22 µF / 25 V X7R 1210** (≈ 141 µF effective at 5 V) | Murata GCM32EC71E226KE36L / TDK CGA6P1X7R1E226M250AC | 25 V ≥ 1.5 × 5 V; 25 V part keeps ~80 % of C at 5 V |
| Input caps (converter side) | C4–C13 | **10 × 4.7 µF / 100 V X7S 1210** | TDK CGA6M3X7S2A475K200AB / Murata GCM32DC72A475KE02L | 100 V ≥ 1.5 × 60 V = 90 V |
| HF input bypass | C14 | 100 nF / 100 V 0603 | Murata GCM188R72A104KA64D | 100 V |
| π-filter inductor | L2 | 2.2 µH, 14.5 mΩ, Isat 9.2 A | Coilcraft XAL5030-222MEC / Würth 74438357022 | Isat 9.2 A ≥ 1.3 × 4.73 A |
| π-filter caps | C1, C2 | 2 × 4.7 µF / 100 V | as C4 | 100 V |
| Damping / bulk | C3 | 100 µF / 100 V Al-e, ESR ≈ 0.1–0.25 Ω | Panasonic EEU-FR2A101 / Nichicon UPW2A101MPD | 100 V |
| Feedback divider | R10 / R11 | **10.5 kΩ / 2.00 kΩ, 0.1 %, 25 ppm** → VOUT = 5.004 V | Panasonic ERA-3VEB1052V / ERA-3VEB202V | see §5 |
| Loop injection | R12 | 10 Ω 1 % (Kelvin pick-off at the COUT bank) | | |
| Type-III compensation | R13, C29, C30, R14, C31 | 4.75 kΩ, 12 nF, 180 pF, 330 Ω, 2.7 nF | Murata C0G/X7R | |
| fsw | R8 | 28.7 kΩ → 348 kHz | | |
| Soft-start | C26 | 68 nF → 5.4 ms | | |
| UVLO | R6 / R7 | 49.9 kΩ (1206, 200 V) / 13.3 kΩ → on 5.70 V, off 5.20 V | | EN pin sees 21 V at a 100 V transient |
| Current limit | R9 / C28 | 422 Ω / 15 pF C0G → 6.0 A min, 8.9 A typ, 12.3 A max | | |
| Bootstrap / VCC | C15 / C27 | 100 nF 25 V / 2.2 µF 25 V | | |
| Input fuse | F1 | 8 A time-lag 5×20, 250 V | Littelfuse 0215008.MXP / Bel 5HT 8-R; holder Schurter 0031.8201 | 4.73 A max input current → 59 % loading |
| Input TVS | D1 | **Bidirectional**, VRWM 60 V, VBR 66.7 V min, Vc 96.8 V | Littelfuse TPSMD60CA-E (3 kW, AEC-Q101) / SMCJ60CA | No conduction at 60 V; clamps below 100 V |
| Reverse polarity | Q3, D2, R1 | Low-side N-FET (13 mΩ) + 12 V zener + 47 kΩ | NVMFS6B14NLWFT1G, BZT52C12Q, 47 kΩ 1206 | −60 V blocking; 0.38 W loss at 6 V / 4.7 A |
| Output TVS | D3 | SMAJ6.0A (VRWM 6 V) | Littelfuse SMAJ6.0A | Catches output over-voltage and back-feed spikes |
| Snubber (DNP) | R4 / C16 | 2.2 Ω anti-surge 0.66 W / 220 pF C0G | Panasonic ERJ-P08J2R2V / Murata GCM2165C2A221JA16D | 0.28 W at 60 V |

The full BOM with tolerances, ratings and alternates is in `docs/BOM.md` and `fab/BOM_BUCK_25W_5V5A.csv`.

---

## 4. Calculations (summary of `calc/design_calcs_report.txt`)

### 4.1 Switching frequency
- RT = 10⁴ / fsw[kHz] gives 28.7 kΩ and **fsw = 348.4 kHz**.
- At 60 V: D = 0.083, tON = 239 ns (tON(min) = 60 ns).

### 4.2 Inductor: 30–40 % ripple at 24 V → 5.68–7.57 µH; chose 6.8 µH

| VIN | ΔIL | % of 5 A | IL,pk |
|---|---|---|---|
| 6 V | 0.35 A | 7 % | 5.18 A |
| 12 V | 1.23 A | 25 % | 5.62 A |
| **24 V** | **1.67 A** | **33.4 % ✔** | 5.84 A |
| 48 V | 1.89 A | 38 % | 5.95 A |
| 60 V | 1.93 A | 39 % | 5.97 A |

- Isat 14 A / 5.97 A = **2.35 ≥ 1.3 ✔**. It also covers the maximum current-limit peak of 13.2 A.
- IL,rms = 5.03 A, giving 0.29 W of DCR loss (hot).

### 4.3 Output capacitors
- 8 × 22 µF / 25 V X7R gives about 141 µF effective at 5 V bias. A 10 V part would keep only ~45–55 %, which is why 25 V parts are used.
- Output ripple at 60 V (worst case): **5.7 mVpp ≤ 50 mVpp ✔**.
- RMS ripple current: 0.56 A total, 70 mA per capacitor.
- Load transient estimate at fc = 35 kHz:
  - 2.5 A step: ≈ 81 mV (1.6 %)
  - 5 A step: ≈ 161 mV

### 4.4 Input capacitors
Ten 4.7 µF / 100 V X7S parts, with effective capacitance after DC-bias derating:

| VIN | Cin,eff | ΔVin, converter side | ICin,rms |
|---|---|---|---|
| 10–12 V (D ≈ 0.5, worst) | ≈ 40 µF | 87 mVpp | 2.5 A (≈ 0.25 A per capacitor) |
| 24 V | 32.9 µF | 72 mVpp | 2.03 A |
| 60 V | 16.4 µF | 67 mVpp | 1.38 A |

- Converter-side ripple is **≤ 87 mVpp across the whole range, which is ≤ 100 mVpp ✔**.
- Rating: 100 V ≥ 1.5 × 60 V ✔.

### 4.5 Input π-filter
- 2.2 µH with 2 × 4.7 µF: fres = 41.8 kHz, giving **36.8 dB** of attenuation at fsw.
- Ripple at the input terminals is about **1 mVpp**.
- Middlebrook stability check (the filter's output impedance must stay well below the converter's negative input impedance):
  - Converter |Zin| at 6 V = 1.27 Ω, so the limit is |Zin|/3 = 0.42 Ω.
  - With C3 (100 µF, ESR 0.1–0.25 Ω) the peak filter Zout is 0.27–0.29 Ω ✔.
  - **ESR must stay ≤ ~0.3 Ω**. EEU-FR2A101 is about 0.1–0.2 Ω. Do not substitute an ultra-low-ESR polymer capacitor: it removes the damping.

### 4.6 MOSFET losses

| VIN | Q1 conduction + switching | Q2 conduction + dead time | Gate-drive LDO (in U1) |
|---|---|---|---|
| 6 V | 0.75 + 0.08 W | 0.08 + 0.04 W | 0.07 W |
| 24 V | 0.19 + 0.31 W | 0.39 + 0.04 W | 0.27 W |
| 60 V | 0.08 + 0.77 W | 0.45 + 0.04 W | 0.67 W |

### 4.7 Cold crank
- At 6 V input: 4.73 A input current and 190 mV drop through the fuse, Q3 and L2.
- At Dmax ≈ 90 % the controller needs 5.81 V, so the converter regulates down to a **6.0 V** source ✔.
- UVLO turns off at 5.2 V.

### 4.8 UVLO, soft-start and PGOOD
- VIN(on) = 5.70 V, VIN(off) = 5.20 V (10 µA hysteresis current).
- Soft-start tSS = 5.44 ms; inrush into COUT is 0.13 A.
- PGOOD is open-drain, pulled up to VOUT through 20 kΩ, and brought out on J3.

### 4.9 Current limit
- RILIM = (Ilim − ΔIL/2) × RDS(on),max / IRDSON,min gives **422 Ω**.
- Output current limit:

  | Case | Limit |
  |---|---|
  | Minimum (cold, worst tolerance) | 6.0 A |
  | Typical | 8.9 A |
  | Maximum | 12.3 A |

- A hard short goes into hiccup mode.
- CILIM = 6 ns / RILIM, giving 15 pF.

### 4.10 Compensation (Type III)
- f0 = 5.14 kHz, target fc = 35 kHz, Kmid = 0.454.
- Values: RC1 = 4.75 kΩ, CC1 = 12 nF, CC2 = 180 pF, RC2 = 330 Ω, CC3 = 2.7 nF.
- Small-signal model across the full grid, VIN = 6 / 12 / 24 / 48 / 60 V and IOUT = 0.5 / 5 A:

  | Metric | Value |
  |---|---|
  | Crossover fc | 33.1 kHz |
  | Phase margin | 57–59° |
  | Gain margin | 21.6 dB |

- Feed-forward makes the loop independent of VIN.

### 4.11 Efficiency estimate

| VIN | 6 V | 12 V | 24 V | 48 V | 60 V |
|---|---|---|---|---|---|
| Losses | 2.31 W | 1.67 W | 1.74 W | 2.30 W | 2.62 W |
| η | 91.5 % | 93.7 % | **93.5 %** | 91.6 % | 90.5 % |

---

## 5. DC accuracy (R5): ±2 % with 1 % resistors?

- VOUT = VREF × (1 + RFB1/RFB2), with VREF = 0.8 V ±1 %. The nominal set-point error is +0.08 %.

| Resistor tolerance | Worst case | RSS |
|---|---|---|
| 1 % | **2.68 %, fails** | 1.55 %, passes |
| 0.1 % (fitted) | **1.17 %, passes** | 1.01 % |

**Decision:** a 1 % divider meets ±2 % only statistically (RSS), not worst-case, because VREF alone uses half the budget.
- The BOM fits **0.1 % / 25 ppm thin-film** resistors (ERA-3V) for R10 and R11 only. This costs a few cents more and guarantees ±1.2 %.
- All other resistors are 1 %.
- If 1 % parts must be used, the requirement is still met on an RSS basis.

---

## 6. Derating compliance

| Item | Requirement | Design | Margin |
|---|---|---|---|
| L1 Isat | ≥ 1.3 × 5.97 A = 7.8 A | 14 A | 2.35× ✔ |
| L2 Isat | ≥ 1.3 × 4.73 A = 6.1 A | 9.2 A | 1.95× ✔ |
| CIN, CF voltage | ≥ 1.5 × 60 V = 90 V | 100 V X7S | ✔ |
| C3 voltage | ≥ 90 V | 100 V | ✔ |
| COUT voltage | ≥ 7.5 V | 25 V | 3.3× ✔ (also limits DC-bias loss) |
| C14, C25 | ≥ 90 V | 100 V | ✔ |
| Q1, Q2, Q3 VDS | 80–100 V | 100 V | 1.67× at 60 V; worst TVS clamp 96.8 V ≤ 100 V ✔ |
| U1 | 80–100 V | 100 V abs max | ✔ |
| R6 (sees VIN) | 60 V + transients | 1206, 200 V working | ✔ |
| Fuse | ~ 1.25–1.5 × Iin,max | 8 A vs 4.73 A | 59 % loading ✔ |
| TVS VRWM | ≥ VIN,max | 60 V | Starts conducting at 66.7 V min ✔ |

---

## 7. Protection

1. **Fuse F1** (8 A T) clears faults upstream of everything except J1.
2. **Bidirectional TVS D1**: VBR 66.7 V min, Vc 96.8 V at 31 A.
   - ISO 7637-2 pulse 2a (+112 V / 2 Ω) drives ≈ 11 A, giving Vc ≈ 80 V. That is below the 100 V ratings.
   - Bidirectional so that a reversed battery does not forward-bias the TVS and blow the fuse.
3. **Reverse polarity, Q3**: low-side N-MOSFET in the return path.
   - Gate is driven from VIN_F through 47 kΩ and clamped by a 12 V zener.
   - Conducts with 13 mΩ in normal polarity; blocks −60 V when reversed.
   - No diode drop at cold crank.
4. **UVLO with hysteresis**: the converter cannot start or chatter on a sagging battery.
5. **Valley current limit and hiccup**: short circuit, overload.
6. **Output TVS D3**: protects the 5 V load against back-feed and inductive kicks on the output harness.
7. **Soft-start** limits inrush. **PGOOD** is available for sequencing. **EN** on J3 (pull low = off).

---

## 8. Thermal

| Part | Dissipation at 60 V / 5 A | Expected rise* |
|---|---|---|
| Q1 | 0.85 W | ≈ 30–35 °C |
| Q2 | 0.49 W | ≈ 20 °C |
| U1 (mostly gate-drive LDO) | ≈ 0.75 W | ≈ 25–30 °C |
| L1 | ≈ 0.35 W (DCR + core) | ≈ 15 °C |
| Q3 (at 6 V input) | 0.38 W | ≈ 15 °C |

\* Rises assume the 4-layer board with a 1 oz solid GND inner plane and the pour areas used here (≈ 35–45 °C/W for an SO-8FL on its pour).

- Worst case is 60 V input at 85 °C ambient, which puts Tj near 120 °C. That is inside the 150/175 °C limits.
- Above ~48 V continuous at 85 °C, fit a small heat-sink pad or forced air if a longer life margin is wanted.
- U1's exposed pad has 4 thermal vias into the GND planes.

---

## 9. EMI and layout considerations

### Hot loop
- The hot loop is CIN row A + C14 → Q1 drain → Q1 source / SW → Q2 drain → Q2 source → GND.
- It is closed on the top layer through ≈ 10 × 8 mm. C14 (100 nF) sits right at the Q1/Q2 junction.
- Row-B input capacitors return through GND vias into In1 directly underneath.

### Stack-up and layer use

| Layer | Use |
|---|---|
| L1 (F.Cu) | Components and power pours |
| L2 (In1) | **Solid GND**, no routing |
| L3 (In2) | HO / LO gate drive, VIN feed to U1, GND fill |
| L4 (B.Cu) | FB_TOP Kelvin sense, PGOOD, VCC pull-up, GND fill |

There are 376 GND stitching vias on a 3 mm grid, plus via fences at every capacitor ground pad.

### Switch node
- The SW copper is kept small: Q1 source, Q2 drain and L1 pin only.
- SW is on the top layer only, with **no SW vias**.
- Analog parts (FB, COMP, RT, SS) are on the opposite side of U1 from SW and HO.

### Gate drive
- HO/SW leave U1 as a pair. BST/SW go to CBST (C15) right at the pins.
- HO and LO drop to In2 through 0.5 mm vias, which TI allows, and run as 0.5 mm traces.
- **Known compromise:** the LM5146 pin order (SW, HO, BST … VCC, LO, PGND on one side) forces LO to be ≈ 30 mm long on In2 to reach Q2's gate. It runs directly over GND, which keeps its inductance low.
  - R2 and R3 are 0 Ω placeholders. A 2.2–4.7 Ω value in R2 slows the high-side turn-on dv/dt if Q2 shows Cdv/dt-induced turn-on during bring-up (§10, step 9).

### Feedback
- VOUT is sensed at the centre of the COUT bank through R12 (RINJ 10 Ω).
- The sense trace returns on B.Cu, away from SW, to the divider at U1's FB pin.
- AGND and PGND join only at U1's exposed pad.

### Filtering and frequency
- The π-filter (L2, C1/C2) with C3 damping sits between the connector and the converter.
- fsw = 348 kHz is below the AM band. The 2nd–4th harmonics (0.70–1.39 MHz) fall inside it; the π-filter attenuates them.
- To place harmonics precisely, sync to an external clock: fit R17 as the SYNC input point, remove R16, and drive from J3.
- **The LM5146-Q1 has no spread spectrum.**
- Snubber footprint R4/C16 is provided (DNP).

### Clearance (IPC-2221B)
- Nets above 30 V (VIN_RAW, VIN_F, VIN_RTN, VIN, Q3_G) and the switch-node group (SW, BST, HO, HO_G, SNB, ILIM) keep **0.4 mm** to every other net.
- That is above B4 / A7 (0.13 mm) for 31–100 V, at solder-mask-covered spacing.
- Inside the switch-node group 0.2 mm is used, because those nets stay within 7.5 V of each other.
- Inside U1's courtyard, 0.15 mm (the QFN pitch). All enforced as custom DRC rules (`.kicad_dru`).

### Current capacity
| Path | Width | Note |
|---|---|---|
| VIN pour | ≈ 7 mm | |
| SW pour | ≈ 10 mm | |
| VOUT pour | ≈ 9.6 mm | |
| GND | full planes | |

- 1 oz copper carries 5 A with < 10 °C rise in ≥ 2.5 mm (IPC-2152), so 1 oz outer copper is sufficient.
- 2 oz outer copper is optional and lowers temperatures further.

---

## 10. Bring-up and test plan (test points: TP1 VIN, TP2 SW, TP3 VOUT, TP4/TP5 GND, TP6 FB_TOP)

1. **Visual / AOI.** Check D1 and Q3 orientation and that the U1 EP solder is complete (wettable flanks).
2. **Unpowered resistance checks.**
   - VIN to GND > 100 kΩ after the caps charge.
   - VOUT to GND ≈ 12.5 kΩ (feedback divider).
   - SW to GND not shorted.
3. **First power.** 12 V source limited to 100 mA, EN held low by shorting J3 pins 1–2. Input current should be < 1 mA (Q3 on, U1 in shutdown).
4. **Enable.**
   - VCC at C27 = 7.5 V.
   - SS ramps over ~5 ms.
   - VOUT = 5.00 V ± 1.2 %. PGOOD goes high and LED D4 lights.
5. **UVLO.** Sweep VIN slowly up and down. Expect turn-on at 5.7 V and turn-off at 5.2 V.
6. **Load and line sweep.**
   - Load 0 → 5 A at VIN = 6, 12, 24, 48 and 60 V.
   - Record efficiency (target ≈ 93.5 % at 24 V / 5 A) and regulation.
7. **Ripple.** Measure with the tip-and-barrel method across C21/C22 at 20 MHz bandwidth. Expect < 10 mVpp; spec 50 mVpp.
8. **Input ripple.** Measure at TP1 (converter side, < 100 mVpp) and at J1 (≈ 1–5 mVpp).
9. **Switch node at 60 V / 5 A** (TP2, short ground spring).
   - Ringing overshoot should be < 80 V. If it is higher, fit R4/C16 (start at 2.2 Ω / 220 pF, then tune).
   - Probe Q2 VGS during high-side turn-on. The spike should be < 1 V; if not, put 2.2–4.7 Ω in R2.
10. **Loop response.**
    - Inject 20–50 mVpp across R12, between TP3 (VOUT) and TP6 (FB_TOP), with an isolated injection transformer.
    - Target fc ≈ 30–35 kHz, PM ≥ 45°, GM ≥ 10 dB at 6, 24 and 60 V.
11. **Load transient.** 2.5 ↔ 5 A at 1 A/µs; expect < ±100 mV.
12. **Current limit.**
    - Increase load until VOUT folds. The limit should be between 6 and 12 A.
    - Hard short at 24 V and 60 V: expect hiccup and no damage.
13. **Reverse polarity.** Apply −60 V through a current-limited source. Leakage should be ~0 and nothing should be damaged.
14. **Transients (lab).** ISO 7637-2 pulses 1, 2a and 3a/3b, and ISO 16750-2 suppressed load dump at 35 V (12 V system) and 58 V (24 V system).
15. **Thermal.** 60 V / 5 A for 30 min at room temperature. Use an IR camera on Q1, Q2, U1 and L1, then extrapolate to 85 °C.

---

## 11. Risks, open items and options

| Item | Note / action |
|---|---|
| Unsuppressed load dump (A4) | The TVS cannot absorb an unsuppressed 24 V load dump (≈ 202 V, up to 350 ms). Use it only behind a central clamp, or add a surge stopper (for example LM5069 or LTC4366) for stand-alone use. |
| LO route length (~30 mm) | Verify Q2 VGS at 60 V (test step 9). Mitigations are already designed in: R2/R3. |
| Gate-drive LDO loss at 60 V (0.67 W in U1) | Acceptable. VCC cannot be back-biased from the 5 V output (VCC = 7.5 V). |
| L1 alternate | Cyntec VCHA105D-6R8MS6 has a different land pattern. Only Coilcraft XAL1010 drops into the footprint (XAL1010-682MED). |
| MOSFET MPNs | The NVMFS6B25NLT1G and NVMFS6B14NLT1G variants are obsolete. **Order the -WFT1G (wettable flank) MPNs** listed in the BOM. |
| C3 substitution | Keep ESR within 0.1–0.3 Ω (π-filter damping, §4.5). |
| EMI | No spread spectrum. If CISPR 25 class 4/5 is required, add a CM choke at J1 and test. |
| Accuracy | R10/R11 must be 0.1 % for a worst-case ±2 %; see §5. |

---

## 12. Fabrication and assembly notes

### PCB fabrication

| Parameter | Value |
|---|---|
| Layers | 4 |
| Thickness | 1.6 mm |
| Material | FR-4, Tg ≥ 150 °C (Tg 170 °C recommended for automotive) |
| Copper | 1 oz all layers (2 oz outer optional) |
| Finish | ENIG |
| Solder mask / silkscreen | Green / white |
| Minimum track / space | 0.2 / 0.15 mm (U1 fan-out only) |
| Minimum drill | 0.2 mm (U1 EP thermal vias); other vias 0.25–0.3 mm |
| Via treatment | Tent vias on both sides; U1 EP vias tented or plugged from the bottom |
| Electrical test | 100 % |
| Board size / holes | 104 × 65 mm, 4 × M3 |
| Origin | Gerber/drill/P&P origin is the bottom-left board corner |

### Outputs (in `fab/`)

| Path | Contents |
|---|---|
| `gerbers/` | RS-274X Gerbers, X2 job file, Excellon PTH/NPTH drill files and drill maps. Zipped as `BUCK_25W_5V5A_gerbers_drill.zip`. |
| `assembly/` | SMD pick-and-place CSV (DNP excluded), IPC-2581, assembly drawing PDF, per-layer PDFs |
| `BOM_BUCK_25W_5V5A.csv` | BOM, plus `docs/BOM.md` |
| `BUCK_25W_5V5A_schematic.pdf` | Schematic |
| `BUCK_25W_5V5A.step` | 3D model |
| `renders/*.png` | Board renders |
| `drc_report.txt`, `erc_report.txt` | Check reports |

### Assembly
- SMT on the top side only.
- THT parts, hand or selective solder: J1, J2, J3, F1 clips, C3.
- **DNP:** R4, C16 (snubber), R17 (DEM/SYNC option).
- TP1–TP6 are bare pads (probe or wire loop).
- Terminal blocks: pin 1 is the return/GND on both J1 and J2. Polarity is printed on the silkscreen (VIN+ / RTN−, VOUT+ / GND). Wire entry faces the board edge.

---

## 13. Regenerating the design

Run from `hardware/`:
```powershell
python scripts\gen_schematic.py
E:\Kicad\bin\python.exe scripts\gen_pcb.py
python scripts\gen_project.py
python scripts\make_fab.py
python scripts\gen_bom.py
```
`make_fab.py` refills zones, runs ERC/DRC with schematic parity and exports every output. Change parts and nets **only** in `design_data.py`.

---

## 14. Sources

- TI LM5146-Q1 datasheet (SNVSB12): <https://www.ti.com/lit/ds/symlink/lm5146-q1.pdf>. Product page: <https://www.ti.com/product/LM5146-Q1>
- onsemi NVMFS6B25NL datasheet: <https://www.onsemi.com/download/data-sheet/pdf/nvmfs6b25nl-d.pdf>. NVMFS6B14NL: <https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/7160/NVMFS6B14NLD.PDF>
- Coilcraft XAL1010: <https://www.coilcraft.com/pdfs/xal1010.pdf>. XAL5030 (XAL50xx): <https://www.coilcraft.com/pdfs/xal50xx.pdf>
- Littelfuse TPSMD60CA-E: <https://www.littelfuse.com/products/overvoltage-protection/tvs-diodes/automotive-tvs-diodes/tpsmd-e/tpsmd60ca-e>. SMCJ60CA: <https://www.littelfuse.com/products/tvs-diodes/surface-mount/smcj/smcj60c.aspx>
- Littelfuse 215 series 8 A fuse: <https://www.littelfuse.com/products/fuses-overcurrent-protection/fuses/cartridge-fuses/5x20mm-fuses-cartridge-fuses/215/0215008>
- Panasonic EEU-FR2A101: <https://www.digikey.de/en/products/detail/panasonic-industry/EEU-FR2A101/9921030>
- IPC-2221B (spacing), IPC-2152 (current capacity), ISO 7637-2 and ISO 16750-2 (automotive transients). Standards are referenced, not reproduced.
