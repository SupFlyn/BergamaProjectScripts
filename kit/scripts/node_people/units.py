import json,numpy as np,math
P=json.load(open('/mnt/project-files/final_review_2026-12-23/masterplan/legend_FINAL_montserrat/tools/places_v10.json'))
# similarity unit->survey from places known in the model
def loc(x,y,c=(29747.1,32631.3),a=-140): a=math.radians(a); return (c[0]+x*math.cos(a)-y*math.sin(a), c[1]+x*math.sin(a)+y*math.cos(a))
K=[((1333.7,769.4),(29890,32252)),((1722.5,713.3),(30036,32118)),((3682.7,857.1),(30557,31411)),((608.2,510.2),loc(9,64)),]
A=[];b=[]
for (u,v),(x,y) in K: A+=[[u,v,1,0],[-v,u,0,1]]; b+=[x,y]
s,r,*_=np.linalg.lstsq(np.array(A,float),np.array(b),rcond=None); print(s,r, math.hypot(s[0],s[1]))
A2=[];b2=[]
for (u,v),(x,y) in K: A2+=[[u,-v,1,0],[-(-v),u,0,1]]; b2+=[x,y]
s2,r2,*_=np.linalg.lstsq(np.array([[u,v,1,0] if i%2==0 else [-v,u,0,1] for (u,v,*_) in [(q[0][0],q[0][1]) for q in K] for i in(0,1)],float),np.array(b),rcond=None)
def best(sgn):
    A=[];b=[]
    for (u,v),(x,y) in K: v=sgn*v; A+=[[u,-v,1,0],[v,u,0,1]]; b+=[x,y]
    return np.linalg.lstsq(np.array(A,float),np.array(b),rcond=None)
for sg in(1,-1):
    s,r,*_=best(sg); print(sg,s,r,math.hypot(s[0],s[1]))
    if r[0]<4000 or sg==-1: f=lambda u,v:(s[0]*u-s[1]*sg*v+s[2],s[1]*u+s[0]*sg*v+s[3])
for n,z,t,u,v,*_ in P: print(n,z,t,*[round(q) for q in f(u,v)])
json.dump({str(q[0]):f(q[3],q[4]) for q in P},open('places_survey.json','w'))
