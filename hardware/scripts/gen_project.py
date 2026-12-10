"""Writes the KiCad project file (.kicad_pro: net classes, design rules) and custom DRC rules (.kicad_dru)."""
import json, os, uuid
from design_data import PROJECT, HV_NETS, SWN_NETS

HERE = os.path.dirname(os.path.abspath(__file__))
HW = os.path.dirname(HERE)
_ns = uuid.UUID("6f1b0c52-25a0-4c1e-9b8e-5b0c25e0a5a5")
SHEET = str(uuid.uuid5(_ns, "root-sheet"))

def nc(name, clr, tw, vd, vdr, prio):
    return {"name": name, "clearance": clr, "track_width": tw, "via_diameter": vd, "via_drill": vdr,
            "microvia_diameter": 0.3, "microvia_drill": 0.1, "diff_pair_width": 0.2, "diff_pair_gap": 0.25,
            "diff_pair_via_gap": 0.25, "wire_width": 6, "bus_width": 12, "line_style": 0,
            "pcb_color": "rgba(0, 0, 0, 0.000)", "schematic_color": "rgba(0, 0, 0, 0.000)", "priority": prio}

pro = {
    "board": {
        "design_settings": {
            "defaults": {"board_outline_line_width": 0.1, "copper_line_width": 0.2, "copper_text_size_h": 1.5,
                         "copper_text_size_v": 1.5, "copper_text_thickness": 0.3, "silk_line_width": 0.15,
                         "silk_text_size_h": 1.0, "silk_text_size_v": 1.0, "silk_text_thickness": 0.15},
            "rules": {"min_clearance": 0.15, "min_track_width": 0.15, "min_via_diameter": 0.45,
                      "min_through_hole_diameter": 0.2, "min_via_annular_width": 0.1, "min_copper_edge_clearance": 0.3,
                      "min_hole_clearance": 0.25, "min_hole_to_hole": 0.25, "min_silk_clearance": 0.0,
                      "min_text_height": 0.8, "min_text_thickness": 0.12, "solder_mask_to_copper_clearance": 0.0,
                      "use_height_for_length_calcs": True},
            "track_widths": [0.0, 0.25, 0.4, 0.65, 1.0, 2.0],
            "via_dimensions": [{"diameter": 0.0, "drill": 0.0}, {"diameter": 0.6, "drill": 0.3},
                               {"diameter": 0.8, "drill": 0.4}],
            "rule_severities": {"lib_footprint_mismatch": "ignore", "lib_footprint_issues": "ignore",
                                "silk_overlap": "ignore", "silk_over_copper": "warning", "silk_edge_clearance": "ignore",
                                "text_height": "ignore", "footprint_type_mismatch": "ignore"},
        }
    },
    "meta": {"filename": PROJECT + ".kicad_pro", "version": 3},
    "net_settings": {
        "classes": [nc("Default", 0.2, 0.25, 0.6, 0.3, 2147483647),
                    nc("Power", 0.25, 1.0, 0.8, 0.4, 1),
                    nc("HV", 0.4, 1.0, 0.8, 0.4, 0),
                    nc("SWN", 0.4, 0.6, 0.6, 0.3, 0)],
        "meta": {"version": 4},
        "netclass_patterns": [{"netclass": "HV", "pattern": "/" + n} for n in HV_NETS] +
                             [{"netclass": "SWN", "pattern": "/" + n} for n in SWN_NETS] +
                             [{"netclass": "Power", "pattern": "/" + n} for n in ["VOUT", "GND"]],
    },
    "schematic": {"legacy_lib_dir": "", "legacy_lib_list": []},
    "sheets": [[SHEET, "Root"]],
    "text_variables": {},
}
open(os.path.join(HW, PROJECT + ".kicad_pro"), "w").write(json.dumps(pro, indent=2))

dru = """(version 1)
# Rules later in this file take precedence over earlier ones.

# HV input nets (6-60 V + transients) and the switch-node group vs everything else: 0.4 mm
# (IPC-2221B B2 external uncoated 31-150 V = 0.6 mm, B4 coated = 0.13 mm; solder-masked board -> 0.4 mm chosen)
(rule "HV clearance"
  (constraint clearance (min 0.4mm))
  (condition "(A.NetClass == 'HV' || A.NetClass == 'SWN') && A.Net != B.Net"))

# Inside the switch-node group (SW/BST/HO/HO_G/SNB/ILIM) the potential difference is <= VCC (7.5 V)
(rule "SWN group"
  (constraint clearance (min 0.2mm))
  (condition "A.NetClass == 'SWN' && B.NetClass == 'SWN'"))

# SO-8FL / TDSON pins are 1.27 mm pitch inside the package
(rule "FET pins"
  (constraint clearance (min 0.2mm))
  (condition "A.Type == 'Pad' && B.Type == 'Pad' && A.Parent == B.Parent"))

# Fine-pitch QFN (0.5 mm pitch) and its fan-out: the package sets the clearance
(rule "U1 fine pitch"
  (constraint clearance (min 0.15mm))
  (condition "A.intersectsCourtyard('U1')"))
"""
open(os.path.join(HW, PROJECT + ".kicad_dru"), "w").write(dru)
print("project + rules written; sheet", SHEET)
