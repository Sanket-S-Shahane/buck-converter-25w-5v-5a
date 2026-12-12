# Setup used for this PCB design

This board was designed with **Claude Code** driving **KiCad** through Python scripts. Claude wrote the calculations and the scripts, and the scripts generate the schematic, PCB, BOM and fabrication files. This page lists the exact setup, how to recreate it on your own PC, and how to push a design like this to GitHub.

## 1. Tools used

| Tool | Version used | Purpose |
|---|---|---|
| Windows 11 Pro | 23H2 | Operating system |
| [Claude Code](https://claude.com/claude-code) (Claude desktop app, Code tab) | Claude Opus 5.5 model | Does the engineering work: calculations, writing scripts, running KiCad, checking results |
| [KiCad](https://www.kicad.org/download/) | 10.0.9 | Schematic + PCB tool. Its bundled Python (3.11) provides the `pcbnew` module, and `kicad-cli` runs ERC/DRC and exports Gerbers |
| [Python](https://www.python.org/downloads/) | 3.10 | Runs the calculation, schematic, BOM and export scripts |
| Pillow (Python package) | 11.3 | Image handling for previews (`pip install pillow`) |
| [Git](https://git-scm.com/download/win) | 2.54 | Version control |
| [GitHub CLI (`gh`)](https://cli.github.com/) | 2.101 | Create the GitHub repo and push from the command line |

## 2. Installation (one time)

### 2.1 KiCad
1. Download KiCad 10 for Windows from <https://www.kicad.org/download/> and install it.
2. This project used the install folder `E:\Kicad`. If you install somewhere else (the default is `C:\Program Files\KiCad\10.0`), change the path in these three places:
   - `hardware/scripts/gen_schematic.py` → `KICAD_SYM`
   - `hardware/scripts/gen_pcb.py` → `FPDIR`
   - `hardware/scripts/make_fab.py` → `CLI`
3. Check it works:
   ```powershell
   E:\Kicad\bin\kicad-cli.exe version
   ```

### 2.2 Python
1. Install Python 3.10 or newer from <https://www.python.org/downloads/>. Tick **"Add python.exe to PATH"** during install.
2. Install Pillow:
   ```powershell
   python -m pip install pillow
   ```
   The calculation script needs only the standard library.

### 2.3 Git and GitHub CLI
1. Install Git from <https://git-scm.com/download/win>.
2. Install the GitHub CLI:
   ```powershell
   winget install --id GitHub.cli
   ```
3. Set your Git name and email (once per PC):
   ```powershell
   git config --global user.name "Your Name"
   ```
   ```powershell
   git config --global user.email "you@example.com"
   ```
4. Log in to GitHub:
   ```powershell
   gh auth login
   ```
   Choose GitHub.com → HTTPS → log in with a web browser.

### 2.4 Claude Code
1. Install the Claude desktop app from <https://claude.com/download> and sign in.
2. Open the **Code** tab and choose the design folder as the working folder.
3. You can also use Claude Code in a terminal: see <https://docs.claude.com/en/docs/claude-code>.

## 3. How the design was made

1. **Prompt.** Start Claude Code in an empty project folder and give it the design prompt. The exact prompt is in [PROMPTS.md](PROMPTS.md).
2. **Calculations.** Claude writes `calc/design_calcs.py` (inductor, capacitors, loop compensation, losses, protection) and checks every number against the design rules. Output: `calc/design_calcs_report.txt`.
3. **Single source of truth.** Every part, value, part number and net goes into `hardware/scripts/design_data.py`. Schematic, PCB and BOM are all generated from this file, so they can never disagree.
4. **Generate the design.** The scripts below build the KiCad files.
5. **Check.** `kicad-cli` runs ERC (schematic), DRC (PCB) and schematic↔PCB parity. Claude fixes every error and re-runs until all are 0.
6. **Review.** Look at the 3D renders and reports, and question the design yourself. AI speeds the work up; the engineer still has to check it.
7. **Export.** Gerbers, drill, pick-and-place, BOM, STEP and PDFs go into `fab/`.

### Regenerating everything

Run these from the `hardware` folder, in this order:

```powershell
python scripts\gen_schematic.py
```
```powershell
E:\Kicad\bin\python.exe scripts\gen_pcb.py
```
```powershell
python scripts\gen_project.py
```
```powershell
python scripts\make_fab.py
```
```powershell
python scripts\gen_bom.py
```

| Script | Runs with | Does |
|---|---|---|
| `gen_schematic.py` | Python | Writes the KiCad schematic from `design_data.py` |
| `gen_pcb.py` | **KiCad's Python** (needs `pcbnew`) | Places parts, routes tracks, pours copper, adds ground vias, writes the PCB |
| `gen_project.py` | Python | Writes the project file: net classes and custom clearance rules |
| `make_fab.py` | Python (calls `kicad-cli`) | Fills zones, runs ERC/DRC, exports all fabrication files and renders |
| `gen_bom.py` | Python | Writes `fab/BOM_*.csv` and `docs/BOM.md` |

To change a part, edit `design_data.py` only, then run the five scripts again.

To open the design by hand, double-click `hardware/BUCK_25W_5V5A.kicad_pro` in KiCad.

## 4. Pushing the design to GitHub

Run these from the design folder (the one containing `README.md`).

1. **Add a `.gitignore`** so KiCad's personal settings and backups stay out of the repo (this repo's [.gitignore](.gitignore) is a good template).
2. **Add a `.gitattributes` with `* -text`.** This stops Git changing line endings, which would otherwise alter Gerber, drill and STEP files.
3. **Create the local repo and first commit:**
   ```powershell
   git init -b main
   ```
   ```powershell
   git add -A
   ```
   ```powershell
   git commit -m "Initial design"
   ```
4. **Create the GitHub repo and push** (replace the name; use `--private` instead of `--public` if you don't want it visible yet):
   ```powershell
   gh repo create your-repo-name --public --source . --remote origin --push
   ```
5. **Later changes:**
   ```powershell
   git add -A
   ```
   ```powershell
   git commit -m "Describe the change"
   ```
   ```powershell
   git push
   ```

You can also just ask Claude Code: *"make a new git repo, commit this folder and push it to GitHub as a public repo"*. It runs the same commands.

## 5. Tips

- **Write a precise prompt.** State the specs, the design rules and the deliverables, like in [PROMPTS.md](PROMPTS.md). The better the spec, the better the result.
- **Ask for one source of truth** (`design_data.py`). Then every change regenerates consistently.
- **Insist on 0 ERC / 0 DRC / 0 parity errors** before calling it done.
- **Check the numbers yourself.** For example, here the 1 % feedback resistors failed the ±2 % spec in the worst case, so the design moved to 0.1 % resistors.
- **Build and test before trusting it.** The bring-up and test plan is in [docs/Design_Inputs_and_Considerations.md](docs/Design_Inputs_and_Considerations.md).
