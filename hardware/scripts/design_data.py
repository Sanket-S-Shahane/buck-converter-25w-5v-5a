"""
Single source of truth for the 25 W LM5146-Q1 buck (6-60 V -> 5 V / 5 A).
Used by gen_schematic.py, gen_pcb.py and gen_bom.py so the schematic, PCB and BOM always agree.

Each part:  ref, value, lib_id (schematic symbol), footprint (lib:name), pins {pin_number: net},
            mfr, mpn, alt (second source), desc, dnp, block (schematic block), sch (x, y) position.
"""

PROJECT = "BUCK_25W_5V5A"
TITLE = "25 W Synchronous Buck 6-60 V to 5 V / 5 A (LM5146-Q1)"
REV = "A"
DATE = "2026-12-10"

FP = {
    "R0603": "Resistor_SMD:R_0603_1608Metric",
    "R1206": "Resistor_SMD:R_1206_3216Metric",
    "C0603": "Capacitor_SMD:C_0603_1608Metric",
    "C0805": "Capacitor_SMD:C_0805_2012Metric",
    "C1210": "Capacitor_SMD:C_1210_3225Metric",
    "CP10": "Capacitor_THT:CP_Radial_D10.0mm_P5.00mm",
    "SO8FL": "Package_TO_SOT_SMD:TDSON-8-1",
    "RGY20": "Package_DFN_QFN:Texas_RGY_R-PVQFN-N20_EP2.05x3.05mm_ThermalVias",
    "XAL1010": "Inductor_SMD:L_Coilcraft_XAL1010-XXX",
    "XAL5030": "Inductor_SMD:L_Coilcraft_XAL5030-XXX",
    "SMC": "Diode_SMD:D_SMC",
    "SMA": "Diode_SMD:D_SMA",
    "SOD123": "Diode_SMD:D_SOD-123",
    "LED0603": "LED_SMD:LED_0603_1608Metric",
    "TB2": "TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal",
    "FUSE": "Fuse:Fuseholder_Cylinder-5x20mm_Schurter_0031_8201_Horizontal_Open",
    "HDR3": "Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical",
    "TP": "TestPoint:TestPoint_THTPad_D2.0mm_Drill1.0mm",
    "MH": "MountingHole:MountingHole_3.2mm_M3",
}

# Nets carrying >= 60 V (input side, switch node, bootstrap/high-side gate) -> HV clearance rules
HV_NETS = ["VIN_RAW", "VIN_F", "VIN_RTN", "VIN", "Q3_G"]
# Switch-node group: swings 0..60 V vs GND, but stays within ~VCC (7.5 V) of each other
SWN_NETS = ["SW", "BST", "HO", "HO_G", "SNB", "ILIM"]
POWER_NETS = ["VIN_RAW", "VIN_F", "VIN_RTN", "VIN", "SW", "VOUT", "GND"]


def P(ref, value, lib_id, fp, pins, mfr="", mpn="", desc="", alt="", dnp=False, block="", tol="", rating=""):
    return dict(ref=ref, value=value, lib_id=lib_id, fp=FP.get(fp, fp), pins=pins, mfr=mfr, mpn=mpn,
                desc=desc, alt=alt, dnp=dnp, block=block, tol=tol, rating=rating)


R, C, CP, L = "Device:R", "Device:C", "Device:C_Polarized", "Device:L"

PARTS = [
    # ------------------------------------------------------------------ input protection & filter
    P("J1", "VIN 6-60V", "Connector_Generic:Conn_01x02", "TB2", {"1": "VIN_RTN", "2": "VIN_RAW"},
      "Phoenix Contact", "1715721", "Terminal block MKDS 1,5/2-5,08, 2-pos, 5.08 mm, 13.5 A", "Wurth 691137710002",
      block="IN", rating="13.5 A / 320 V"),
    P("F1", "8A T", "Device:Fuse", "FUSE", {"1": "VIN_RAW", "2": "VIN_F"},
      "Littelfuse", "0215008.MXP", "Fuse 5x20 mm time-lag 8 A 250 V (AC/DC); holder Schurter 0031.8201 (2 clips)",
      "Bel Fuse 5HT 8-R", block="IN", rating="8 A / 250 V"),
    P("D1", "TPSMD60CA-E", "Device:D_TVS", "SMC", {"1": "VIN_F", "2": "VIN_RTN"},
      "Littelfuse", "TPSMD60CA-E", "TVS bidirectional 3000 W, VRWM 60 V, VBR 66.7-73.7 V, Vc 96.8 V, AEC-Q101, DO-214AB",
      "Littelfuse SMCJ60CA (1500 W, industrial)", block="IN", rating="60 V VRWM"),
    P("Q3", "NVMFS6B14NLWFT1G", "buck25w:NMOS_SO8FL", "SO8FL", {"1": "GND", "2": "GND", "3": "GND", "4": "Q3_G", "5": "VIN_RTN"},
      "onsemi", "NVMFS6B14NLWFT1G", "N-MOSFET 100 V 13 mOhm SO-8FL WF, AEC-Q101 - reverse-polarity protection (low side)",
      "Infineon BSC123N10LSG (industrial)", block="IN", rating="100 V"),
    P("R1", "47k", R, "R1206", {"1": "VIN_F", "2": "Q3_G"}, "Yageo", "AC1206FR-0747KL",
      "Thick film 47 k 1 % 1206 AEC-Q200 (200 V)", block="IN", tol="1%", rating="0.25 W / 200 V"),
    P("D2", "BZT52C12", "Device:D_Zener", "SOD123", {"1": "Q3_G", "2": "GND"}, "Diodes Inc.", "BZT52C12Q-7-F",
      "Zener 12 V 500 mW SOD-123 AEC-Q101 (Q3 VGS clamp)", "Nexperia BZT52H-C12", block="IN", tol="5%"),
    P("C1", "4.7u/100V", C, "C1210", {"1": "VIN_F", "2": "GND"}, "TDK", "CGA6M3X7S2A475K200AB",
      "MLCC 4.7 uF 100 V X7S 1210 AEC-Q200 (pi-filter CF)", "Murata GCM32DC72A475KE02L", block="IN", tol="10%", rating="100 V"),
    P("C2", "4.7u/100V", C, "C1210", {"1": "VIN_F", "2": "GND"}, "TDK", "CGA6M3X7S2A475K200AB",
      "MLCC 4.7 uF 100 V X7S 1210 AEC-Q200 (pi-filter CF)", "Murata GCM32DC72A475KE02L", block="IN", tol="10%", rating="100 V"),
    P("L2", "2.2uH", L, "XAL5030", {"1": "VIN_F", "2": "VIN"}, "Coilcraft", "XAL5030-222MEC",
      "Shielded inductor 2.2 uH 20 %, 14.5 mOhm max, Isat 9.2 A, Irms 7.2 A (EMI pi-filter)", "Wurth 74438357022",
      block="IN", tol="20%", rating="9.2 A sat"),
    P("C3", "100u/100V", CP, "CP10", {"1": "VIN", "2": "GND"}, "Panasonic", "EEU-FR2A101",
      "Al-electrolytic 100 uF 100 V 105 C low-ESR, D10 x 20 mm, P5.0 (input damping / bulk)", "Nichicon UPW2A101MPD",
      block="IN", tol="20%", rating="100 V"),
    # ------------------------------------------------------------------ converter input caps
    *[P(f"C{n}", "4.7u/100V", C, "C1210", {"1": "VIN", "2": "GND"}, "TDK", "CGA6M3X7S2A475K200AB",
        "MLCC 4.7 uF 100 V X7S 1210 AEC-Q200 (CIN)", "Murata GCM32DC72A475KE02L", block="CIN", tol="10%", rating="100 V")
      for n in range(4, 14)],
    P("C14", "100n/100V", C, "C0603", {"1": "VIN", "2": "GND"}, "Murata", "GCM188R72A104KA64D",
      "MLCC 0.1 uF 100 V X7R 0603 AEC-Q200 (HF decoupling at Q1 drain)", "TDK CGA3E3X7S2A104K080AB", block="CIN",
      tol="10%", rating="100 V"),
    # ------------------------------------------------------------------ power stage
    P("Q1", "NVMFS6B25NLWFT1G", "buck25w:NMOS_SO8FL", "SO8FL", {"1": "SW", "2": "SW", "3": "SW", "4": "HO_G", "5": "VIN"},
      "onsemi", "NVMFS6B25NLWFT1G", "N-MOSFET 100 V 24 mOhm, Qg 12 nC, SO-8FL WF, AEC-Q101 (high side)",
      "Infineon BSC160N10NS3G", block="PWR", rating="100 V"),
    P("Q2", "NVMFS6B14NLWFT1G", "buck25w:NMOS_SO8FL", "SO8FL", {"1": "GND", "2": "GND", "3": "GND", "4": "LO_G", "5": "SW"},
      "onsemi", "NVMFS6B14NLWFT1G", "N-MOSFET 100 V 13 mOhm SO-8FL WF, AEC-Q101 (low side / sync rectifier)",
      "Infineon BSC123N10LSG", block="PWR", rating="100 V"),
    P("R2", "0R", R, "R0603", {"1": "HO", "2": "HO_G"}, "Yageo", "AC0603JR-070RL",
      "Jumper 0 Ohm 0603 (HO gate resistor, tune 2.2 Ohm for EMI)", block="PWR"),
    P("R3", "0R", R, "R0603", {"1": "LO", "2": "LO_G"}, "Yageo", "AC0603JR-070RL",
      "Jumper 0 Ohm 0603 (LO gate resistor)", block="PWR"),
    P("C15", "100n/25V", C, "C0603", {"1": "BST", "2": "SW"}, "Murata", "GCM188R71E104KA57D",
      "MLCC 0.1 uF 25 V X7R 0603 AEC-Q200 (bootstrap)", block="PWR", tol="10%", rating="25 V"),
    P("R4", "2R2", R, "R1206", {"1": "SW", "2": "SNB"}, "Panasonic", "ERJ-P08J2R2V",
      "RC snubber R 2.2 Ohm 1206 anti-surge 0.66 W - DNP, fit only if SW ringing needs damping (P = C*VIN^2*fsw)",
      dnp=True, block="PWR", tol="5%", rating="0.66 W"),
    P("C16", "220p/100V", C, "C0805", {"1": "SNB", "2": "GND"}, "Murata", "GCM2165C2A221JA16D",
      "RC snubber C 220 pF 100 V C0G 0805 - DNP (0.28 W in R4 at 60 V; tune to 2-4x Coss(Q2) on the bench)", dnp=True, block="PWR", tol="5%", rating="100 V"),
    P("L1", "6.8uH", L, "XAL1010", {"1": "SW", "2": "VOUT"}, "Coilcraft", "XAL1010-682MED",
      "Shielded power inductor 6.8 uH 20 %, DCR 8.9 mOhm max, Isat 14 A, Irms 14 A, AEC-Q200",
      "Cyntec VCHA105D-6R8MS6 (different land pattern)", block="PWR", tol="20%", rating="14 A sat"),
    *[P(f"C{n}", "22u/25V", C, "C1210", {"1": "VOUT", "2": "GND"}, "Murata", "GCM32EC71E226KE36L",
        "MLCC 22 uF 25 V X7R 1210 AEC-Q200 (COUT)", "TDK CGA6P1X7R1E226M250AC", block="COUT", tol="10%", rating="25 V")
      for n in range(17, 25)],
    P("D3", "SMAJ6.0A", "Device:D", "SMA", {"1": "VOUT", "2": "GND"}, "Littelfuse", "SMAJ6.0A",
      "TVS unidirectional 400 W VRWM 6.0 V SMA (output over-voltage / ESD clamp)", "Vishay SMA6J6.0A", block="COUT",
      rating="6 V VRWM"),
    P("J2", "VOUT 5V 5A", "Connector_Generic:Conn_01x02", "TB2", {"1": "GND", "2": "VOUT"},
      "Phoenix Contact", "1715721", "Terminal block MKDS 1,5/2-5,08, 2-pos, 5.08 mm, 13.5 A", "Wurth 691137710002",
      block="COUT", rating="13.5 A"),
    P("R5", "2k2", R, "R0603", {"1": "VOUT", "2": "LED_A"}, "Yageo", "AC0603FR-072K2L", "Thick film 2.2 k 1 % 0603",
      block="COUT", tol="1%"),
    P("D4", "GREEN", "Device:LED", "LED0603", {"1": "GND", "2": "LED_A"}, "Lite-On", "LTST-C191KGKT",
      "LED green 0603 (VOUT present)", "Wurth 150060GS75000", block="COUT"),
    # ------------------------------------------------------------------ controller
    P("U1", "LM5146-Q1", "buck25w:LM5146-Q1", "RGY20",
      {"1": "EN", "2": "RT", "3": "SS", "4": "COMP", "5": "FB", "6": "GND", "7": "", "8": "SYNCIN",
       "9": "", "10": "PGOOD", "11": "ILIM", "12": "GND", "13": "LO", "14": "VCC", "15": "GND", "16": "",
       "17": "BST", "18": "HO", "19": "SW", "20": "VIN", "21": "GND"},
      "Texas Instruments", "LM5146QRGYRQ1", "100 V synchronous buck controller, VQFN-20 3.5x4.5 wettable flank, AEC-Q100",
      block="CTRL"),
    P("C25", "100n/100V", C, "C0603", {"1": "VIN", "2": "GND"}, "Murata", "GCM188R72A104KA64D",
      "MLCC 0.1 uF 100 V X7R 0603 (U1 VIN pin)", block="CTRL", tol="10%", rating="100 V"),
    P("R6", "49k9", R, "R1206", {"1": "VIN", "2": "EN"}, "Yageo", "AC1206FR-0749K9L",
      "RUV1 49.9 k 1 % 1206 (200 V) - UVLO on 5.7 V / off 5.2 V", block="CTRL", tol="1%"),
    P("R7", "13k3", R, "R0603", {"1": "EN", "2": "GND"}, "Yageo", "AC0603FR-0713K3L", "RUV2 13.3 k 1 % 0603",
      block="CTRL", tol="1%"),
    P("R8", "28k7", R, "R0603", {"1": "RT", "2": "GND"}, "Yageo", "AC0603FR-0728K7L", "RRT 28.7 k 1 % -> 348 kHz",
      block="CTRL", tol="1%"),
    P("C26", "68n", C, "C0603", {"1": "SS", "2": "GND"}, "Murata", "GCM188R71H683KA57D", "CSS 68 nF 50 V X7R 0603 -> 5.4 ms",
      block="CTRL", tol="10%"),
    P("C27", "2u2/25V", C, "C0805", {"1": "VCC", "2": "GND"}, "Murata", "GCM21BR71E225KA73L",
      "CVCC 2.2 uF 25 V X7R 0805 AEC-Q200", block="CTRL", tol="10%", rating="25 V"),
    P("R9", "422R", R, "R0603", {"1": "ILIM", "2": "SW"}, "Yageo", "AC0603FR-07422RL",
      "RILIM 422 Ohm 1 % (valley ILIM, RDS(on) sense) -> ~8.9 A nom", block="CTRL", tol="1%"),
    P("C28", "15p", C, "C0603", {"1": "ILIM", "2": "GND"}, "Murata", "GCM1885C1H150JA16D", "CILIM 15 pF 50 V C0G",
      block="CTRL", tol="5%"),
    P("R10", "10k5", R, "R0603", {"1": "FB_TOP", "2": "FB"}, "Panasonic", "ERA-3VEB1052V",
      "RFB1 10.5 k 0.1 % 25 ppm 0603 AEC-Q200", "Susumu RG1608P-1052-B-T5", block="CTRL", tol="0.1%"),
    P("R11", "2k00", R, "R0603", {"1": "FB", "2": "GND"}, "Panasonic", "ERA-3VEB202V",
      "RFB2 2.00 k 0.1 % 25 ppm 0603 AEC-Q200", "Susumu RG1608P-202-B-T5", block="CTRL", tol="0.1%"),
    P("R12", "10R", R, "R0603", {"1": "VOUT", "2": "FB_TOP"}, "Yageo", "AC0603FR-0710RL",
      "RINJ 10 Ohm 1 % (loop-gain injection point between TP3 and TP6)", block="CTRL", tol="1%"),
    P("R13", "4k75", R, "R0603", {"1": "COMP", "2": "CMP_Z"}, "Yageo", "AC0603FR-074K75L", "RC1 4.75 k 1 %",
      block="CTRL", tol="1%"),
    P("C29", "12n", C, "C0603", {"1": "CMP_Z", "2": "FB"}, "Murata", "GCM188R71H123KA37D", "CC1 12 nF 50 V X7R",
      block="CTRL", tol="10%"),
    P("C30", "180p", C, "C0603", {"1": "COMP", "2": "FB"}, "Murata", "GCM1885C1H181JA16D", "CC2 180 pF 50 V C0G",
      block="CTRL", tol="5%"),
    P("R14", "330R", R, "R0603", {"1": "FB_TOP", "2": "FB_Z"}, "Yageo", "AC0603FR-07330RL", "RC2 330 Ohm 1 %",
      block="CTRL", tol="1%"),
    P("C31", "2n7", C, "C0603", {"1": "FB_Z", "2": "FB"}, "Murata", "GCM1885C1H272JA16D", "CC3 2.7 nF 50 V C0G",
      block="CTRL", tol="5%"),
    P("R15", "20k", R, "R0603", {"1": "VOUT", "2": "PGOOD"}, "Yageo", "AC0603FR-0720KL", "PGOOD pull-up 20 k 1 %",
      block="CTRL", tol="1%"),
    P("R16", "10k", R, "R0603", {"1": "VCC", "2": "SYNCIN"}, "Yageo", "AC0603FR-0710KL",
      "SYNCIN pull-up -> FPWM (fixed frequency). External clock via J3 overrides", block="CTRL", tol="1%"),
    P("R17", "0R", R, "R0603", {"1": "SYNCIN", "2": "GND"}, "Yageo", "AC0603JR-070RL",
      "DNP - fit (and remove R16) for diode-emulation; R17 pad = external SYNC clock input point", dnp=True, block="CTRL"),
    P("J3", "CTRL", "Connector_Generic:Conn_01x03", "HDR3",
      {"1": "GND", "2": "EN", "3": "PGOOD"},
      "Wurth", "61300311121", "Pin header 1x03 2.54 mm (GND, EN [pull low = off], PGOOD)", block="CTRL"),
    # ------------------------------------------------------------------ test points & mechanics
    P("TP1", "VIN", "Connector:TestPoint", "TP", {"1": "VIN"}, "-", "-", "Test pad D2.0/1.0 mm", block="TP"),
    P("TP2", "SW", "Connector:TestPoint", "TP", {"1": "SW"}, "-", "-", "Test pad D2.0/1.0 mm", block="TP"),
    P("TP3", "VOUT", "Connector:TestPoint", "TP", {"1": "VOUT"}, "-", "-", "Test pad - loop injection A", block="TP"),
    P("TP4", "GND", "Connector:TestPoint", "TP", {"1": "GND"}, "-", "-", "Test pad D2.0/1.0 mm", block="TP"),
    P("TP5", "GND", "Connector:TestPoint", "TP", {"1": "GND"}, "-", "-", "Test pad D2.0/1.0 mm", block="TP"),
    P("TP6", "FB_TOP", "Connector:TestPoint", "TP", {"1": "FB_TOP"}, "-", "-", "Test pad - loop injection B", block="TP"),
    *[P(f"H{n}", "M3", "Mechanical:MountingHole", "MH", {}, "-", "-", "Mounting hole M3 (NPTH)", block="MECH")
      for n in range(1, 5)],
]

PART = {p["ref"]: p for p in PARTS}


def nets():
    n = {}
    for p in PARTS:
        for pin, net in p["pins"].items():
            if net:
                n.setdefault(net, []).append((p["ref"], pin))
    return n


if __name__ == "__main__":
    for k, v in sorted(nets().items()):
        print(f"{k:10s} {len(v):3d}  " + " ".join(f"{r}.{p}" for r, p in v))
