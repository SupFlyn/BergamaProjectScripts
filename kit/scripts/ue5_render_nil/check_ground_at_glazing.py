# check: ground height just outside the glazing at floor 0.00; usage: key building.glb
import json,sys,math,numpy as np
sys.path.insert(0,"C:/Users/Nil/Downloads/Bergama/Project Files/scripts")
import bergama_ue5_library_shelves_v1 as L
I="C:/Users/Nil/Downloads/Bergama/cached/bergama_ue5/ifc/"
import os
for site,bld in (("hub_river7","hub"),("begum_river7","begum_paved")):
    s=json.load(open(I+site+"_ground.json"));Z=np.array(s["z"]);K=np.array(s["k"]);rooms=json.load(open(I+bld+".rooms.json",encoding="utf-8"))["rooms"]
    def inside(x,y,p):
        h=False
        for (a,b),(c,d) in zip(p,p[1:]+p[:1]):
            if (b>y)!=(d>y) and x<(c-a)*(y-b)/(d-b)+a: h=not h
        return h
    R=[r["poly"] for r in rooms if abs(r.get("z",r.get("z0",0)))<0.6]
    g,b=L.read(I+bld+".glb"); S={}
    for m in g["meshes"]:
        if not ("lass" in m["name"] or "Cam -" in m["name"]) or "Mirror" in m["name"] or m["name"].split("_")[0] not in("DOOR","WINDOW","WALL","CURTAINWALL","OBJECT"): continue
        for q in m["primitives"]:
            F=L.arr(g,b,q["indices"]).reshape(-1,3); T=L.arr(g,b,q["attributes"]["POSITION"])[F].astype(float)[:,:,[0,2,1]]*[1,-1,1]
            n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); a=np.linalg.norm(n,axis=1); k=(a>1e-6)&(np.abs(n[:,2])<.2*a)&(T[:,:,2].min(1)<0.6)&(T[:,:,2].max(1)>1.0)
            for t,nn in zip(T[k],(n[k].T/a[k]).T):
                e=max(np.linalg.norm(t-np.roll(t,-1,0),axis=1)); 
                for u in np.linspace(0,1,max(2,int(e/.5)+1)):
                    for i in range(3):
                        p=t[i]*(1-u)+t[(i+1)%3]*u
                        for sg in(1,-1):
                            for d in(.5,1.0):
                                x,y=p[0]+sg*nn[0]*d,p[1]+sg*nn[1]*d
                                if any(inside(x,y,r) for r in R): continue
                                c,e2=int((x-s["x0"])/s["cell"]),int((y-s["y0"])/s["cell"]); S[(c,e2)]=(Z[c,e2],s["names"][K[c,e2]] if K[c,e2]>=0 else "none")
    P=[((c+.5)*s["cell"]+s["x0"],(e+.5)*s["cell"]+s["y0"],z,n) for (c,e),(z,n) in S.items()]
    low=[p for p in P if p[2]<-0.10]; print("==",site,"cells sampled",len(P),"lower than -0.10:",len(low),"rooms at floor 0:",len(R))
    G={}
    for x,y,z,n in low: G.setdefault((round(z*2)/2 if z<-1 else round(z,1),n),[]).append((x,y))
    for (z,n),v in sorted(G.items()): print("  about %.1f m %s: %d cells, x %.1f..%.1f y %.1f..%.1f"%(z,n,len(v),min(q[0] for q in v),max(q[0] for q in v),min(q[1] for q in v),max(q[1] for q in v)))