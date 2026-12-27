# N4 version 3: cut end of the low wall and a railing post out, dark gaps in the bank by the road closed (picture only)
from PIL import Image,ImageDraw; import numpy as np,cv2,shutil,os
for f in 'ab':
    p='out/N4_%s.png'%f; A=Image.open(p).convert('RGBA'); W,H=A.size; k=W/2000; D=ImageDraw.Draw(A)
    q=lambda P,x0,y0,s,ox=0,oy=0:[((x0+(x-ox)/s)*k,(y0+(y-oy)/s)*k) for x,y in P]
    D.polygon(q([(244,194),(256,168),(298,168),(298,216),(276,214),(264,204)],1380,60,3),fill=(0,0,0,0)); D.polygon(q([(998,26),(1016,26),(1012,61),(1002,66)],1740,330,3,750),fill=(0,0,0,0))
    a=np.array(A); x0,x1,y0,y1=[int(v*k) for v in(240,275,672,760)]; r=a[y0:y1,x0:x1]; m=(r[...,:3].max(2)<70).astype(np.uint8)*255; m=cv2.dilate(m,np.ones((3,3),np.uint8),iterations=max(1,round(k))); print(f,'gap px',int((m>0).sum())); r[...,:3]=cv2.inpaint(r[...,:3].copy(),m,5,cv2.INPAINT_TELEA); a[y0:y1,x0:x1]=r; Image.fromarray(a).save(p)
