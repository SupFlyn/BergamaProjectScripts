# -*- coding: utf-8 -*-
"""Bergama N6: the clear pane with mirror dots of 0.2 mm instead of 1 mm, same share of reflection.  In the large finals a pixel held too few of the 1 mm dots: speckles on people and sky behind the glass.  v2, 25 Dec 2026 (v2: DOTS = dots per cm; 50 stopped the graphics driver in the cafe).  Executed inside a job just before the picture starts; R_ = view script with pane_material()."""
DOTS = globals().get("DOTS", 50)
_s = open(R_, encoding="utf-8").read()
_i = _s.index("def pane_material():")
_f = _s[_i:_s.index("    return m\n\n", _s.index("save_loaded_asset(m)", _i)) + len("    return m\n")]
for _a, _b in (("floor(W * 10.0)", "floor(W * %.1f)" % DOTS), ('"M_PaneN6"', '"M_PaneN6fine_%s"' % ("" if DOTS == 50 else "d%d_" % DOTS))):
    assert _f.count(_a) == 1, _a
    _f = _f.replace(_a, _b)
exec(compile(_f, "fine_pane", "exec"), globals())