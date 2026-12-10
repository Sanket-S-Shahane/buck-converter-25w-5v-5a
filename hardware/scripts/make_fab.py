"""Fill zones, run DRC/ERC and export every fabrication / assembly output into ../../fab (system Python)."""
import os, subprocess, shutil, zipfile, sys
HERE = os.path.dirname(os.path.abspath(__file__)); HW = os.path.dirname(HERE); ROOT = os.path.dirname(HW)
sys.path.insert(0, HERE)
from design_data import PROJECT
CLI = r"E:\Kicad\bin\kicad-cli.exe"
PCB = os.path.join(HW, PROJECT + ".kicad_pcb"); SCH = os.path.join(HW, PROJECT + ".kicad_sch")
FAB = os.path.join(ROOT, "fab"); G = os.path.join(FAB, "gerbers"); A = os.path.join(FAB, "assembly"); R = os.path.join(FAB, "renders")
for d in (G, A, R):
    os.makedirs(d, exist_ok=True)
def run(*a):
    r = subprocess.run([CLI, *a], capture_output=True, text=True)
    out = (r.stdout + r.stderr).strip().splitlines()
    print("  ", a[0], a[1], "->", out[-1] if out else "", "" if r.returncode == 0 else "(rc=%d)" % r.returncode)
    return r
print("ERC / DRC")
run("sch", "erc", "--severity-all", "--exit-code-violations", "-o", os.path.join(FAB, "erc_report.txt"), SCH)
run("pcb", "drc", "--schematic-parity", "--refill-zones", "--save-board", "--severity-all", "--exit-code-violations",
    "-o", os.path.join(FAB, "drc_report.txt"), PCB)
print("Gerbers / drill")
for f in os.listdir(G):
    os.remove(os.path.join(G, f))
LAYERS = "F.Cu,In1.Cu,In2.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts"
run("pcb", "export", "gerbers", "--layers", LAYERS, "--subtract-soldermask", "--use-drill-file-origin", "-o", G, PCB)
run("pcb", "export", "drill", "--format", "excellon", "--excellon-units", "mm", "--excellon-separate-th",
    "--generate-map", "--map-format", "pdf", "--drill-origin", "plot", "-o", G + os.sep, PCB)
zp = os.path.join(FAB, PROJECT + "_gerbers_drill.zip")
with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
    for f in sorted(os.listdir(G)):
        z.write(os.path.join(G, f), f)
print("   zip ->", zp)
print("Assembly")
run("pcb", "export", "pos", "--format", "csv", "--units", "mm", "--side", "front", "--exclude-dnp", "--smd-only", "--use-drill-file-origin",
    "-o", os.path.join(A, PROJECT + "_pick_and_place_top.csv"), PCB)
run("pcb", "export", "ipc2581", "-o", os.path.join(A, PROJECT + "_IPC2581.xml"), PCB)
run("pcb", "export", "pdf", "--layers", "F.Fab,F.Courtyard,Edge.Cuts", "--mode-single", "--include-border-title",
    "-o", os.path.join(A, PROJECT + "_assembly_top.pdf"), PCB)
run("pcb", "export", "pdf", "--layers", "F.Cu,F.Silkscreen,Edge.Cuts,In1.Cu,In2.Cu,B.Cu", "--mode-separate",
    "-o", os.path.join(A, "layers") + os.sep, PCB)
run("sch", "export", "pdf", "-o", os.path.join(FAB, PROJECT + "_schematic.pdf"), SCH)
run("pcb", "export", "step", "--subst-models", "--force", "-o", os.path.join(FAB, PROJECT + ".step"), PCB)
print("Renders")
run("pcb", "render", "--side", "top", "--width", "2000", "--height", "1300", "--quality", "high", "-o", os.path.join(R, "top.png"), PCB)
run("pcb", "render", "--side", "bottom", "--width", "2000", "--height", "1300", "--quality", "high", "-o", os.path.join(R, "bottom.png"), PCB)
run("pcb", "render", "--rotate", "-45,0,30", "--zoom", "0.9", "--width", "2000", "--height", "1400", "--quality", "high",
    "-o", os.path.join(R, "iso.png"), PCB)
