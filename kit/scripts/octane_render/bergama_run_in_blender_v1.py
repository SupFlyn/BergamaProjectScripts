# -*- coding: utf-8 -*-
"""Bergama: runs one of our plain Python scripts with Blender's own Python, so a computer without numpy, Pillow and scipy needs no installation.  v1, 26 Dec 2026
Run     blender --background --python bergama_run_in_blender_v1.py -- <script.py> <its arguments>
Works when the last line is "RUN ok"."""
import os, runpy, sys, traceback
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "helpers")]
A = sys.argv[sys.argv.index("--") + 1:]
sys.argv = [os.path.join(HERE, A[0])] + A[1:]
try:
    runpy.run_path(sys.argv[0], run_name="__main__")
    print("RUN ok", flush=True)
except SystemExit as e:
    print("RUN ok" if not e.code else "FLAG stopped with %s" % e.code, flush=True)
except Exception:
    print("FLAG stopped: " + traceback.format_exc(), flush=True)
