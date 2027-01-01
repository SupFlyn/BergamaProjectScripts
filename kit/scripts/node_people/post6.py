# N6 version 2: bare earth at the end of the planted bank covered with the bank's own planting (picture only)
from PIL import Image,ImageDraw,ImageFilter; import numpy as np
POLY=[(1174,814),(1219,779),(1244,800),(1241,806),(1203,821),(1190,820)]; DX,DY=55,-27.5
for f in 'ab':
    p='out/N6_%s.png'%f; A=Image.open(p).convert('RGBA'); a=np.array(A); K=a.shape[1]/2000
    M=Image.new('L',A.size,0); ImageDraw.Draw(M).polygon([(x*K,y*K) for x,y in POLY],fill=255); m=np.array(M)>0
    c=a[...,:3].astype(int); y0,y1,x0,x1=[f(m.nonzero()[i]) for i in(0,1) for f in(np.min,np.max)]
    s=(slice(y0,y1+1),slice(x0,x1+1)); q=c[s]; b=m[s]&(q[...,0]>q[...,2]+18)&(q[...,0]>q[...,1]+8)
    b=np.array(Image.fromarray((b*255).astype('uint8')).filter(ImageFilter.MaxFilter(2*round(K)+3)).filter(ImageFilter.GaussianBlur(K*.5)))/255.*m[s]
    dx,dy=round(DX*K),round(DY*K); src=a[y0+dy:y1+1+dy,x0+dx:x1+1+dx,:3]
    a[s][...,:3]=(q*(1-b[...,None])+src*b[...,None]).astype('uint8'); Image.fromarray(a).save(p); print(f,int((b>.5).sum()))
