# Bergama stream edge blocks: one overview sheet, a large map on top, then the 13 pictures in groups (similar scenes beside each other)
# Run:   python bergama_edge_overview_v1.py <folder with <block>.png made by bergama_edge_labels_v1.py ... --no-map> <output .svg>
import base64, io, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
import bergama_edge_labels_v1 as L

src, out = sys.argv[1:3]
W, M, GAP, px = 4400, 60, 60, 11.0                         # sheet width, margin, gap, pixels per unit of the text and dots
COL = (W - 2 * M - 3 * GAP) / 4
text = lambda x, y, size, t, w=600: '<text x="%.1f" y="%.1f" font-family="%s, Arial, sans-serif" font-weight="%d" font-size="%.1f" fill="#%s">%s</text>' % (x, y, L.FONT, w, size, L.INK, t)
s = [text(M, 130, 92, "Stream Edge Typologies")]
m, h = L.key_map(M, 190, W - 2 * M, px * 1.9)
s += m
y = 190 + h + 100
for (name, blocks), colour in zip(L.GROUPS, L.TOPIC):
    s.append('<path d="M%d %.1fH%d" stroke="#%s" stroke-width="2.5"/>' % (M, y, W - M, L.LINE) + '<circle cx="%d" cy="%.1f" r="24" fill="#%s" stroke="#%s" stroke-width="3"/>' % (M + 26, y + 59, colour, L.INK) + text(M + 72, y + 78, 56, name))
    y += 120
    low = 0
    for i, (k, _) in enumerate(blocks):
        im = Image.open(os.path.join(src, k + ".png")).convert("RGB")
        b = io.BytesIO(); im.save(b, "JPEG", quality=92)
        hi = COL * im.size[1] / im.size[0]
        s.append('<image x="%.1f" y="%.1f" width="%.1f" height="%.1f" xlink:href="data:image/jpeg;base64,%s"/>' % (M + i * (COL + GAP), y, COL, hi, base64.b64encode(b.getvalue()).decode()))
        low = max(low, hi)
    y += low + 50
open(out, "w", encoding="utf-8").write('<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 %d %.0f"><rect width="%d" height="%.0f" fill="#ffffff"/>%s</svg>' % (W, y, W, y, "\n".join(s)))
print("overview: %d x %.0f" % (W, y))
