# -*- coding: utf-8 -*-
"""between the two parts of the open piece: water brought to our level, the pull along the stream set to what our flow needs.  python water_open_next.py <tag of part 1> <tag of part 2> <fall of our level, m per m>"""
import json, subprocess, sys
S = __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "bergama_pro_level_v1.py"); P, D = "D:/Bergama/cached/pro_tiles/", "D:/Bergama/cached/water_pair/"; a, b, fall = sys.argv[1], sys.argv[2], float(sys.argv[3])
subprocess.run([sys.executable, S, P + a + "_state.npy", P + b + "_start.npy", D + "ground.npz", D + "flow.npz"], check=True)
q, r = json.load(open(P + a + "_state.json")), json.load(open(P + a + ".json")); n, e, _end, flow = r["steps"][-1]; want, H, g = r["wanted"], .32, 9.81 * fall
full = flow * (H / max(H + e, .1)) ** 1.5; pull = min(max((q["pull"] + g) * (want / max(full, .3 * want)) ** 2 - g, 0), .6)      # drag grows with the square of the speed; flow first brought to our depth
json.dump(dict(sill=q["sill"], more=q["more"], pull=pull, frame=q["frame"]), open(P + b + "_start.json", "w")); print("flow %.0f of %.0f at level %+.1f cm; at our level it would be %.0f; pull %.2f -> %.2f" % (1000 * flow, 1000 * want, 100 * e, 1000 * full, q["pull"], pull))
