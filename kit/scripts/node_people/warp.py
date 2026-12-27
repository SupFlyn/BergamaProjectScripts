# masterplan crop turned onto the local top view of a node block (10 px = 1 m) with grid
import sys,math,numpy as np,cv2
from PIL import Image
sys.path.insert(0,'.'); 
WIN=dict(N2=(29872,32293,-145),N3=(30008,32198,-160),N4=(30218.03,31917.78,-155),N5=(30505.8,31417.3,-140),N6=(30960,31158,-125))
LB=dict(N2=((1143.9,754.1,542,415),(1333.7,769.4,947,447),1495),N3=((1436.7,608.2,457,418),(1722.5,713.3,1090,650),1551),N4=((2208.2,657.1,209,307),(2951,753.1,1260,443),1612),N5=((3327.6,977.5,335,488),(4058.2,883.7,1189,378),1402),N6=((4425.5,720.4,303,378),(6163.3,601,1670,284),1806))
n=sys.argv[1]; im=np.array(Image.open('/mnt/project-files/final_review_2026-12-23/masterplan/legend_FINAL_montserrat/masterplan_legend_%s.jpg'%n).convert('RGB'))
a,b,W=LB[n]; k=im.shape[1]/W; s=math.hypot(b[2]-a[2],b[3]-a[3])/math.hypot(b[0]-a[0],b[1]-a[1]); mu,mv=(a[0]+b[0])/2,(a[1]+b[1])/2; mp,mq=(a[2]+b[2])/2,(a[3]+b[3])/2
cx,cy,an=WIN[n]; an=math.radians(an); X,Y=np.meshgrid(np.arange(-94,94,.1),np.arange(-47,47,.1))     # X along (y), Y towards water (x)
E=cx+Y*math.cos(an)-X*math.sin(an); N_=cy+Y*math.sin(an)+X*math.cos(an)
M=np.linalg.inv(np.array([[.294267,-.34952],[-.34952,-.294267]])); dE,dN=E-29777.8778,N_-32932.2147; U=M[0,0]*dE+M[0,1]*dN; V=M[1,0]*dE+M[1,1]*dN
px=((U-mu)*s+mp)*k; py=((V-mv)*s+mq)*k; o=cv2.remap(im,px.astype(np.float32),py.astype(np.float32),cv2.INTER_LINEAR,borderValue=(255,255,255)); Image.fromarray(o).save('top_mp%s.png'%n)
