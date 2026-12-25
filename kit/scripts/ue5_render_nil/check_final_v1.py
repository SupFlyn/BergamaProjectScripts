# -*- coding: utf-8 -*-
"""Bergama: compares a final with its 960 px test and looks for steps at the tile edges.  v1, 25 Dec 2026.  python check_final_v1.py <final png> <test png> <tiles> <out png for a look at the edges>
Brightness: mean difference per cell of 6 x 4, in 0-255.  Edge: median step across the line, against the lines beside it (ratio about 1 = nothing to see)."""
import sys,numpy as np; from PIL import Image
f,t=(Image.open(p).convert("RGB") for p in sys.argv[1:3]); n=int(sys.argv[3]); a=np.asarray(f.resize(t.size,Image.LANCZOS)).astype(float); b=np.asarray(t).astype(float); h,w=b.shape[:2]
D=np.array([[ (a-b)[h*j//4:h*(j+1)//4,w*i//6:w*(i+1)//6].mean() for i in range(6)] for j in range(4)]); print("mean final %.1f test %.1f; cells from %.1f to %.1f"%(a.mean(),b.mean(),D.min(),D.max()),"FLAG" if abs(D).max()>4 else "ok")
F=np.asarray(f).astype(float).mean(2); H,W=F.shape
for ax,L in ((1,W),(0,H)):
    G=F if ax==1 else F.T; d=abs(np.diff(G,axis=1)); s=np.median(d,axis=0); ms=abs(np.median(np.diff(G,axis=1),axis=0))
    for k in range(1,n):
        c=round(L*k/n); z=slice(max(c-round(L*.06),0),c+round(L*.06)); around=np.r_[ms[z.start-150:z.start],ms[z.stop:z.stop+150]]; m=ms[z]; print("upright" if ax==1 else "level","edge",k,"at",c,"largest one-way step near it %.2f, usual %.2f"%(m.max(),np.percentile(around,99)),"FLAG" if m.max()>2*np.percentile(around,99)+.7 else "ok")
im=Image.new("RGB",(1600,1000)); q=0
for y in (H//n,H*2//n):
    for x in (W//n,W*2//n): im.paste(f.crop((x-400,y-250,x+400,y+250)),((q%2)*800,(q//2)*500)); q+=1
im.save(sys.argv[4])