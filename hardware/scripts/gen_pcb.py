"""
gen_pcb.py - builds the 4-layer PCB for the 25 W / 5 V / 5 A LM5146-Q1 buck converter.
Run with KiCad's Python:   E:\\Kicad\\bin\\python.exe gen_pcb.py
Then zones are filled + DRC'd by kicad-cli (see build.ps1 / README).

Stack-up / layer usage
  F.Cu  : all components, power copper (VIN_RAW, VIN_RTN, VIN_F, VIN, SW, VOUT pours) + GND fill
  In1.Cu: solid GND reference plane (no routing)
  In2.Cu: gate drive HO / LO (short, under In1 GND), VIN feed to U1 pin 20, GND fill
  B.Cu  : FB_TOP Kelvin sense, PGOOD, VCC->R16, VOUT->R15, GND fill
Local coordinates in mm, origin = board top-left corner, y down.
"""
import os, sys, uuid, math
import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from design_data import PARTS, PROJECT  # noqa: E402

HW = os.path.dirname(HERE)
PCB = os.path.join(HW, PROJECT + ".kicad_pcb")
FPDIR = "E:/Kicad/share/kicad/footprints/"
OX, OY = 50.0, 40.0          # board placed at (50,40) on the sheet
BW, BH = 104.0, 65.0         # board size

_ns = uuid.UUID("6f1b0c52-25a0-4c1e-9b8e-5b0c25e0a5a5")
def DU(name):
    return str(uuid.uuid5(_ns, name))

mm = pcbnew.FromMM
def V(x, y):
    return pcbnew.VECTOR2I(mm(x + OX), mm(y + OY))

F, B, I1, I2 = pcbnew.F_Cu, pcbnew.B_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu

board = pcbnew.CreateEmptyBoard()
board.SetCopperLayerCount(4)
ds = board.GetDesignSettings()
ds.SetAuxOrigin(V(0, BH))          # drill / placement origin = board bottom-left corner
ds.SetGridOrigin(V(0, BH))

PART = {p["ref"]: p for p in PARTS}
NET = {}
for p in PARTS:
    for n in p["pins"].values():
        if n and n not in NET:
            ni = pcbnew.NETINFO_ITEM(board, "/" + n)
            board.Add(ni)
            NET[n] = ni
NC_PINS = {("U1", "7"): "SYNCOUT", ("U1", "9"): "NC", ("U1", "16"): "NC"}
for (ref, num), pname in NC_PINS.items():
    n = "unconnected-(%s-%s-Pad%s)" % (ref, pname, num)
    NET[n] = pcbnew.NETINFO_ITEM(board, n)
    board.Add(NET[n])
FPS = {}

HIDE_REF = {"J1", "J2", "C3", "TP1", "TP2", "TP3", "TP4", "TP5", "TP6", "D4", "Q1", "Q2", "U1"}   # labelled by explicit silk text
# ----------------------------------------------------------------------------- helpers
def place(ref, x, y, rot=0, hide_ref=False):
    p = PART[ref]
    lib, name = p["fp"].split(":")
    fp = pcbnew.FootprintLoad(FPDIR + lib + ".pretty", name)
    fp.SetFPID(pcbnew.LIB_ID(lib, name))
    fp.SetReference(ref)
    fp.SetValue(p["value"])
    fp.SetOrientationDegrees(rot)
    fp.SetPosition(V(x, y))
    fp.SetPath(pcbnew.KIID_PATH("/" + DU("sym-" + ref)))
    for pad in fp.Pads():
        n = p["pins"].get(pad.GetNumber())
        if n:
            pad.SetNet(NET[n])
        elif (ref, pad.GetNumber()) in NC_PINS:
            pad.SetNet(NET["unconnected-(%s-%s-Pad%s)" % (ref, NC_PINS[(ref, pad.GetNumber())], pad.GetNumber())])
    fp.SetExcludedFromBOM(False)            # BOM attributes follow the schematic symbols
    if p["dnp"]:
        fp.SetDNP(True)
        fp.SetExcludedFromPosFiles(True)
    if ref.startswith("H") or ref.startswith("TP"):
        fp.SetExcludedFromPosFiles(True)
    for k, v in (("Manufacturer", p["mfr"]), ("MPN", p["mpn"]), ("Alt_Source", p["alt"]), ("Tolerance", p["tol"]),
                 ("Rating", p["rating"]), ("Description", p["desc"])):
        fp.SetField(k, v)
        fld = fp.GetField(k)
        if fld:
            fld.SetVisible(False)
            fld.SetLayer(pcbnew.F_Fab)
    rt = fp.Reference()
    rt.SetTextSize(pcbnew.VECTOR2I(mm(0.8), mm(0.8)))
    rt.SetTextThickness(mm(0.12))
    if hide_ref or ref in HIDE_REF:
        rt.SetVisible(False)
    fp.Value().SetVisible(False)
    board.Add(fp)
    FPS[ref] = fp
    return fp

def P(ref, num):
    """centre of pad <num> of <ref> in local mm"""
    for pad in FPS[ref].Pads():
        if pad.GetNumber() == str(num):
            q = pad.GetPosition()
            return (pcbnew.ToMM(q.x) - OX, pcbnew.ToMM(q.y) - OY)
    raise KeyError(ref + "." + str(num))

def T(net, pts, w, layer=F):
    pts = [P(*q) if isinstance(q[0], str) else q for q in pts]
    for a, b in zip(pts[:-1], pts[1:]):
        if abs(a[0] - b[0]) < 1e-6 and abs(a[1] - b[1]) < 1e-6:
            continue
        t = pcbnew.PCB_TRACK(board)
        t.SetStart(V(*a)); t.SetEnd(V(*b))
        t.SetWidth(mm(w)); t.SetLayer(layer); t.SetNet(NET[net])
        board.Add(t)

VIAS = []
def VIA(net, x, y, d=0.6, drill=0.3):
    v = pcbnew.PCB_VIA(board)
    v.SetViaType(pcbnew.VIATYPE_THROUGH)
    v.SetLayerPair(F, B)
    v.SetPosition(V(x, y))
    v.SetWidth(mm(d))
    v.SetDrill(mm(drill))
    v.SetNet(NET[net])
    board.Add(v)
    VIAS.append((net, x, y, d))
    return (x, y)

def ZONE(net, layer, pts, prio=1, clr=0.25, name=""):
    z = pcbnew.ZONE(board)
    z.SetLayer(layer)
    z.SetNet(NET[net])
    o = z.Outline()
    o.NewOutline()
    for x, y in pts:
        o.Append(mm(x + OX), mm(y + OY))
    z.SetAssignedPriority(prio)
    z.SetMinThickness(mm(0.25))
    z.SetLocalClearance(mm(clr))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THT_THERMAL)
    z.SetThermalReliefGap(mm(0.4))
    z.SetThermalReliefSpokeWidth(mm(0.8))
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    if name:
        z.SetZoneName(name)
    board.Add(z)
    return z

def TXT(s, x, y, size=1.2, layer=pcbnew.F_SilkS, rot=0, bold=False, just=0):
    t = pcbnew.PCB_TEXT(board)
    t.SetText(s)
    t.SetPosition(V(x, y))
    t.SetLayer(layer)
    t.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size)))
    t.SetTextThickness(mm(max(0.13, size * (0.2 if bold else 0.15))))
    if rot:
        t.SetTextAngleDegrees(rot)
    if layer in (pcbnew.B_SilkS, pcbnew.B_Cu):
        t.SetMirrored(True)
    if just < 0:
        t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_LEFT)
    elif just > 0:
        t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_RIGHT)
    board.Add(t)

def LINE(x1, y1, x2, y2, layer=pcbnew.Edge_Cuts, w=0.1):
    s = pcbnew.PCB_SHAPE(board)
    s.SetShape(pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(V(x1, y1)); s.SetEnd(V(x2, y2))
    s.SetLayer(layer); s.SetWidth(mm(w))
    board.Add(s)

def ARC(cx, cy, sx, sy, ang, layer=pcbnew.Edge_Cuts, w=0.1):
    s = pcbnew.PCB_SHAPE(board)
    s.SetShape(pcbnew.SHAPE_T_ARC)
    s.SetCenter(V(cx, cy)); s.SetStart(V(sx, sy))
    s.SetArcAngleAndEnd(pcbnew.EDA_ANGLE(ang, pcbnew.DEGREES_T), True)
    s.SetLayer(layer); s.SetWidth(mm(w))
    board.Add(s)

# ----------------------------------------------------------------------------- outline (2 mm corner radius)
r = 2.0
LINE(r, 0, BW - r, 0); LINE(BW, r, BW, BH - r); LINE(BW - r, BH, r, BH); LINE(0, BH - r, 0, r)
ARC(r, r, 0, r, 90); ARC(BW - r, r, BW - r, 0, 90); ARC(BW - r, BH - r, BW, BH - r, 90); ARC(r, BH - r, r, BH, 90)

# ============================================================================= PLACEMENT
# ---- input: terminal, reverse-polarity FET, TVS, fuse, pi-filter
place("J1", 5.9, 44.92, -90)              # pin1 VIN_RTN (5.9,44.92)  pin2 VIN_RAW (5.9,50.0); wire entry faces the left board edge
place("F1", 10.5, 59.0, 0)                 # clips at (10.5,59) VIN_RAW and (33.0,59) VIN_F
place("Q3", 7.0, 37.0, -90)                # drain (VIN_RTN) down, S/S/S/G up
place("D2", 5.4, 31.3, 0)                  # 12 V zener, gate clamp
place("R1", 16.0, 35.0, 90)                # 47 k VIN_F -> Q3_G
place("D1", 17.3, 46.0, 180)               # input TVS VIN_F <-> VIN_RTN
place("C1", 34.5, 46.0, 0)
place("C2", 34.5, 49.4, 0)
place("L2", 24.5, 36.0, 90)                # pad1 VIN_F bottom, pad2 VIN top
place("C3", 29.3, 29.0, 90)                # 100 uF/100 V damping e-cap: + (29.3,29.0)  - (29.3,24.0)
place("TP1", 21.8, 28.6)
place("TP4", 12.8, 29.8)

# ---- input capacitor bank: row B (GND top / VIN bottom) and row A (VIN top / GND bottom)
ROWB = [49.9, 46.5, 43.1, 39.7, 36.3]
ROWA = [50.3, 46.9, 43.5, 40.1, 36.7]
for ref, x in zip(["C4", "C5", "C6", "C7", "C8"], ROWB):
    place(ref, x, 24.8, 90, hide_ref=True)
for ref, x in zip(["C9", "C10", "C11", "C12", "C13"], ROWA):
    place(ref, x, 33.6, -90, hide_ref=True)
place("C14", 52.9, 33.6, -90, hide_ref=True)

# ---- power stage
place("Q1", 58.0, 29.0, 180)               # HS FET: drain (VIN) left, S/S/S/G right, gate top-right
place("Q2", 58.0, 36.0, 0)                 # LS FET: S/S/S/G left, drain (SW) right, gate bottom-left
place("R2", 62.6, 26.6, -90, hide_ref=True)
place("R3", 55.0, 40.6, 180, hide_ref=True)
place("R4", 64.0, 40.6, -90)               # snubber (DNP)
place("C16", 64.0, 44.7, -90)
place("L1", 72.5, 33.0, 0)
place("TP2", 65.0, 36.0)

# ---- controller
place("U1", 60.5, 13.5, 0)
place("C15", 63.9, 12.25, 90, hide_ref=True)   # CBST
place("C27", 65.6, 14.85, 0, hide_ref=True)    # CVCC
place("R9", 63.0, 17.9, 0, hide_ref=True)      # RILIM
place("C28", 63.0, 19.5, 0, hide_ref=True)     # CILIM
place("C25", 62.4, 10.0, 0, hide_ref=True)     # VIN pin bypass
place("R6", 62.0, 6.6, 180, hide_ref=True)     # UVLO top
place("R7", 57.8, 6.6, 180, hide_ref=True)     # UVLO bottom
place("R8", 55.6, 9.0, 180, hide_ref=True)     # RT
place("C26", 55.6, 10.7, 180, hide_ref=True)   # SS
place("C30", 55.6, 14.1, 0, hide_ref=True)
place("C29", 55.6, 15.7, 0, hide_ref=True)
place("C31", 55.6, 17.3, 0, hide_ref=True)
place("R10", 55.6, 18.9, 0, hide_ref=True)
place("R13", 52.6, 14.9, -90, hide_ref=True)
place("R14", 52.4, 17.3, 0, hide_ref=True)
place("R11", 57.2, 21.3, -90, hide_ref=True)
place("R17", 59.95, 21.9, 0, hide_ref=True)
place("R16", 59.95, 23.5, 180, hide_ref=True)
place("J3", 72.0, 4.0, 90)
place("R15", 80.0, 7.0, 180, hide_ref=True)

# ---- output
for ref, x in zip(["C17", "C18", "C19", "C20"], [80.4, 83.8, 87.2, 90.6]):
    place(ref, x, 27.5, 90, hide_ref=True)
for ref, x in zip(["C21", "C22", "C23", "C24"], [80.4, 83.8, 87.2, 90.6]):
    place(ref, x, 38.5, -90, hide_ref=True)
place("J2", 98.6, 35.58, 90)              # pin1 GND (98.6,35.58)  pin2 VOUT (98.6,30.5); wire entry faces the right board edge
place("D3", 94.5, 23.8, 90)
place("R12", 87.6, 33.6, 0, hide_ref=True)  # RINJ, Kelvin pick-off of VOUT at the COUT bank
place("TP6", 91.1, 33.6)
place("TP3", 84.5, 31.6)
place("R5", 79.8, 35.2, 0, hide_ref=True)
place("D4", 83.0, 35.2, 180)
place("TP5", 86.0, 45.0)

for ref, (x, y) in zip(["H1", "H2", "H3", "H4"], [(3.5, 3.5), (BW - 3.5, 3.5), (3.5, BH - 3.5), (BW - 3.5, BH - 3.5)]):
    place(ref, x, y, 0, hide_ref=True)

# ============================================================================= POWER POURS (F.Cu)
ZONE("VIN_RAW", F, [(1.0, 48.4), (11.8, 48.4), (11.8, 62.3), (7.6, 62.3), (7.6, 57.2), (1.0, 57.2)], 2, 0.4, "VIN_RAW")
ZONE("VIN_RTN", F, [(1.0, 35.5), (11.5, 35.5), (11.5, 43.8), (16.0, 43.8), (16.0, 47.6), (1.0, 47.6)], 2, 0.4, "VIN_RTN")
ZONE("VIN_F", F, [(14.4, 35.4), (20.5, 35.4), (20.5, 36.5), (28.0, 36.5), (28.0, 42.5), (33.9, 42.5), (33.9, 63.0),
                  (12.7, 63.0), (12.7, 48.3), (16.6, 48.3), (16.6, 43.2), (14.4, 43.2)], 2, 0.4, "VIN_F")
ZONE("VIN", F, [(20.0, 25.55), (59.6, 25.55), (59.6, 31.9), (53.7, 31.9), (53.7, 33.1), (27.2, 33.1), (27.2, 35.3),
                (21.8, 35.3), (21.8, 33.1), (20.0, 33.1)], 2, 0.4, "VIN")
ZONE("SW", F, [(60.1, 27.75), (70.2, 27.75), (70.2, 38.4), (65.4, 38.4), (65.4, 40.4), (62.6, 40.4), (62.6, 38.4),
               (56.5, 38.4), (56.5, 32.6), (60.1, 32.6)], 2, 0.4, "SW")
ZONE("VOUT", F, [(74.6, 28.2), (93.2, 28.2), (93.2, 24.2), (95.8, 24.2), (95.8, 28.2), (99.6, 28.2), (99.6, 33.0),
                 (92.6, 33.0), (92.6, 37.9), (74.6, 37.9)], 2, 0.25, "VOUT")
OUT = [(0.4, 0.4), (BW - 0.4, 0.4), (BW - 0.4, BH - 0.4), (0.4, BH - 0.4)]
for lay in (F, I1, I2, B):
    ZONE("GND", lay, OUT, 0, 0.3, "GND")

# ============================================================================= ROUTING
# ---------------- input section
T("Q3_G", [("R1", 2), (15.0, 32.6), (5.1, 32.6), ("Q3", 4)], 0.3)
T("Q3_G", [(5.1, 32.6), (4.2, 31.7), ("D2", 1)], 0.3)
VIA("GND", 8.4, 31.3); T("GND", [("D2", 2), (8.4, 31.3)], 0.4)
for x in (10.8, 12.6):
    VIA("GND", x, 34.0)
T("GND", [("Q3", 1), (8.9, 34.0), (12.6, 34.0)], 0.8)
for y in (46.0, 49.4):
    VIA("GND", 37.4, y); VIA("GND", 37.4, y - 1.0); VIA("GND", 37.4, y + 1.0)

# ---------------- input cap bank / power stage GND vias
for x in ROWB:
    VIA("GND", x - 0.7, 22.0); VIA("GND", x + 0.7, 22.0)
for x in ROWA:
    VIA("GND", x - 0.7, 36.4); VIA("GND", x + 0.7, 36.4)
VIA("GND", 52.9, 35.7)
for y in (34.7, 36.0):
    VIA("GND", 53.9, y)
VIA("GND", 29.3 + 1.6, 22.6)               # next to C3 (-)

# ---------------- U1 fan-out (top)
T("GND", [("U1", 6), (59.6, 13.75)], 0.24)                 # AGND -> EP
T("GND", [("U1", 15), (61.4, 13.75)], 0.24)                # pin 15 -> EP
# SW pin -> CBST -> SW node (Kelvin from the HS source via a 0.8 mm trace)
T("SW", [("U1", 19), (62.45, 11.75), (62.75, 11.45), ("C15", 2)], 0.25)
T("SW", [("C15", 2), (68.0, 11.45), (68.0, 27.9)], 0.8)
# BST
T("BST", [("U1", 17), (62.75, 12.75), (63.05, 13.025), ("C15", 1)], 0.25)
# HO -> via -> In2 -> via -> R2 -> Q1 gate
VIA("HO", 63.05, 12.2, 0.5, 0.25)
T("HO", [("U1", 18), (63.05, 12.2)], 0.3)
T("HO", [(63.05, 12.2), (64.1, 13.25), (64.1, 25.8)], 0.5, I2)
VIA("HO", 64.1, 25.8, 0.5, 0.25)
T("HO", [(64.1, 25.8), ("R2", 1)], 0.5)
T("HO_G", [("R2", 2), (61.6, 27.1), ("Q1", 4)], 0.5)
# LO -> via -> In2 -> via -> R3 -> Q2 gate
VIA("LO", 63.1, 14.95, 0.5, 0.25)
T("LO", [("U1", 13), (63.1, 14.95)], 0.25)
T("LO", [(63.1, 14.95), (63.1, 17.2), (60.6, 19.7), (60.6, 31.6), (56.3, 35.9), (56.3, 39.6)], 0.5, I2)
VIA("LO", 56.3, 39.6, 0.5, 0.25)
T("LO", [(56.3, 39.6), ("R3", 1)], 0.5)
T("LO_G", [("R3", 2), (54.225, 38.78), ("Q2", 4)], 0.5)
# VCC + PGND
T("VCC", [("U1", 14), (64.3, 14.25), ("C27", 1)], 0.3)
VIA("GND", 62.2, 16.6)
T("GND", [("U1", 12), (62.2, 16.6)], 0.25)
VIA("GND", 66.7, 16.5); T("GND", [("C27", 2), (66.7, 16.5)], 0.5)
VIA("VCC", 65.6, 16.4, 0.5, 0.25); T("VCC", [("C27", 1), (65.6, 16.4)], 0.3)
T("VCC", [(65.6, 16.4), (65.6, 23.5), (62.0, 23.5)], 0.3, B)
VIA("VCC", 62.0, 23.5, 0.5, 0.25); T("VCC", [(62.0, 23.5), ("R16", 1)], 0.3)
# ILIM
T("ILIM", [("U1", 11), (61.25, 17.9), ("R9", 1)], 0.2)
T("ILIM", [("R9", 1), ("C28", 1)], 0.25)
T("SW", [("R9", 2), (68.0, 17.9)], 0.3)
VIA("GND", 63.0, 20.7); T("GND", [("C28", 2), (63.0, 20.7)], 0.3)
# VIN to U1 pin 20 (In2 feed from the VIN pour) + UVLO divider
VIA("VIN", 55.8, 26.2)
T("VIN", [(55.8, 26.2), (55.8, 8.8), (61.6, 8.8)], 0.5, I2)
VIA("VIN", 61.6, 8.8)
T("VIN", [(61.6, 8.8), ("C25", 1)], 0.4)
T("VIN", [("U1", 20), ("C25", 1)], 0.25)
T("VIN", [(61.6, 8.8), ("R6", 1)], 0.4)
VIA("GND", 64.3, 10.0); T("GND", [("C25", 2), (64.3, 10.0)], 0.4)
T("EN", [("U1", 1), (59.75, 6.6)], 0.25)
T("EN", [("R7", 1), ("R6", 2)], 0.25)
VIA("GND", 57.0, 5.1); T("GND", [("R7", 2), (57.0, 5.1)], 0.3)
T("EN", [("R7", 1), (58.575, 2.0), (74.54, 2.0), ("J3", 2)], 0.25)
# RT / SS
T("RT", [("U1", 2), (58.0, 11.75), (58.0, 9.0), ("R8", 1)], 0.2)
VIA("GND", 53.7, 9.0); T("GND", [("R8", 2), (53.7, 9.0)], 0.3)
T("SS", [("U1", 3), (57.5, 12.25), (57.5, 10.7), ("C26", 1)], 0.2)
VIA("GND", 53.7, 10.7); T("GND", [("C26", 2), (53.7, 10.7)], 0.3)
# COMP / FB network
T("COMP", [("U1", 4), (54.0, 12.75), (54.0, 14.1), ("C30", 1)], 0.2)
T("COMP", [(54.0, 14.1), ("R13", 1)], 0.2)
T("CMP_Z", [("R13", 2), (52.6, 15.7), ("C29", 1)], 0.2)
T("FB", [("U1", 5), (57.2, 13.25), ("R11", 1)], 0.3)
for ref in ("C30", "C29", "C31", "R10"):
    y = P(ref, 2)[1]
    T("FB", [(ref, 2), (57.2, y)], 0.3)
T("FB_Z", [("R14", 2), ("C31", 1)], 0.2)
T("FB_TOP", [("R10", 1), (52.2, 18.9), (51.625, 18.325), ("R14", 1)], 0.25)
VIA("FB_TOP", 53.2, 18.9, 0.6, 0.3)
VIA("GND", 57.2, 23.3); T("GND", [("R11", 2), (57.2, 23.3)], 0.3)
# FB_TOP Kelvin sense on B.Cu from the output capacitor bank (R12 / TP6) back to the divider
T("FB_TOP", [(53.2, 18.9), (53.2, 24.6), (66.5, 24.6), (66.5, 33.6), ("TP6", 1)], 0.25, B)
T("FB_TOP", [("R12", 2), ("TP6", 1)], 0.25)
# SYNCIN (FPWM pull-up R16 to VCC, R17 DNP to GND)
T("SYNCIN", [("U1", 8), (58.15, 14.75), (58.15, 23.5), ("R16", 2)], 0.2)
T("SYNCIN", [(58.15, 21.9), ("R17", 1)], 0.2)
VIA("GND", 62.0, 21.9); T("GND", [("R17", 2), (62.0, 21.9)], 0.3)
# PGOOD : U1 -> B.Cu -> J3.3 / R15 pull-up to VOUT
VIA("PGOOD", 60.25, 16.6, 0.5, 0.25)
T("PGOOD", [("U1", 10), (60.25, 16.6)], 0.2)
T("PGOOD", [(60.25, 16.6), (59.0, 15.35), (59.0, 7.6), (76.0, 7.6), (77.08, 6.52), ("J3", 3)], 0.25, B)
T("PGOOD", [("J3", 3), (77.08, 5.6), (78.48, 7.0), ("R15", 2)], 0.25)
VIA("VOUT", 93.0, 29.5)
T("VOUT", [(93.0, 29.5), (92.3, 28.8), (92.3, 8.6), (82.0, 8.6)], 0.3, B)
VIA("VOUT", 82.0, 8.6, 0.5, 0.25)
T("VOUT", [(82.0, 8.6), ("R15", 1)], 0.3)

# ---------------- snubber, output
T("SNB", [("R4", 2), ("C16", 1)], 0.6)
VIA("GND", 64.0, 47.0); T("GND", [("C16", 2), (64.0, 47.0)], 0.6)
for x in [80.4, 83.8, 87.2, 90.6]:
    VIA("GND", x - 0.7, 24.6); VIA("GND", x + 0.7, 24.6)
    VIA("GND", x - 0.7, 41.4); VIA("GND", x + 0.7, 41.4)
VIA("GND", 96.2, 21.8); T("GND", [("D3", 2), (96.2, 21.8)], 0.6)
T("LED_A", [("R5", 2), ("D4", 2)], 0.25)
VIA("GND", 85.0, 35.2); T("GND", [("D4", 1), (85.0, 35.2)], 0.3)

# ============================================================================= SILKSCREEN
TXT("VIN+", 1.5, 53.7, 0.9, bold=True, just=-1)
TXT("RTN-", 1.5, 41.4, 0.9, bold=True, just=-1)
TXT("VIN 6-60 V", 1.2, 27.0, 0.9, bold=True, just=-1)
TXT("VOUT+", 103.2, 23.8, 0.9, bold=True, just=1); TXT("5V 5A", 103.2, 25.5, 0.8, just=1)
TXT("GND", 98.0, 40.0, 0.9, bold=True)
TXT("GND", 72.0, 6.5, 0.7); TXT("EN", 74.54, 6.5, 0.7); TXT("PG", 77.08, 6.5, 0.7)
TXT("VIN", 21.8, 26.4, 0.7); TXT("GND", 12.8, 27.6, 0.7)
TXT("SW", 65.0, 33.8, 0.7); TXT("VOUT", 84.5, 33.6, 0.7)
TXT("FB", 91.1, 35.8, 0.7); TXT("GND", 86.0, 47.4, 0.7)
TXT("C3", 33.2, 21.0, 0.8); TXT("Q1", 57.6, 25.0, 0.8); TXT("Q2", 59.6, 39.6, 0.8); TXT("U1", 60.5, 18.4, 0.8)
TXT("BUCK 25W 5V/5A  6-60V IN", 30.0, 3.0, 1.2, bold=True)
TXT("LM5146-Q1  4L 1.6mm  Rev A", 30.0, 5.0, 0.9)
TXT("CAUTION: up to 60 V DC", 30.0, 7.0, 0.8)
TXT("EMBEDDED GARAGE", 30.0, 9.2, 1.0, bold=True)

# ============================================================================= GND STITCHING
# Fill once here (approximate) to find open GND copper present on all 4 layers, then drop a via grid there.
pcbnew.ZONE_FILLER(board).Fill(board.Zones())
GZ = {lay: [z for z in board.Zones() if z.GetNetname() == "/GND" and z.IsOnLayer(lay)] for lay in (F, I1, I2, B)}
CRT = []
for fp in FPS.values():
    c = fp.GetCourtyard(pcbnew.F_CrtYd)
    if c.OutlineCount():
        bb = c.BBox()
        CRT.append((pcbnew.ToMM(bb.GetLeft()) - OX - 0.4, pcbnew.ToMM(bb.GetTop()) - OY - 0.4,
                    pcbnew.ToMM(bb.GetRight()) - OX + 0.4, pcbnew.ToMM(bb.GetBottom()) - OY + 0.4))
def free(x, y, m=0.85):
    if any(a <= x <= c and b <= y <= d for a, b, c, d in CRT):
        return False
    if any((x - vx) ** 2 + (y - vy) ** 2 < 1.6 ** 2 for _, vx, vy, _ in VIAS):
        return False
    pts = [(x, y)] + [(x + m * math.cos(k * math.pi / 6), y + m * math.sin(k * math.pi / 6)) for k in range(12)]
    return all(any(z.HitTestFilledArea(lay, V(px, py), 0) for z in GZ[lay]) for lay in GZ for px, py in pts)
n0 = len(VIAS)
y = 2.0
while y < BH - 1.5:
    x = 2.0
    while x < BW - 1.5:
        if free(x, y):
            VIA("GND", x, y)
        x += 3.0
    y += 3.0
print("stitching vias:", len(VIAS) - n0)

pcbnew.SaveBoard(PCB, board)
print("board written:", PCB, " footprints:", len(FPS), " vias:", len(VIAS))
