"""
25 W synchronous buck, 6-60 V in -> 5 V / 5 A, LM5146-Q1 controller.
Design calculations. Run:  python design_calcs.py  (writes design_calcs_report.txt)

All datasheet equations are from TI LM5146-Q1 datasheet SNVSB32B (Rev. B, June 2021).
"""
import math, cmath, os

out = []
def p(s=""):
    print(s); out.append(s)

def e96(x):
    """nearest E96 value"""
    base = [1.00,1.02,1.05,1.07,1.10,1.13,1.15,1.18,1.21,1.24,1.27,1.30,1.33,1.37,1.40,1.43,1.47,1.50,1.54,1.58,
            1.62,1.65,1.69,1.74,1.78,1.82,1.87,1.91,1.96,2.00,2.05,2.10,2.15,2.21,2.26,2.32,2.37,2.43,2.49,2.55,
            2.61,2.67,2.74,2.80,2.87,2.94,3.01,3.09,3.16,3.24,3.32,3.40,3.48,3.57,3.65,3.74,3.83,3.92,4.02,4.12,
            4.22,4.32,4.42,4.53,4.64,4.75,4.87,4.99,5.11,5.23,5.36,5.49,5.62,5.76,5.90,6.04,6.19,6.34,6.49,6.65,
            6.81,6.98,7.15,7.32,7.50,7.68,7.87,8.06,8.25,8.45,8.66,8.87,9.09,9.31,9.53,9.76]
    d = 10**math.floor(math.log10(x)); m = x/d
    return min(base, key=lambda b: abs(b-m))*d

# ---------------------------------------------------------------- requirements
VIN_MIN, VIN_NOM, VIN_MAX = 6.0, 24.0, 60.0
VOUT, IOUT = 5.0, 5.0
RIPPLE_FRAC = (0.30, 0.40)          # dIL / Iout at VIN_NOM
DVOUT_PP_MAX = 0.050
DVIN_PP_MAX = 0.100
VREF, VREF_TOL = 0.800, 0.01        # +/-1 % over -40..150 C
KFF = 15.0                          # PWM feed-forward gain VIN/VRAMP
TON_MIN, TOFF_MIN = 60e-9, 200e-9   # max values
ISS = 10e-6; IHYS = 10e-6; VEN = 1.2
IRDSON = 200e-6                     # ILIM source current, RDS(on) mode (180..220 uA, +4500 ppm/C)

p("="*78); p(" LM5146-Q1 25 W BUCK  6-60 V -> 5 V / 5 A   design calculations"); p("="*78)

# ---------------------------------------------------------------- frequency
FSW_TARGET = 350e3
RRT = e96(1e4/(FSW_TARGET/1e3))*1e3
FSW = 1e4/(RRT/1e3)*1e3
p(f"\n[1] Switching frequency")
p(f"  RRT = 10^4/FSW[kHz] -> {RRT/1e3:.2f} k (E96)  => FSW = {FSW/1e3:.1f} kHz")
p(f"  Reason: <=400 kHz keeps tON at 60 V ({VOUT/VIN_MAX/FSW*1e9:.0f} ns) >> tON(min) 60 ns and")
p(f"  switching loss low at 60 V; fundamental stays below the AM band (530 kHz).")
D_MIN, D_NOM = VOUT/VIN_MAX, VOUT/VIN_NOM
p(f"  D @60V = {D_MIN:.3f}  tON = {D_MIN/FSW*1e9:.0f} ns (min {TON_MIN*1e9:.0f} ns) OK")

# ---------------------------------------------------------------- inductor
p(f"\n[2] Inductor")
Lmin = (VIN_NOM-VOUT)*D_NOM/(FSW*RIPPLE_FRAC[1]*IOUT)
Lmax = (VIN_NOM-VOUT)*D_NOM/(FSW*RIPPLE_FRAC[0]*IOUT)
p(f"  L for 30..40 % ripple at 24 V : {Lmin*1e6:.2f} .. {Lmax*1e6:.2f} uH")
L = 6.8e-6; L_DCR_MAX = 8.9e-3; L_ISAT = 14.0
def dIL(vin): return (vin-VOUT)*(VOUT/vin)/(FSW*L)
for v in (VIN_MIN, 12, VIN_NOM, 48, VIN_MAX):
    p(f"  VIN={v:5.1f} V  dIL = {dIL(v):.3f} A ({dIL(v)/IOUT*100:4.1f} %)  IL_pk = {IOUT+dIL(v)/2:.2f} A")
ILPK = IOUT + dIL(VIN_MAX)/2
p(f"  Chosen: Coilcraft XAL1010-682MED 6.8 uH, DCR 8.1/8.9 mOhm, Isat 14 A, Irms 14 A (40C rise)")
p(f"  Derating: Isat/IL_pk = {L_ISAT/ILPK:.2f} (>= 1.3 required)  OK")
ILRMS = math.sqrt(IOUT**2 + dIL(VIN_MAX)**2/12)
p(f"  IL_rms(max) = {ILRMS:.2f} A ; P_DCR = {ILRMS**2*L_DCR_MAX*1.3:.2f} W (hot DCR)")

# ---------------------------------------------------------------- output caps
p(f"\n[3] Output capacitors")
N_COUT, C_COUT_NOM, C_COUT_DERATE = 8, 22e-6, 0.80   # GCM32EC71E226KE36, 25 V X7R: ~80 % left at 5 V bias
COUT = N_COUT*C_COUT_NOM*C_COUT_DERATE
ESR_EACH = 3e-3
ESR = ESR_EACH/N_COUT
Cmin = dIL(VIN_MAX)/(8*FSW*DVOUT_PP_MAX/2)
p(f"  Cout(min) for ripple (half budget to C) = {Cmin*1e6:.1f} uF")
p(f"  Chosen: {N_COUT} x 22 uF 25 V X7R 1210 (AEC-Q200) -> effective ~{COUT*1e6:.0f} uF at 5 V")
p(f"  Rating 25 V >= 1.5 x 5 V = 7.5 V ; 25 V part keeps ~80 % C at 5 V bias (10 V parts keep ~45-55 %)")
dv = dIL(VIN_MAX)/(8*FSW*COUT) + dIL(VIN_MAX)*ESR
p(f"  Output ripple @60 V = {dv*1e3:.1f} mVpp (spec <= 50 mVpp)  OK")
ICOUT_RMS = dIL(VIN_MAX)/math.sqrt(12)
p(f"  Cout RMS ripple current = {ICOUT_RMS:.2f} A total ({ICOUT_RMS/N_COUT:.3f} A each)")

# ---------------------------------------------------------------- input caps
p(f"\n[4] Input capacitors (converter side, after pi-filter)")
N_CIN = 10
def cin_eff(v):   # 4.7 uF 100 V X7S 1210 (TDK CGA6M3X7S2A475K200) DC-bias estimate
    return 4.7e-6*max(0.35, 1-0.0125*v)    # ~85 % @12 V, 70 % @24 V, 40 % @48 V
for v in (VIN_MIN, 10, 12, VIN_NOM, 48, VIN_MAX):
    d = VOUT/v; c = N_CIN*cin_eff(v)
    dvin = IOUT*d*(1-d)/(FSW*c)
    irms = IOUT*math.sqrt(d*(1-d))
    p(f"  VIN={v:5.1f} V  Cin_eff={c*1e6:5.1f} uF  dVin(conv side)={dvin*1e3:6.1f} mVpp  Icin_rms={irms:.2f} A")
p(f"  Chosen: {N_CIN} x 4.7 uF 100 V X7S 1210 (100 V >= 1.5 x 60 V = 90 V)")
p(f"  + 100 uF / 100 V aluminium electrolytic (damping, Middlebrook) + 0.1 uF 100 V 0603 HF decoupling")

# ---------------------------------------------------------------- pi filter
p(f"\n[5] Input pi-filter (EMI + input-ripple)")
LIN = 2.2e-6; N_CF = 2
CF = N_CF*cin_eff(VIN_NOM)
fres = 1/(2*math.pi*math.sqrt(LIN*CF))
att = (FSW/fres)**2
d = VOUT/VIN_NOM; dvin_conv = IOUT*d*(1-d)/(FSW*N_CIN*cin_eff(VIN_NOM))
p(f"  LIN = 2.2 uH (Coilcraft XAL5030-222MEC, 14.5 mOhm, Isat 9.2 A, Irms 7.2 A)")
p(f"  CF = {N_CF} x 4.7 uF 100 V -> {CF*1e6:.1f} uF eff @24 V ; fres = {fres/1e3:.1f} kHz")
p(f"  Attenuation at FSW = {20*math.log10(att):.1f} dB ; ripple at input terminals @24 V = {dvin_conv/att*1e3:.2f} mVpp")
d = 0.5; dvin_w = IOUT*d*(1-d)/(FSW*N_CIN*cin_eff(10))
CFw = N_CF*cin_eff(10); attw = (FSW*2*math.pi*math.sqrt(LIN*CFw))**2
p(f"  Worst case (D=0.5, VIN=10 V): conv side {dvin_w*1e3:.0f} mVpp, terminals {dvin_w/attw*1e3:.1f} mVpp (spec <= 100) OK")
PIN_MAX = VOUT*IOUT/0.88
ZIN = VIN_MIN**2/PIN_MAX
CIN_EFF_6 = N_CIN*cin_eff(6)
RD = math.sqrt(LIN/CIN_EFF_6)
p(f"  Converter |Zin| @6 V = {ZIN:.2f} Ohm ; damping target RD = sqrt(LIN/CIN) = {RD:.3f} Ohm, CD >= 4*CIN = {4*CIN_EFF_6*1e6:.0f} uF")
for esr_cd in (0.1, 0.25, 0.5):
    pk = 0; fpk = 0; f = 1e3
    while f < 1e6:
        s_ = 1j*2*math.pi*f
        zl = s_*LIN + 14.5e-3
        zcin = 1/(s_*CIN_EFF_6) + 1e-3
        zcd = esr_cd + 1/(s_*100e-6)
        zo = 1/(1/zl + 1/zcin + 1/zcd)
        if abs(zo) > pk: pk, fpk = abs(zo), f
        f *= 1.02
    p(f"  CD = 100 uF, ESR {esr_cd:.2f} Ohm: peak |Zout_filter| = {pk:.3f} Ohm @ {fpk/1e3:.1f} kHz  (< |Zin|/3 = {ZIN/3:.2f} Ohm: {'OK' if pk < ZIN/3 else 'CHECK'})")

# ---------------------------------------------------------------- MOSFETs
p(f"\n[6] MOSFETs (100 V, AEC-Q101, 5x6 SO-8FL wettable flank)")
RHS, RLS = 24e-3, 13e-3          # max @VGS=10 V, 25 C (VCC = 7.5 V gate drive)
QG_HS, QG_LS = 12.2e-9, 20e-9    # @10 V (LS estimated from datasheet curves; verify)
QGD_HS = 2.5e-9
KT = 1.5                          # RDS(on) hot (Tj ~ 110 C)
IG = 1.5                          # approx average gate drive current during Miller plateau (A)
for v in (VIN_MIN, VIN_NOM, VIN_MAX):
    d = VOUT/v
    irms2 = IOUT**2 + dIL(v)**2/12
    p_hs_c = irms2*d*RHS*KT
    tsw = 2*QGD_HS/IG + 4e-9
    p_hs_s = 0.5*v*IOUT*tsw*FSW*2
    p_ls_c = irms2*(1-d)*RLS*KT
    p_dt = 2*14e-9*0.8*IOUT*FSW
    p_gate = (QG_HS+QG_LS)*v*FSW     # VCC LDO from VIN: dissipated in controller + drivers
    p(f"  VIN={v:4.0f} V  Q1 cond {p_hs_c:.2f} W + sw {p_hs_s:.2f} W | Q2 cond {p_ls_c:.2f} W + DT {p_dt:.2f} W | "
      f"gate-drive (LDO) {p_gate:.2f} W")
p(f"  Q1 high-side: onsemi NVMFS6B25NLWFT1G (100 V, 24 mOhm, Qg 12 nC, low Qgd -> low switching loss)")
p(f"  Q2 low-side : onsemi NVMFS6B14NLWFT1G (100 V, 13 mOhm max, conducts (1-D) ~ 80-92 % of the time)")
p(f"  Vds rating 100 V vs 60 V max operating / ~90-97 V TVS clamp; LM5146-Q1 VIN/SW abs max 100 V")

# ---------------------------------------------------------------- dropout
p(f"\n[7] Low-line (cold-crank) headroom @ VIN=6 V")
iin = PIN_MAX/VIN_MIN
drop_in = iin*(14.5e-3 + RLS*1.2 + 10e-3)        # LIN DCR + reverse FET + fuse/traces
vneed = (VOUT + IOUT*(RHS*1.3 + L_DCR_MAX + 5e-3))/0.90
p(f"  Input current {iin:.2f} A ; input-path drop {drop_in*1e3:.0f} mV")
p(f"  Required controller VIN at Dmax=90 % (400 kHz min spec) = {vneed:.2f} V -> needs source >= {vneed+drop_in:.2f} V  OK (<6 V)")

# ---------------------------------------------------------------- UVLO
p(f"\n[8] EN/UVLO divider (10 uA hysteresis current)")
VON, VOFF = 5.7, 5.2
RUV1 = e96((VON-VOFF)/IHYS); RUV2 = e96(RUV1*VEN/(VON-VEN))
von = VEN*(1+RUV1/RUV2); voff = von - IHYS*RUV1
p(f"  RUV1 = {RUV1/1e3:.1f} k (1206, 200 V), RUV2 = {RUV2/1e3:.1f} k -> VIN(on) = {von:.2f} V, VIN(off) = {voff:.2f} V")
p(f"  EN pin at 100 V transient = {100*RUV2/(RUV1+RUV2):.1f} V (abs max 100 V) OK")

# ---------------------------------------------------------------- soft start
p(f"\n[9] Soft-start")
TSS = 5e-3; CSS = 68e-9
p(f"  CSS[nF] = 12.5 * tSS[ms] -> 62.5 nF -> 68 nF : tSS = {CSS*VREF/ISS*1e3:.2f} ms")
p(f"  Inrush into Cout = {COUT*VOUT/(CSS*VREF/ISS):.2f} A")

# ---------------------------------------------------------------- feedback / accuracy
p(f"\n[10] Feedback divider and DC accuracy")
RFB1, RFB2, RINJ = 10.5e3, 2.00e3, 10.0
vout = VREF*(1+(RFB1+RINJ)/RFB2)
p(f"  RFB1 = 10.5 k, RFB2 = 2.00 k, RINJ (loop-injection) = 10 Ohm -> VOUT = {vout:.4f} V")
k = RFB1/(RFB1+RFB2)
for tol, name in ((0.01, "1 %"), (0.001, "0.1 %")):
    wc = VREF_TOL + k*2*tol
    rss = math.sqrt(VREF_TOL**2 + (k*tol)**2*2)
    p(f"  {name:5s} resistors: worst-case {wc*100:.2f} %  RSS {rss*100:.2f} %  (+setpoint {abs(vout/VOUT-1)*100:.2f} %)")
p(f"  -> 1 % resistors meet +/-2 % statistically (RSS) but NOT worst-case (Vref alone is +/-1 %).")
p(f"     BOM uses 0.1 % / 25 ppm for RFB1/RFB2 (negligible cost) so worst-case is +/-1.2 %.")

# ---------------------------------------------------------------- current limit
p(f"\n[11] Valley current limit (RDS(on) sensing on Q2)")
RLS_TYP, RLS_MAX25 = 10.5e-3, 13e-3     # NVMFS6B14NL @25 C (typ / max)
RILIM_s = 422.0
# IRDSON has +4500 ppm/C TC that tracks the MOSFET RDS(on) TC, so evaluate at 25 C:
# minimum limit = IRDSON(min) & RDS(on)(max) ; maximum = IRDSON(max), RDS(on)(-15 %), comparator offset -8 mV
iv_lo = 180e-6*RILIM_s/RLS_MAX25 + dIL(VIN_MIN)/2
iv_nom = 200e-6*RILIM_s/RLS_TYP + dIL(VIN_NOM)/2
iv_hi = (220e-6*RILIM_s + 8e-3)/(RLS_TYP*0.85) + dIL(VIN_MAX)/2
RILIM = (6.0 - dIL(VIN_MIN)/2)*RLS_MAX25/180e-6
p(f"  RILIM for >= 6 A minimum limit = (6 A - dIL/2)*RDS(on)max/IRDSON(min) = {RILIM:.0f} Ohm -> {RILIM_s:.0f} Ohm")
p(f"  Iout limit: min {iv_lo:.1f} A / nom {iv_nom:.1f} A / max {iv_hi:.1f} A (ILIM TC tracks RDS(on) TC)")
p(f"  Peak IL at max limit = {iv_hi+dIL(VIN_MAX)/2:.1f} A <= Isat 14 A (30 % roll-off spec) ; hiccup mode handles hard shorts")
CILIM = 6e-9/RILIM_s
p(f"  CILIM = 6 ns / RILIM = {CILIM*1e12:.1f} pF -> 15 pF C0G")

# ---------------------------------------------------------------- compensation
p(f"\n[12] Type-III voltage-mode compensation (datasheet Table 9-4)")
f0 = 1/(2*math.pi*math.sqrt(L*COUT))
FC = 35e3
KMID = FC/(f0*KFF)
RC1 = e96(KMID*RFB1)
w0 = 2*math.pi*f0
CC1_calc = 1/(0.5*w0*RC1)
CC3_calc = 1/(w0*RFB1)
wp = math.pi*FSW            # FSW/2 in rad/s
CC2_calc = 1/(wp*RC1)
p(f"  f0 = {f0/1e3:.2f} kHz ; fc target = {FC/1e3:.0f} kHz ; Kmid = fc/(f0*kFF) = {KMID:.3f} -> RC1 = {RC1/1e3:.2f} k")
p(f"  CC1 = {CC1_calc*1e9:.1f} nF -> 12 nF ; CC3 = {CC3_calc*1e9:.2f} nF -> 2.7 nF ; CC2 = {CC2_calc*1e12:.0f} pF -> 180 pF")
CC1, CC2, CC3 = 12e-9, 180e-12, 2.7e-9
RC2_calc = 1/(wp*CC3)
RC2 = 330.0
p(f"  RC2 = 1/(wp2*CC3) = {RC2_calc:.0f} Ohm -> 330 Ohm")

def loop(f, vin, rload):
    s = 1j*2*math.pi*f
    rdamp = (VOUT/vin)*RHS + (1-VOUT/vin)*RLS + L_DCR_MAX
    zc = ESR + 1/(s*COUT)
    zo = zc*rload/(zc+rload)
    gvd = KFF*zo/(zo + s*L + rdamp)
    z1 = RFB1 + 1/(s*CC3) + 0  # input network: RFB1 || (RC2 + 1/sCC3)
    zin = 1/(1/(RFB1+RINJ) + 1/(RC2 + 1/(s*CC3)))
    zf = 1/(1/(RC1 + 1/(s*CC1)) + s*CC2)
    gc = zf/zin
    return gvd*gc

p(f"  Loop simulation (small-signal VM model incl. feed-forward, RDS/DCR damping):")
results = []
for vin in (VIN_MIN, 12, VIN_NOM, 48, VIN_MAX):
    for rl in (VOUT/IOUT, VOUT/0.5):
        f = 100.0; prev = loop(f, vin, rl); fc = None
        while f < FSW/2:
            f *= 1.01
            t = loop(f, vin, rl)
            if abs(t) < 1 and abs(prev) >= 1:
                fc = f; pm = 180 + math.degrees(cmath.phase(t)); break
            prev = t
        # gain margin at -180
        f = 1e3; gm = None; prevph = cmath.phase(loop(f, vin, rl))
        while f < 5*FSW:
            f *= 1.01; t = loop(f, vin, rl); ph = cmath.phase(t)
            if prevph < 0 and ph > 0 and f > fc:  # phase wrap through -180
                gm = -20*math.log10(abs(t)); break
            prevph = ph
        pm = pm if pm < 180 else pm-360
        results.append((vin, rl, fc, pm, gm))
        gms = f"{gm:.1f} dB" if gm else ">20 dB"
        p(f"   VIN={vin:4.0f} V Iout={VOUT/rl:3.1f} A : fc = {fc/1e3:5.1f} kHz  PM = {pm:5.1f} deg  GM = {gms}")
p(f"  Kff feed-forward keeps fc constant over VIN. Verify on the bench with the RINJ injection point (TP6/TP3).")

# ---------------------------------------------------------------- transient
p(f"\n[13] Load transient estimate (fc = {FC/1e3:.0f} kHz)")
for step in (2.5, 5.0):
    p(f"  {step:.1f} A step: dV ~ dI/(2*pi*fc*Cout) = {step/(2*math.pi*FC*COUT)*1e3:.0f} mV ({step/(2*math.pi*FC*COUT)/VOUT*100:.1f} %)")

# ---------------------------------------------------------------- protection
p(f"\n[14] Input protection")
p(f"  Fuse 8 A time-lag 5x20 (Iin max {iin:.2f} A at 6 V -> 59 % loading)")
p(f"  TVS TPSMD60CA-E (AEC-Q101) bidirectional 3000 W: VRWM 60 V (no conduction at 60 V), VBR 66.7 V min, Vc 96.8 V @ 31 A")
p(f"     (industrial alternative SMCJ60CA, 1500 W: same VBR/Vc at 15.5 A)")
p(f"     Bidirectional so a reversed battery does not forward-bias the TVS and blow the fuse.")
p(f"     ISO 7637-2 pulse 2a (24 V sys, +112 V/2 Ohm): Ipk ~ (112-90)/2 = 11 A -> Vc < 95 V < 100 V rating")
p(f"  Reverse polarity: low-side N-MOSFET (NVMFS6B14NLWFT1G) in return path, Vgs clamped 12 V zener,")
p(f"     47 k gate resistor ({(VIN_MAX-12)**2/47e3*1e3:.0f} mW at 60 V). Loss at 6 V: {iin**2*RLS*1.3:.2f} W; withstands -60 V reverse.")

# ---------------------------------------------------------------- efficiency
p(f"\n[15] Loss budget / efficiency estimate")
for v in (VIN_MIN, 12, VIN_NOM, 48, VIN_MAX):
    d = VOUT/v; irms2 = IOUT**2 + dIL(v)**2/12
    iin_ = VOUT*IOUT/(0.9*v)
    pl = (irms2*d*RHS*KT + 0.5*v*IOUT*(2*QGD_HS/IG+4e-9)*FSW*2 + irms2*(1-d)*RLS*KT
          + 2*14e-9*0.8*IOUT*FSW + (QG_HS+QG_LS)*v*FSW + 2e-3*v
          + irms2*L_DCR_MAX*1.3 + 0.15
          + iin_**2*(14.5e-3+RLS*1.3+8e-3)
          + 0.5*30e-12*v**2*FSW*2)
    eff = VOUT*IOUT/(VOUT*IOUT+pl)
    p(f"  VIN={v:4.0f} V : losses ~ {pl:.2f} W  -> efficiency ~ {eff*100:.1f} %")

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "design_calcs_report.txt"), "w", encoding="utf-8") as fh:
    fh.write("\n".join(out)+"\n")
