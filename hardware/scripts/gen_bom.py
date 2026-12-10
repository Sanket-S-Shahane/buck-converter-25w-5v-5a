"""BOM generator: groups identical parts from design_data.PARTS -> fab/BOM_*.csv and docs/BOM.md (system Python)."""
import csv, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
from design_data import PARTS, PROJECT

PKG = {"R_0603_1608Metric": "0603", "R_1206_3216Metric": "1206", "C_0603_1608Metric": "0603",
       "C_0805_2012Metric": "0805", "C_1210_3225Metric": "1210", "CP_Radial_D10.0mm_P5.00mm": "Radial D10 P5",
       "TDSON-8-1": "SO-8FL / 5x6 DFN", "Texas_RGY_R-PVQFN-N20_EP2.05x3.05mm_ThermalVias": "VQFN-20 3.5x4.5 (RGY)",
       "L_Coilcraft_XAL1010-XXX": "XAL1010 10x11 mm", "L_Coilcraft_XAL5030-XXX": "XAL5030 5.3x5.5 mm",
       "D_SMC": "SMC (DO-214AB)", "D_SMA": "SMA (DO-214AC)", "D_SOD-123": "SOD-123", "LED_0603_1608Metric": "0603",
       "TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal": "THT 2P 5.08 mm",
       "Fuseholder_Cylinder-5x20mm_Schurter_0031_8201_Horizontal_Open": "5x20 mm clips (THT)",
       "PinHeader_1x03_P2.54mm_Vertical": "THT 1x3 2.54 mm", "TestPoint_THTPad_D2.0mm_Drill1.0mm": "pad D2 / 1.0 drill",
       "MountingHole_3.2mm_M3": "NPTH 3.2 mm"}
RDEF = {"0603": "0.1 W / 75 V", "1206": "0.25 W / 200 V"}

def nat(r):
    m = re.match(r"([A-Z]+)(\d+)", r)
    return (m.group(1), int(m.group(2)))

groups = {}
for p in PARTS:
    pkg = PKG.get(p["fp"].split(":")[1], p["fp"].split(":")[1])
    key = (p["value"], p["mpn"], pkg, p["dnp"], p["ref"].rstrip("0123456789"))
    g = groups.setdefault(key, dict(p, refs=[], pkg=pkg))
    g["refs"].append(p["ref"])

rows = []
for g in sorted(groups.values(), key=lambda g: nat(g["refs"][0])):
    refs = sorted(g["refs"], key=nat)
    kind = refs[0].rstrip("0123456789")
    tol, rating = g["tol"], g["rating"]
    if kind == "R" and g["value"] == "0R":
        tol = tol or "jumper <= 50 mOhm"
    if kind == "R" and not rating:
        rating = RDEF.get(g["pkg"], "")
    if kind == "H":
        note = "mechanical - no part"
    elif kind == "TP":
        note = "bare test pad - no part (probe / wire loop)"
    else:
        note = ""
    rows.append({"Item": 0, "Qty": len(refs), "References": " ".join(refs), "Value": g["value"],
                 "Description": g["desc"], "Package": g["pkg"], "Manufacturer": g["mfr"], "MPN": g["mpn"],
                 "Alternate": g["alt"], "Tolerance": tol, "Rating": rating,
                 "Fit": "DNP" if g["dnp"] else ("-" if note else "FIT"), "Note": note})
fit = [r for r in rows if r["Fit"] == "FIT"] + [r for r in rows if r["Fit"] == "DNP"] + [r for r in rows if r["Fit"] == "-"]
for i, r in enumerate(fit, 1):
    r["Item"] = i

os.makedirs(os.path.join(ROOT, "fab"), exist_ok=True); os.makedirs(os.path.join(ROOT, "docs"), exist_ok=True)
cp = os.path.join(ROOT, "fab", "BOM_" + PROJECT + ".csv")
with open(cp, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(fit[0].keys()))
    w.writeheader(); w.writerows(fit)

n_fit = sum(r["Qty"] for r in fit if r["Fit"] == "FIT")
n_lines = sum(1 for r in fit if r["Fit"] == "FIT")
md = ["# Bill of Materials - %s" % PROJECT, "",
      "Generated from `hardware/scripts/design_data.py` (single source of truth for schematic, PCB and BOM).", "",
      "**%d placed parts on %d BOM lines**, plus DNP options and mechanical items listed at the end. "
      "All MLCCs are X7R/X7S/C0G automotive grade (AEC-Q200). Semiconductors are AEC-Q101/Q100 where an automotive "
      "grade exists. Capacitance values are nominal; see the design document for the DC-bias derating." % (n_fit, n_lines), "",
      "| # | Qty | References | Value | Description | Package | Manufacturer | MPN | Alternate | Tol. | Rating | Fit |",
      "|---|---|---|---|---|---|---|---|---|---|---|---|"]
for r in fit:
    md.append("| %d | %d | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
        r["Item"], r["Qty"], r["References"], r["Value"], (r["Description"] + (" (" + r["Note"] + ")" if r["Note"] else "")).replace("|", "/"),
        r["Pkg"] if "Pkg" in r else r["Package"], r["Manufacturer"], r["MPN"], r["Alternate"].replace("|", "/"), r["Tolerance"], r["Rating"], r["Fit"]))
md += ["", "DNP = footprint present, part not fitted by default (see design document section on options)."]
open(os.path.join(ROOT, "docs", "BOM.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
print("BOM:", cp, "| lines:", len(fit), "| placed parts:", n_fit)
