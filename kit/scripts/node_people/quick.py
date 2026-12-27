import json,sys,numpy as np,cv2
from PIL import Image
N,bg,out,s,W0=sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4]),float(sys.argv[5]); a=Image.open(bg).convert('RGBA'); a=a.resize((a.width*s,a.height*s)); b=Image.new('RGBA',a.size,'white'); b.alpha_composite(a); im=np.array(b.convert('RGB')); k=im.shape[1]/W0; H,W=im.shape[:2]
for q in json.load(open('ppl_%s.json'%N)):
    R=[np.round((np.array(c)*(1,-1)*k+(W/2,H/2))*8).astype(np.int32) for c in q['r']]; cv2.fillPoly(im,R,(255,255,255),cv2.LINE_AA,3); cv2.polylines(im,R,True,(70,70,60),1,cv2.LINE_AA,3)
Image.fromarray(im).save(out,quality=90)
