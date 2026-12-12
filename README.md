# 25 W Synchronous Buck Converter: 6–60 V in, 5 V / 5 A out

**EMBEDDED GARAGE** · Rev A · KiCad 10

Automotive / industrial synchronous buck converter built around the TI **LM5146-Q1** (100 V controller, AEC-Q100). It covers 12 V / 24 V vehicle rails (cold crank down to 6 V, suppressed load dump) and 24 V / 48 V industrial rails.

![Board render](fab/renders/iso.png)

| | |
|---|---|
| Input | 6–60 V, reverse-polarity protected to −60 V, fused 8 A, bidirectional TVS |
| Output | 5.0 V ±1.2 % worst case, 5 A, ripple < 10 mVpp (calculated) |
| Switching frequency | 348 kHz |
| Efficiency (calculated) | ≈ 93.5 % at 24 V / 5 A, ≈ 90.5 % at 60 V |
| PCB | 104 × 65 mm, 4 layers, 1.6 mm FR-4, 1 oz, ENIG |
| Checks | ERC 0, DRC 0, schematic↔PCB parity 0 |

> Status: designed and verified in software only. Not yet built or bench-tested. Follow the bring-up plan in the design document before relying on it.

## Repository layout

| Path | Contents |
|---|---|
| [docs/Design_Inputs_and_Considerations.md](docs/Design_Inputs_and_Considerations.md) | All design inputs, calculations, derating, protection, layout, test plan, risks |
| [docs/BOM.md](docs/BOM.md) | Bill of materials with MPNs, alternates, tolerances, ratings |
| [calc/](calc) | `design_calcs.py` and its report (every number in the docs comes from here) |
| [hardware/](hardware) | KiCad project: schematic, PCB, design rules, symbol library |
| [hardware/scripts/](hardware/scripts) | Python generators; `design_data.py` is the single source of truth |
| [fab/](fab) | Gerbers + drill (zip), pick-and-place, IPC-2581, BOM CSV, schematic PDF, STEP, renders, DRC/ERC reports |
| [PROMPTS.md](PROMPTS.md) | The prompt used to create this design |
| [SETUP.md](SETUP.md) | Tools used (Claude Code + KiCad + Python), how to set them up, and how to push to GitHub |

## Ordering

- PCB: upload `fab/BUCK_25W_5V5A_gerbers_drill.zip` (4 layers, 1.6 mm, 1 oz, ENIG, min drill 0.2 mm).
- Assembly: also send `fab/BOM_BUCK_25W_5V5A.csv` and `fab/assembly/BUCK_25W_5V5A_pick_and_place_top.csv`. R4, C16 and R17 are not fitted.

## Regenerating

From `hardware/` (KiCad 10 installed at `E:\Kicad`; change the path in the commands if yours differs):

```powershell
python scripts\gen_schematic.py
E:\Kicad\bin\python.exe scripts\gen_pcb.py
python scripts\gen_project.py
python scripts\make_fab.py
python scripts\gen_bom.py
```
