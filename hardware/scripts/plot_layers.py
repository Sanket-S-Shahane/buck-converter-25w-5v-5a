"""Quick raster preview of copper layers (zones fills, tracks, pads, vias) coloured by net. KiCad python."""
import sys, os, colorsys, hashlib
import pcbnew
from PIL import Image, ImageDraw, ImageFont
pcb, outdir = sys.argv[1], sys.argv[2]
S = 12.0
b = pcbnew.LoadBoard(pcb)
bb = b.GetBoardEdgesBoundingBox()
x0, y0 = bb.GetLeft(), bb.GetTop()
W, H = int(pcbnew.ToMM(bb.GetWidth()) * S) + 2, int(pcbnew.ToMM(bb.GetHeight()) * S) + 2
def xy(p): return ((p.x - x0) / 1e6 * S, (p.y - y0) / 1e6 * S)
def col(net):
    if net in ("", None): return (90, 90, 90)
    if net.endswith("GND"): return (40, 70, 140)
    h = int(hashlib.md5(net.encode()).hexdigest()[:6], 16) / 0xFFFFFF
    r, g, bl = colorsys.hsv_to_rgb(h, 0.75, 0.95)
    return (int(r * 255), int(g * 255), int(bl * 255))
for lname, lid in (("F.Cu", pcbnew.F_Cu), ("In1.Cu", pcbnew.In1_Cu), ("In2.Cu", pcbnew.In2_Cu), ("B.Cu", pcbnew.B_Cu)):
    im = Image.new("RGB", (W, H), (0, 0, 0)); d = ImageDraw.Draw(im)
    for z in b.Zones():
        if not z.IsOnLayer(lid): continue
        ps = z.GetFilledPolysList(lid)
        c = col(z.GetNetname())
        for i in range(ps.OutlineCount()):
            o = ps.Outline(i)
            d.polygon([xy(o.CPoint(k)) for k in range(o.PointCount())], fill=c)
            for h in range(ps.HoleCount(i)):
                hh = ps.Hole(i, h)
                d.polygon([xy(hh.CPoint(k)) for k in range(hh.PointCount())], fill=(0, 0, 0))
    for t in b.GetTracks():
        c = tuple(min(255, int(v * 1.0)) for v in col(t.GetNetname()))
        if t.GetClass() == "PCB_VIA":
            p = xy(t.GetPosition()); r = t.GetWidth(lid) / 1e6 * S / 2
            d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=(230, 230, 230)); continue
        if t.GetLayer() != lid: continue
        d.line([xy(t.GetStart()), xy(t.GetEnd())], fill=(255, 255, 255), width=max(1, int(t.GetWidth() / 1e6 * S)))
    for fp in b.GetFootprints():
        for p in fp.Pads():
            if not p.IsOnLayer(lid): continue
            poly = p.GetEffectivePolygon(lid)
            for i in range(poly.OutlineCount()):
                o = poly.Outline(i)
                d.polygon([xy(o.CPoint(k)) for k in range(o.PointCount())], fill=col(p.GetNetname()), outline=(255, 255, 0))
        if lid == pcbnew.F_Cu:
            p = xy(fp.GetPosition()); d.text((p[0] + 3, p[1] - 6), fp.GetReference(), fill=(255, 255, 255))
    im.save(os.path.join(outdir, lname + ".png"))
print("ok", W, H)
