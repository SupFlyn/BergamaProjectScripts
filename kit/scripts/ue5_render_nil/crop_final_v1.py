# -*- coding: utf-8 -*-
"""Bergama: cuts a finished tiled picture to its exact size (Unreal rounds the tiles up and leaves 1 - 4 black rows or columns at the lower and right edge).  v1.  python crop_final_v1.py <picture.png> <W> <H>  -> <picture>_final.png; the original stays"""
import sys; from PIL import Image
p,W,H=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); im=Image.open(p).convert("RGB"); w,h=im.size
assert 0<=w-W<=8 and 0<=h-H<=8,(w,h); im=im.crop((0,0,W,H)); last=[max(max(x) for x in im.crop(b).getdata()) for b in ((0,H-1,W,H),(W-1,0,W,H))]
print("FLAG black edge" if min(last)<8 else "edges ok",im.size,"from",(w,h)); im.save(p[:-4]+"_final.png")