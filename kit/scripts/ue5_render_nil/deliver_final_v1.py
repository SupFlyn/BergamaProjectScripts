# -*- coding: utf-8 -*-
"""Bergama: finished tiled picture -> exact size -> folder finals_river8 (PNG with run log) + JPEG 4:4:4 for Drive, quality 97 or the highest below it that stays under 7 MB.  v1, 25 Dec 2026
python deliver_final_v1.py <key, e.g. h1> <W> <H>      reads output/bergama_ue5/nil/f_<key>/*.png; the originals stay"""
import sys,os,glob,shutil,hashlib; from PIL import Image
k,W,H=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); src=sys.argv[4] if len(sys.argv)>4 else None
O=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), *(("Assets",) if os.path.isdir(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Assets", "output", "bergama_ue5")) else ()), "output", "bergama_ue5","nil"); D=os.path.join(O,"finals_river8"); os.makedirs(D,exist_ok=True)
P=[src] if src else glob.glob(os.path.join(O,"f_"+k,"*.png")); assert len(P)==1,P
im=Image.open(P[0]).convert("RGB"); w,h=im.size; assert 0<=w-W<=8 and 0<=h-H<=8,(w,h); im=im.crop((0,0,W,H))
for b in ((0,H-1,W,H),(W-1,0,W,H)):
    if max(e[1] for e in im.crop(b).getextrema())<8: print("FLAG black edge",b)
n=os.path.join(D,"%s_%dx%d"%(k,W,H)); im.save(n+".png")
for q in range(97,84,-1):
    im.save(n+".jpg",quality=q,subsampling=0,optimize=True)
    if os.path.getsize(n+".jpg")<6.9e6: break
else: print("FLAG still over 6.9 MB")
r=os.path.join(O,"f_%s.run.txt"%k)
if os.path.isfile(r): shutil.copy2(r,D)
for f in (n+".png",n+".jpg"): print(os.path.basename(f),"%.2f MB"%(os.path.getsize(f)/1e6),hashlib.sha256(open(f,"rb").read()).hexdigest())
print("JPEG quality",q)