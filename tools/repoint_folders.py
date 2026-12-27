"""Puts the folder layout of 27 Dec 2026 into the Bergama scripts (.py, .ps1, .bat). Safe to run twice.

  py -3 repoint_folders.py <folder> [<folder> ...] [--backup <folder>]

Root: D:\\Bergama when D:\\Bergama\\scripts exists, else Downloads\\Bergama. No "Project Files", no links.
Data\\assets -> Assets\\plan_sources, Data\\cutouts + heritage_photos -> Assets, objects -> Assets\\objects,
archicad -> Archicad\\01_master, output\\n6_building -> Archicad\\04_buildings\\N6\\n6_building,
output\\linked_buildings -> cached\\linked_buildings.
cached and output of bergama_ue5, edge_blocks, urban_board and personal_boards: in Assets when the folder is there.
output of node_context, canopy_slim, begum_community, heritage, kizil_avlu_plan: in Archicad when the folder is there.
A Python file that would no longer compile is left as it was and printed. --backup keeps each old version.
Not touched: folders octane_render, site_ground_up*, _before*, _archive*; bergama_site_rebuild* (they get their paths by
hand); the *_data.py files (the scripts check their fingerprint).
"""
import os
import re
import shutil
import sys

S = r"(\\\\|\\|/)"
Q = r"[\"']"


def root(m):
    osm, home, q = m.group(1), m.group(2), m.group(3)
    d, s = q + "D:\\\\Bergama" + q, q + "D:\\\\Bergama\\\\scripts" + q
    old = "%s.path.join(%s, %sDownloads%s, %sBergama%s)" % (osm, home, q, q, q, q)
    new = "(%s if %s.path.isdir(%s) else %s)" % (d, osm, s, old)
    return new if m.group(4) == ")" else "%s.path.join(%s," % (osm, new)


def lib(m):
    return m.group(1) + "Assets" + m.group(1) + ", " + m.group(1) + (
        "plan_sources" if m.group(2) == "assets" else m.group(2)) + m.group(1)


RULES = [
    # the root
    (r"(?<!else )\b(\w+)\.path\.join\(\s*(\w+\.path\.expanduser\(\s*[\"']~[\"']\s*\)|HOME|home)\s*,\s*([\"'])Downloads\3\s*,\s*\3Bergama\3\s*([,)])", root),
    (r"(?<!else )pathlib\.Path\.home\(\) / \"Downloads\" / \"Bergama\"",
     lambda m: "(pathlib.Path(\"D:\\\\Bergama\") if pathlib.Path(\"D:\\\\Bergama\\\\scripts\").is_dir() else " + m.group(0) + ")"),
    # written paths
    ("Bergama" + S + "Project Files" + S, r"Bergama\1"),
    ("Bergama" + S + "Project Files(?=" + Q + ")", "Bergama"),
    ("Bergama" + S + "output" + S + "site_ground_up23", r"Bergama\1Archicad\g<1>02_site\1site_ground_up23"),
    ("Bergama" + S + "output" + S + r"site_ground_up(1[3-9]|2[0-2])\b", r"Bergama\1Archicad\g<1>90_older\1site_ground_up\3"),
    ("Bergama" + S + "output" + S + "n6_building", r"Bergama\1Archicad\g<1>04_buildings\1N6\1n6_building"),
    ("Bergama" + S + "output" + S + "community_hub", r"Bergama\1Archicad\g<1>04_buildings\1hub\1community_hub"),
    ("Bergama" + S + r"objects\b", r"Bergama\1Assets\1objects"),
    ("Bergama" + S + "Data" + S + r"assets\b(?!_)", r"Bergama\1Assets\1plan_sources"),
    ("Bergama" + S + "Data" + S + "(cutouts|heritage_photos)", r"Bergama\1Assets\1\3"),
    # os.path.join forms
    (r"([\"'])Data\1\s*,\s*\1(assets|cutouts|heritage_photos)\1", lib),
    (r"\bDATA_DIR,\s*\"assets\"", 'DATA_DIR, "..", "Assets", "plan_sources"'),
    (r"\bDATA_DIR,\s*\"(cutouts|heritage_photos)\"", r'DATA_DIR, "..", "Assets", "\1"'),
    (r"os\.path\.join\(\"assets\", \"(plan|masterlastversion\.svg)\"\)", r'os.path.join("..", "Assets", "plan_sources", "\1")'),
    (r"ROOT, \"objects\"\)", 'ROOT, "Assets", "objects")'),
    (r"AC_DIR = os\.path\.join\(ROOT, \"archicad\"\)", 'AC_DIR = os.path.join(ROOT, "Archicad", "01_master")'),
    (r"ROOT, \"output\", \"n6_building\"\)", 'ROOT, "Archicad", "04_buildings", "N6", "n6_building")'),
    (r"LB_DIR = os\.path\.join\(_BG, \"output\"\)[^\n\r]*", 'LB_DIR = os.path.join(_BG, "Archicad", "04_buildings")'),
    (r"\"output\", \"linked_buildings\"", '"cached", "linked_buildings"'),
]
RULES = [(re.compile(a), b) for a, b in RULES]
LB_ROWS = [("n6_building/", "N6/n6_building/"), ("community_hub/", "hub/community_hub/"),
           ("begum_community/", "Begum/begum_community/")]


WORK = re.compile(r",\s*([\"'])(cached|output)\1\s*,\s*\1([a-z_0-9]+)\1")
IN_ASSETS = ("bergama_ue5", "edge_blocks", "urban_board", "personal_boards")
IN_ARCHICAD = {"node_context": "03_context", "canopy_slim": "05_canopies", "begum_community": "04_buildings/Begum",
               "heritage": "06_heritage", "kizil_avlu_plan": "06_heritage"}


def in_assets(t):
    """os.path.join(ROOT, "cached", "bergama_ue5" ...): takes ROOT\\Assets\\cached\\bergama_ue5 when that folder exists"""
    out, last = [], 0
    for m in WORK.finditer(t):
        if not (m.group(3) in IN_ASSETS or (m.group(2) == "output" and m.group(3) in IN_ARCHICAD)):
            continue
        i, depth = m.start() - 1, 0
        while i >= last and not (depth == 0 and t[i] == "("):          # back to the bracket this part stands in
            if depth == 0 and t[i] in ",\n":
                i = -1
                break
            depth += {")": 1, "(": -1}.get(t[i], 0)
            i -= 1
        if i < last or not t[:i].endswith("os.path.join"):
            continue
        a, q, kind, name = t[i + 1:m.start()], m.group(1), m.group(2), m.group(3)
        n = q + name + q
        if name in IN_ASSETS:
            k = q + kind + q
            new = ", *((%sAssets%s,) if os.path.isdir(os.path.join(%s, %sAssets%s, %s, %s)) else ()), %s, %s" % (
                q, q, a, q, q, k, n, k, n)
        else:
            f = ", ".join(q + x + q for x in ["Archicad"] + IN_ARCHICAD[name].split("/"))
            new = ", *((%s) if os.path.isdir(os.path.join(%s, %s, %s)) else (%soutput%s,)), %s" % (f, a, f, n, q, q, n)
        out += [t[last:m.start()], new]
        last = m.end()
    return "".join(out) + t[last:]


def convert(t):
    for a, b in RULES:
        t = a.sub(b, t)
    # "Project Files" as a part of its own; the lines that test for the folder fall back by themselves
    t = "".join(ln if "isdir(" in ln else ln.replace(', "Project Files"', "") for ln in t.splitlines(True))
    if 'LB_DIR = os.path.join(_BG, "Archicad", "04_buildings")' in t:
        for a, b in LB_ROWS:
            t = t.replace('("' + a, '("' + b)
    return in_assets(t)


def compiles(t, path):
    try:
        compile(t.lstrip("\ufeff"), path, "exec", dont_inherit=True)
        return True
    except (SyntaxError, ValueError):
        return False


def main(args):
    import warnings
    warnings.simplefilter("ignore")
    backup = None
    if "--backup" in args:
        i = args.index("--backup")
        backup = os.path.abspath(args[i + 1])
        del args[i:i + 2]
    seen = changed = 0
    left = []
    for top in args:
        for d, dirs, files in os.walk(top):
            dirs[:] = [x for x in dirs if x not in ("octane_render", "__pycache__", ".git")
                       and not x.startswith(("_before", "_archive", "site_ground_up"))]
            for f in files:
                p = os.path.join(d, f)
                if not f.lower().endswith((".py", ".ps1", ".bat")) or f.endswith("_data.py") or \
                        f.startswith("bergama_site_rebuild") or f == os.path.basename(__file__):
                    continue
                seen += 1
                with open(p, "rb") as h:
                    raw = h.read()
                try:
                    old = raw.decode("utf-8")
                except UnicodeDecodeError:
                    left.append(p + " (not UTF-8)")
                    continue
                new = convert(old)
                if new == old:
                    continue
                if f.lower().endswith(".py") and compiles(old, p) and not compiles(new, p):
                    left.append(p + " (would not compile)")
                    continue
                if backup:
                    b = os.path.join(backup, os.path.relpath(p, top))
                    os.makedirs(os.path.dirname(b), exist_ok=True)
                    if not os.path.exists(b):
                        shutil.copy2(p, b)
                with open(p, "wb") as h:
                    h.write(new.encode("utf-8"))
                changed += 1
    print("%d files looked at, %d changed, %d left as they were" % (seen, changed, len(left)))
    for p in left:
        print("LEFT", p)


if __name__ == "__main__":
    main(sys.argv[1:] or [os.path.dirname(os.path.abspath(__file__))])
