"""
Generate the KiCad 10 schematic (+ custom symbol library, sym-lib-table) from design_data.py.
Run with any Python 3:  python gen_schematic.py
"""
import os, re, uuid, math
from design_data import PARTS, PROJECT, TITLE, REV, DATE

HERE = os.path.dirname(os.path.abspath(__file__))
HW = os.path.dirname(HERE)
KICAD_SYM = "E:/Kicad/share/kicad/symbols"
G = 2.54

def U():
    return str(uuid.uuid4())

# deterministic UUIDs so re-generation keeps schematic<->PCB links stable
_ns = uuid.UUID("6f1b0c52-25a0-4c1e-9b8e-5b0c25e0a5a5")
def DU(name):
    return str(uuid.uuid5(_ns, name))

# ----------------------------------------------------------------------------- custom symbols
FONT = '(effects (font (size 1.27 1.27)))'
def prop(name, val, x=0, y=0, a=0, hide=False):
    h = " (hide yes)" if hide else ""
    return f'(property "{name}" "{val}" (at {x} {y} {a}){h} {FONT})'

def pin(etype, x, y, a, length, name, num, hidden=False):
    h = " (hide yes)" if hidden else ""
    return (f'(pin {etype} line (at {x} {y} {a}) (length {length}){h} (name "{name}" {FONT}) '
            f'(number "{num}" {FONT}))')

LM_PINS = [  # (type, x, y, angle, name, number)
    ("power_in", -17.78, 15.24, 0, "VIN", "20"), ("input", -17.78, 12.7, 0, "EN/UVLO", "1"),
    ("passive", -17.78, 7.62, 0, "RT", "2"), ("passive", -17.78, 5.08, 0, "SS/TRK", "3"),
    ("output", -17.78, 2.54, 0, "COMP", "4"), ("input", -17.78, 0, 0, "FB", "5"),
    ("input", -17.78, -5.08, 0, "SYNCIN", "8"), ("output", -17.78, -7.62, 0, "SYNCOUT", "7"),
    ("open_collector", -17.78, -10.16, 0, "PGOOD", "10"),
    ("passive", 17.78, 15.24, 180, "BST", "17"), ("output", 17.78, 12.7, 180, "HO", "18"),
    ("passive", 17.78, 10.16, 180, "SW", "19"), ("output", 17.78, 5.08, 180, "LO", "13"),
    ("power_in", 17.78, 2.54, 180, "PGND", "12"), ("passive", 17.78, -2.54, 180, "ILIM", "11"),
    ("power_out", 17.78, -7.62, 180, "VCC", "14"),
    ("power_in", -7.62, -22.86, 90, "AGND", "6"), ("no_connect", -5.08, -22.86, 90, "NC", "9"),
    ("no_connect", -2.54, -22.86, 90, "NC", "16"), ("passive", 2.54, -22.86, 90, "EP", "15"),
    ("passive", 5.08, -22.86, 90, "PAD", "21"),
]

def lm5146_sym(name):
    sub = name.split(":")[-1]
    body = (f'(symbol "{sub}_0_1" (rectangle (start -12.7 17.78) (end 12.7 -17.78) '
            f'(stroke (width 0.254) (type default)) (fill (type background))))')
    pins = " ".join(pin(t, x, y, a, 5.08, n, num) for t, x, y, a, n, num in LM_PINS)
    return (f'(symbol "{name}" (pin_names (offset 1.016)) (exclude_from_sim no) (in_bom yes) (on_board yes) '
            f'{prop("Reference", "U", 0, 20.32)} {prop("Value", "LM5146-Q1", 0, -26.67)} '
            f'{prop("Footprint", "Package_DFN_QFN:Texas_RGY_R-PVQFN-N20_EP2.05x3.05mm_ThermalVias", 0, 0, 0, True)} '
            f'{prop("Datasheet", "https://www.ti.com/lit/ds/symlink/lm5146-q1.pdf", 0, 0, 0, True)} '
            f'{prop("Description", "100 V synchronous buck DC/DC controller, AEC-Q100, VQFN-20", 0, 0, 0, True)} '
            f'{body} (symbol "{sub}_1_1" {pins}))')

def nmos_sym(name):
    sub = name.split(":")[-1]
    g = [
        "(polyline (pts (xy -2.54 0) (xy -1.524 0)) (stroke (width 0.254) (type default)) (fill (type none)))",
        "(polyline (pts (xy -1.524 1.905) (xy -1.524 -1.905)) (stroke (width 0.254) (type default)) (fill (type none)))",
        "(polyline (pts (xy -0.762 2.286) (xy -0.762 1.016)) (stroke (width 0.254) (type default)) (fill (type none)))",
        "(polyline (pts (xy -0.762 0.635) (xy -0.762 -0.635)) (stroke (width 0.254) (type default)) (fill (type none)))",
        "(polyline (pts (xy -0.762 -1.016) (xy -0.762 -2.286)) (stroke (width 0.254) (type default)) (fill (type none)))",
        "(polyline (pts (xy -0.762 1.651) (xy 2.54 1.651) (xy 2.54 2.54)) (stroke (width 0) (type default)) (fill (type none)))",
        "(polyline (pts (xy -0.762 -1.651) (xy 2.54 -1.651) (xy 2.54 -2.54)) (stroke (width 0) (type default)) (fill (type none)))",
        "(polyline (pts (xy -0.762 0) (xy 2.54 0) (xy 2.54 -1.651)) (stroke (width 0) (type default)) (fill (type none)))",
        "(polyline (pts (xy -0.508 0) (xy 0.508 0.381) (xy 0.508 -0.381) (xy -0.508 0)) (stroke (width 0) (type default)) (fill (type outline)))",
        "(circle (center 0.381 0) (radius 3.175) (stroke (width 0.254) (type default)) (fill (type none)))",
    ]
    pins = " ".join([pin("input", -5.08, 0, 0, 2.54, "G", "4"), pin("passive", 2.54, 5.08, 270, 2.54, "D", "5"),
                     pin("passive", 2.54, -5.08, 90, 2.54, "S", "1"), pin("passive", 2.54, -5.08, 90, 2.54, "S", "2", True),
                     pin("passive", 2.54, -5.08, 90, 2.54, "S", "3", True)])
    return (f'(symbol "{name}" (pin_names (offset 0) (hide yes)) (pin_numbers (hide yes)) (exclude_from_sim no) '
            f'(in_bom yes) (on_board yes) {prop("Reference", "Q", 5.08, 1.27)} {prop("Value", "NMOS", 5.08, -1.27)} '
            f'{prop("Footprint", "Package_TO_SOT_SMD:TDSON-8-1", 0, 0, 0, True)} {prop("Datasheet", "", 0, 0, 0, True)} '
            f'{prop("Description", "N-channel MOSFET, 5x6 SO-8FL / SuperSO8 (1-3 S, 4 G, 5/tab D)", 0, 0, 0, True)} '
            f'(symbol "{sub}_0_1" {" ".join(g)}) (symbol "{sub}_1_1" {pins}))')

CUSTOM = {"LM5146-Q1": lm5146_sym, "NMOS_SO8FL": nmos_sym}

# ----------------------------------------------------------------------------- library extraction
def extract_block(text, start):
    depth = 0; i = start
    while True:
        c = text[i]
        if c == '(':
            depth += 1
        elif c == ')':
            depth -= 1
            if depth == 0:
                return text[start:i + 1]
        elif c == '"':
            i += 1
            while text[i] != '"':
                if text[i] == '\\':
                    i += 1
                i += 1
        i += 1

_libcache = {}
def lib_symbol(lib_id):
    lib, name = lib_id.split(":")
    if lib == "buck25w":
        return CUSTOM[name](lib_id)
    if lib not in _libcache:
        _libcache[lib] = open(f"{KICAD_SYM}/{lib}.kicad_sym", encoding="utf-8").read()
    t = _libcache[lib]
    m = re.search(r'\n\t\(symbol "' + re.escape(name) + r'"\n', t)
    blk = extract_block(t, m.start() + 2)
    if "(extends" in blk:
        raise RuntimeError(f"{lib_id} uses extends - not supported")
    return blk.replace(f'(symbol "{name}"', f'(symbol "{lib_id}"', 1)

def parse_pins(sym_text):
    pins = []
    for m in re.finditer(r'\(pin (\w+) (\w+)\s*\(at ([-\d.]+) ([-\d.]+) ([-\d.]+)\)\s*\(length ([-\d.]+)\)', sym_text):
        blk = extract_block(sym_text, m.start())
        num = re.search(r'\(number "([^"]*)"', blk).group(1)
        pins.append(dict(type=m.group(1), x=float(m.group(3)), y=float(m.group(4)), a=int(float(m.group(5))), num=num))
    return pins

# ----------------------------------------------------------------------------- placement
BLOCKS = [
    ("INPUT PROTECTION, REVERSE-POLARITY & EMI PI-FILTER",
     ["J1", "F1", "D1", "Q3", "R1", "D2", "C1", "C2", "L2", "C3"], 30.48, 66.04, 15.24, (15.24, 33.02, 180.34, 93.98)),
    ("CONVERTER INPUT CAPACITORS (CIN, 10 x 4.7 uF/100 V)",
     [f"C{n}" for n in range(4, 15)], 195.58, 66.04, 10.16, (185.42, 33.02, 304.8, 93.98)),
    ("POWER STAGE (100 V MOSFETs, 6.8 uH)",
     ["Q1", "Q2", "R2", "R3", "C15", "R4", "C16", "L1"], 320.04, 66.04, 12.7, (309.88, 33.02, 411.48, 93.98)),
    ("OUTPUT FILTER, CLAMP & INDICATOR",
     [f"C{n}" for n in range(17, 25)] + ["D3", "R5", "D4", "J2"], 289.56, 134.62, 10.16, (279.4, 104.14, 411.48, 162.56)),
    ("LM5146-Q1 CONTROLLER & COMPENSATION",
     ["C25", "R6", "R7", "R8", "C26", "C27", "R9", "C28", "R10", "R11", "R12", "R13", "C29", "C30", "R14", "C31",
      "R15", "R16", "R17"], 27.94, 200.66, 12.7, (15.24, 104.14, 269.24, 220.98)),
    ("CONNECTORS, TEST POINTS, MECHANICAL",
     ["J3", "TP1", "TP2", "TP3", "TP4", "TP5", "TP6", "H1", "H2", "H3", "H4"], 30.48, 246.38, 15.24,
     (15.24, 228.6, 269.24, 271.78)),
]
FIXED = {"U1": (114.3, 154.94)}

NOTES = [
    "DESIGN SUMMARY",
    "VIN 6-60 V (12/24 V automotive incl. cold-crank & suppressed load-dump; 24/48 V industrial)",
    "VOUT 5.00 V +/-1.2 % (0.1 % FB resistors), IOUT 5 A (25 W), FSW 348 kHz (RT 28.7 k), FPWM",
    "L = 6.8 uH -> dIL 1.67 A (33 %) @24 V ; Isat 14 A >= 1.3 x IL,pk 5.97 A",
    "COUT 8 x 22 uF/25 V -> ~141 uF eff, ripple ~6 mVpp ; CIN 10 x 4.7 uF/100 V, <= 88 mVpp (conv. side)",
    "Pi-filter 2.2 uH + 2 x 4.7 uF -> < 2 mVpp at input terminals ; 100 uF/100 V e-cap damping",
    "Type-III comp: fc ~33 kHz, PM ~57-59 deg, GM ~22 dB over 6-60 V and 0.5-5 A",
    "Valley ILIM 422 Ohm (RDS(on) of Q2): Iout limit 6.0 / 8.9 / 12.3 A (min/nom/max), hiccup",
    "UVLO: ON 5.70 V / OFF 5.20 V ; soft-start 5.4 ms ; PGOOD open-drain to VOUT",
    "Protection: 8 A T fuse, 3 kW bidirectional TVS (VRWM 60 V), low-side NMOS reverse-polarity (-60 V)",
    "All MOSFETs/IC/input caps rated 100 V ; output caps 25 V (>= 1.5 x 5 V incl. DC-bias)",
    "DNP: R4/C16 SW snubber, R17 (diode-emulation select). Loop injection: R12 (TP3 <-> TP6)",
]

def fmt(v):
    return f"{v:.2f}".rstrip("0").rstrip(".")

def build():
    sheet_uuid = DU("root-sheet")
    lib_needed = sorted({p["lib_id"] for p in PARTS} | {"power:PWR_FLAG"})
    lib_texts = {lid: lib_symbol(lid) for lid in lib_needed}
    lib_pins = {lid: parse_pins(t) for lid, t in lib_texts.items()}

    pos = dict(FIXED)
    for title, refs, x0, y0, step, frame in BLOCKS:
        for i, r in enumerate(refs):
            pos[r] = (x0 + i * step, y0)

    items = []
    def label(net, x, y, ang):
        just = {0: "left bottom", 90: "left bottom", 180: "right bottom", 270: "right bottom"}[ang]
        items.append(f'(label "{net}" (at {fmt(x)} {fmt(y)} {ang}) (effects (font (size 1.27 1.27)) (justify {just})) '
                     f'(uuid "{U()}"))')
    def wire(x1, y1, x2, y2):
        items.append(f'(wire (pts (xy {fmt(x1)} {fmt(y1)}) (xy {fmt(x2)} {fmt(y2)})) (stroke (width 0) (type default)) '
                     f'(uuid "{U()}"))')

    def place(ref, lib_id, value, X, Y, pins_net, fields, dnp=False, in_bom=True, on_board=True, fp=""):
        pins = lib_pins[lib_id]
        su = DU("sym-" + ref)
        ys = [Y - p["y"] for p in pins] or [Y]
        xs = [X + p["x"] for p in pins] or [X]
        vertical2 = len(pins) == 2 and all(abs(p["x"]) < 0.01 for p in pins)
        if vertical2:
            rp, vp, just = (X + 3.81, Y - 1.27, "left"), (X + 3.81, Y + 1.27, "left"), "left"
        else:
            rp, vp, just = (X, min(ys) - 3.81, None), (X, max(ys) + 3.81, None), None
        j = f" (justify {just})" if just else ""
        props = [f'(property "Reference" "{ref}" (at {fmt(rp[0])} {fmt(rp[1])} 0) (effects (font (size 1.27 1.27)){j}))',
                 f'(property "Value" "{value}" (at {fmt(vp[0])} {fmt(vp[1])} 0) (effects (font (size 1.27 1.27)){j}))',
                 f'(property "Footprint" "{fp}" (at {fmt(X)} {fmt(Y)} 0) (hide yes) {FONT})',
                 f'(property "Datasheet" "" (at {fmt(X)} {fmt(Y)} 0) (hide yes) {FONT})']
        for k, v in fields.items():
            v = str(v).replace('"', "'")
            props.append(f'(property "{k}" "{v}" (at {fmt(X)} {fmt(Y)} 0) (hide yes) {FONT})')
        pin_entries = " ".join(f'(pin "{p["num"]}" (uuid "{DU("pin-" + ref + "-" + p["num"] + str(i))}"))'
                               for i, p in enumerate(pins))
        items.append(f'(symbol (lib_id "{lib_id}") (at {fmt(X)} {fmt(Y)} 0) (unit 1) (exclude_from_sim no) '
                     f'(in_bom {"yes" if in_bom else "no"}) (on_board {"yes" if on_board else "no"}) '
                     f'(dnp {"yes" if dnp else "no"}) (uuid "{su}") {" ".join(props)} {pin_entries} '
                     f'(instances (project "{PROJECT}" (path "/{sheet_uuid}" (reference "{ref}") (unit 1)))))')
        done = set()
        for p in pins:
            px, py = X + p["x"], Y - p["y"]
            key = (round(px, 2), round(py, 2))
            net = pins_net.get(p["num"], "")
            if key in done:
                continue
            done.add(key)
            if p["type"] == "no_connect" or net == "":
                items.append(f'(no_connect (at {fmt(px)} {fmt(py)}) (uuid "{U()}"))')
                continue
            a = math.radians(p["a"])
            ox, oy = -round(math.cos(a)), round(math.sin(a))
            ex, ey = px + ox * G, py + oy * G
            wire(px, py, ex, ey)
            ang = {(-1, 0): 180, (1, 0): 0, (0, -1): 90, (0, 1): 270}[(ox, oy)]
            label(net, ex, ey, ang)
        return su

    sym_uuid = {}
    for p in PARTS:
        X, Y = pos[p["ref"]]
        fields = {"Manufacturer": p["mfr"], "MPN": p["mpn"], "Alt_Source": p["alt"], "Tolerance": p["tol"],
                  "Rating": p["rating"], "Description": p["desc"]}
        sym_uuid[p["ref"]] = place(p["ref"], p["lib_id"], p["value"], X, Y, p["pins"], fields, dnp=p["dnp"],
                                   fp=p["fp"])
    # power flags
    for i, (net, xy) in enumerate([("VIN", (215.9, 246.38)), ("GND", (231.14, 246.38))]):
        place(f"#FLG0{i + 1}", "power:PWR_FLAG", "PWR_FLAG", xy[0], xy[1], {"1": net}, {}, in_bom=False, on_board=False)

    # frames, titles, notes
    for title, refs, x0, y0, step, (x1, y1, x2, y2) in BLOCKS:
        items.append(f'(rectangle (start {x1} {y1}) (end {x2} {y2}) (stroke (width 0.254) (type dash)) (fill (type none)) '
                     f'(uuid "{U()}"))')
        items.append(f'(text "{title}" (exclude_from_sim no) (at {x1 + 1.27} {y1 + 3.81} 0) '
                     f'(effects (font (size 2 2) (thickness 0.4) (bold yes)) (justify left bottom)) (uuid "{U()}"))')
    x1, y1 = 279.4, 172.72
    items.append(f'(rectangle (start {x1} {y1}) (end 411.48 {y1 + 6.35 + 4.2 * len(NOTES)}) (stroke (width 0.254) (type solid)) '
                 f'(fill (type none)) (uuid "{U()}"))')
    for i, n in enumerate(NOTES):
        sz = "(size 2 2) (thickness 0.4) (bold yes)" if i == 0 else "(size 1.5 1.5)"
        items.append(f'(text "{n}" (exclude_from_sim no) (at {x1 + 2.54} {y1 + 5.08 + 4.2 * i} 0) '
                     f'(effects (font {sz}) (justify left bottom)) (uuid "{U()}"))')
    # extra annotation in the controller block
    for i, t in enumerate(["Place R10/R11/C29-C31/R13/R14 next to U1 FB pin; FB_TOP is a Kelvin sense from COUT (via R12).",
                           "U1 exposed pad (21) and pin 15 -> GND plane with thermal vias; AGND (6) and PGND (12) join at EP."]):
        items.append(f'(text "{t}" (exclude_from_sim no) (at 20.32 {121.92 + 3.81 * i} 0) '
                     f'(effects (font (size 1.5 1.5)) (justify left bottom)) (uuid "{U()}"))')

    out = ["(kicad_sch", "(version 20250610)", '(generator "eeschema")', '(generator_version "10.0")',
           f'(uuid "{sheet_uuid}")', '(paper "A3")',
           f'(title_block (title "{TITLE}") (date "{DATE}") (rev "{REV}") (company "") '
           f'(comment 1 "6-60 V in, 5 V / 5 A out, 348 kHz, LM5146-Q1 + 100 V NMOS") '
           f'(comment 2 "Generated from hardware/scripts/design_data.py - edit there and re-run"))',
           "(lib_symbols", *lib_texts.values(), ")", *items,
           '(sheet_instances (path "/" (page "1")))', "(embedded_fonts no)", ")"]
    global LAST
    LAST = (out[:7], list(lib_texts.values()), items, out[-3:])
    path = os.path.join(HW, f"{PROJECT}.kicad_sch")
    open(path, "w", encoding="utf-8").write("\n".join(out) + "\n")

    # custom symbol library + sym-lib-table
    lib = ["(kicad_symbol_lib (version 20251024) (generator \"gen_schematic.py\") (generator_version \"10.0\")",
           lm5146_sym("LM5146-Q1"), nmos_sym("NMOS_SO8FL"), ")"]
    open(os.path.join(HW, "buck25w.kicad_sym"), "w", encoding="utf-8").write("\n".join(lib) + "\n")
    open(os.path.join(HW, "sym-lib-table"), "w", encoding="utf-8").write(
        '(sym_lib_table\n  (version 7)\n  (lib (name "buck25w")(type "KiCad")(uri "${KIPRJMOD}/buck25w.kicad_sym")'
        '(options "")(descr "25W buck custom symbols"))\n)\n')
    print("schematic written:", path)
    return sym_uuid

if __name__ == "__main__":
    build()
