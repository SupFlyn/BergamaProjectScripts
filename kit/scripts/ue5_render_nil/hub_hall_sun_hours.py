# which real hour lets the sun reach the floor/tables of the hub hall: hub building, site surfaces, site trees as ellipsoids
import json,sys,math,datetime,numpy as np
sys.path.insert(0,"C:/Users/Nil/Downloads/Bergama/Project Files/scripts")
import bergama_ue5_library_shelves_v1 as L
I="C:/Users/Nil/Downloads/Bergama/cached/bergama_ue5/ifc/"
LAT,LON,TZ,ROT=39.11952,27.18381,3.0,math.radians(310.094)
def sun(d,h):
    n=d.timetuple().tm_yday; g=2*math.pi/365*(n-1+(h-TZ-12)/24)
    eq=229.18*(0.000075+0.001868*math.cos(g)-0.032077*math.sin(g)-0.014615*math.cos(2*g)-0.040849*math.sin(2*g))
    dec=0.006918-0.399912*math.cos(g)+0.070257*math.sin(g)-0.006758*math.cos(2*g)+0.000907*math.sin(2*g)-0.002697*math.cos(3*g)+0.00148*math.sin(3*g)
    ha=math.radians((h*60+eq+4*LON-60*TZ)/4-180); la=math.radians(LAT)
    e=-math.cos(dec)*math.sin(ha); nn=math.sin(dec)*math.cos(la)-math.cos(dec)*math.cos(ha)*math.sin(la); u=math.sin(dec)*math.sin(la)+math.cos(dec)*math.cos(ha)*math.cos(la)
    c,s=math.cos(ROT),math.sin(ROT); return np.array([e*c+nn*s,-e*s+nn*c,u])
def tris(f,skip):
    g,b=L.read(I+f); O=[]
    for m in g["meshes"]:
        if skip(m["name"]): continue
        for q in m["primitives"]:
            F=L.arr(g,b,q["indices"]).reshape(-1,3); O.append(L.arr(g,b,q["attributes"]["POSITION"])[F].astype(float)[:,:,[0,2,1]]*[1,-1,1])
    return np.concatenate(O)
B=tris("hub.glb",lambda n:"lass" in n or "FURN" in n or n.startswith("SITE"))
S=tris("hub_river7_site_clean.glb",lambda n:"lass" in n or "Water" in n)
S=S[(S[:,:,2].max(1)>1.0)]
T=[(q["at"][0],q["at"][1],q["z"],max(q["size"][0],q["size"][1])/2,q["size"][2]) for q in json.load(open(I+"hub_river7_site.json",encoding="utf-8"))["plants"] if "tree" in q["lib"].lower() or "pine" in q["lib"].lower()]
print("hub",len(B),"site",len(S),"trees",len(T))
def free(P,d,A,far=400):
    """P (n,3) points; True where the ray towards d is free of triangles A"""
    u=np.cross(d,[0,0,1.0]); u/=np.linalg.norm(u); v=np.cross(u,d); M=np.array([u,v,d])
    Q=A@M.T; p=P@M.T
    lo,hi=Q.min(1),Q.max(1); k=(hi[:,0]>=p[:,0].min())&(lo[:,0]<=p[:,0].max())&(hi[:,1]>=p[:,1].min())&(lo[:,1]<=p[:,1].max())&(hi[:,2]>p[:,2].min()); Q=Q[k]; lo,hi=lo[k],hi[k]
    a,b,c=Q[:,0],Q[:,1],Q[:,2]; D=(b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(c[:,0]-a[:,0])*(b[:,1]-a[:,1]); ok=np.ones(len(P),bool)
    for i,q in enumerate(p):
        j=(lo[:,0]<=q[0])&(hi[:,0]>=q[0])&(lo[:,1]<=q[1])&(hi[:,1]>=q[1])&(np.abs(D)>1e-9)
        if not j.any(): continue
        x,y=q[0]-a[j,0],q[1]-a[j,1]; e,f=(b[j]-a[j]),(c[j]-a[j]); w1=(x*f[:,1]-f[:,0]*y)/D[j]; w2=(e[:,0]*y-x*e[:,1])/D[j]
        z=a[j,2]+w1*e[:,2]+w2*f[:,2]; ok[i]=not ((w1>=0)&(w2>=0)&(w1+w2<=1)&(z>q[2]+0.02)&(z<q[2]+far)).any()
    return ok
def shade(P,d):
    n=np.zeros(len(P),int)
    for x,y,z,r,h in T:
        c=np.array([x,y,z+h*.6]); R=np.array([max(r,.3),max(r,.3),h*.42]); o=(P-c)/R; e=d/R; A=e@e; Bq=o@e; C=(o*o).sum(1)-1
        dd=Bq*Bq-A*C; n+=(dd>0)&(-Bq+np.sqrt(np.maximum(dd,0))>0)
    return n
P=np.array([(x,y,z) for x in np.arange(76.5,88.6,1.5) for y in np.arange(13.5,25.6,1.5) for z in (0.03,)])
R=[]
for mon in range(1,13):
    for day in (6,21):
        d=datetime.date(2026,mon,day)
        for h in np.arange(5.5,20.6,.25):
            s=sun(d,h); el=math.degrees(math.asin(s[2]))
            if el<4 or el>60: continue
            f=free(P,s,B)
            if f.sum()<2: continue
            f2=np.zeros(len(P),bool); f2[f]=free(P[f],s,S,900); t=np.where(f2,shade(P,s),9)
            R.append((int((t==0).sum()),int((t<=1).sum()),int(f2.sum()),int(f.sum()),d.isoformat(),round(h,2),round(el,1),round(math.degrees(math.atan2(s[0],s[1]))%360)))
print("points",len(P),"cases with sun through the openings",len(R)); print("no tree | <=1 tree | past site | past hub | date hour elev az(from own y)")
for r in sorted(R,reverse=True)[:25]: print(r)
print("most past the hub:"); 
for r in sorted(R,key=lambda r:-r[3])[:8]: print(r)