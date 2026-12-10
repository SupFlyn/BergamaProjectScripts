---
name: run-bergama-scripts
description: Run, test or smoke-check the Bergama scripts headless on Linux - the Archicad (Tapir) build scripts in kit/scripts (N6 building, acbuild) against a fake Archicad port, and the Grasshopper/Rhino scripts in dist/ with the fake Rhino runner. Use to see what a script sends to Archicad, count elements, compare two versions, or check a script runs to the end.
---

# Run the Bergama scripts headless

The real targets (Archicad 30 + Tapir, Rhino 8 / Grasshopper) only exist on Aras's Windows PCs. Here they are faked:
- **Archicad scripts** (`kit/scripts/bergama_n6_building_v*.py`, most recent PRs): `fake_tapir.py` in this folder plays
  Archicad's JSON port, runs the script, records every command and prints a summary.
- **Grasshopper scripts** (`dist/*.py`, built from `src/`): `tools/run_gh.py` / `tools/chain.sh` (fake Rhino, frozen clock).

Paths are relative to the repo root. **Project rule (Aras, 27 Oct 2026): no offline script runs unless Aras asks for one in the thread** - this skill is for when he does.

## Prerequisites
```bash
pip install -q "rhino3dm<9"          # only for the Grasshopper path; rhino3dm 9 breaks survey_to_pickle.py
```
Python 3.13 standard library is enough for `fake_tapir.py`.

## Run: Archicad build script (agent path)
```bash
python3 .claude/skills/run-bergama-scripts/fake_tapir.py kit/scripts/bergama_n6_building_v53.py /tmp/ft53
```
Takes seconds. Prints `commands:` (Tapir command x times), `items:` (elements per Create* command, e.g.
`CreateWalls 223, CreateRoofs 29, CreateObjects 1433`), FLAG lines, last log lines, exit code.
Files in `<out_dir>`: `calls.jsonl` (every request body, one per line), `stdout.txt`, `home/` (fake HOME: the script's
`Downloads/Bergama/logs/` log lands there).

Compare two versions = run both, diff the `items:` lines (v52 -> v53: roofs 65 -> 29, walls 215 -> 223).
Inspect one command: `grep CreateRoofs /tmp/ft53/calls.jsonl | python3 -m json.tool | head`.

Env: `PORT` (default 19723), `FAKE_PROJECT` (path the fake reports as the open project; default
`.../Bergama_N6_building_<VERSION>.pln`). The driver adds `--no-open --port $PORT --base <empty stand-in .pln>` unless given.

## Run: Grasshopper script (fake Rhino)
```bash
python3 tools/survey_to_pickle.py /mnt/project-files/Bergama_Altlik.3dm /tmp/survey.pkl   # once, ~45 s
mkdir -p /tmp/kitdata && cp -r kit/Data/. /tmp/kitdata/
BERGAMA_SURVEY=/tmp/survey.pkl BERGAMA_DATA=/tmp/kitdata STEPS="zone_base" bash tools/chain.sh dist /tmp/gh1
```
Prints `zone_base rc=0 #LOG# ... RESULT: done ...: 224 objects baked`. `STEPS` = script names from `dist/`
(`zone_base masterplan water_balance ...`, default all); per-script stdout in `/tmp/gh1/<step>.stdout`.
Old-vs-new: run the old and new dirs, then `tools/compare.sh runOld runNew` (see README).

## Gotchas
- The fake answers every `Get*` with `{}` (except GetStories / GetProjectInfo), so **~43 FLAG lines are normal**
  (no composite, no favorites, 0 folding doors read back, "FLAG proportion" room lines are the script's own). Judge a
  change by the *difference* in items / FLAGs between two versions, never by the absolute FLAG count.
- `fake_tapir.py` checks no geometry: Archicad can still refuse what passes here.
- `bergama_acbuild_v2_20*.py` (site model) does NOT run here: it needs `FAKE_PROJECT=..._proposal.pln` (else
  PROJECT_GUARD), `Downloads/Bergama/scripts/` + `Data/` (copy `kit/scripts`, `kit/Data` into `<out>/home/Downloads/Bergama/`),
  and then the Grasshopper caches (`cached/bergama_sections/sections.json` ...) that exist only on the PCs. It catches its
  own error and **exits 0** - read `last stdout`, not the exit code.
- `tools/setup.sh` is broken: the run-kit zip it unpacks is gone from project files. Use the commands above instead.

## Troubleshooting
- `AttributeError: 'ObjectAttributes' object has no attribute 'Id'` in survey_to_pickle.py -> rhino3dm 9 is installed; `pip install "rhino3dm<9"`.
- `STOP: ...pln does not exist and no empty template was found` -> you ran the N6 script without the driver; the driver passes `--base`.
- `no Archicad on ports 19723-19743` -> port busy / fake not up; set another `PORT`.
