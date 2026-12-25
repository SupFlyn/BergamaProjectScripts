"""Bergama: do the seated figures sit on a seat of the file?  v1, 25 Dec 2026.  Measures the real meshes; changes nothing.
hip = origin of the figure (hips over the origin); seat = highest furniture surface 0.25 - 0.62 m above the floor under the hip; cut = how deep body points lie inside a table top (between its underside and its top)"""
import json,sys,math,os,re,numpy as np
R="C:/Users/Nil/Downloads/Bergama/"; sys.path.insert(0,R+"Project Files/scripts")
import bergama_ue5_library_shelves_v1 as L
I=R+"cached/bergama_ue5/ifc/"; P=R+"cached/bergama_ue5/people/"
USED={"hub":("I6n","I4n"),"begum_paved":("I1",),"n6v122":("I8","I8b","I10")}
SEAT=re.compile("Chair|Stool|Armchair|Sofa|Ottoman|Bench|Bean")
body={}
def fig(i):
    if i not in body:
        g,b=L.read(P+i+"/"+i+".glb"); V=np.concatenate([L.arr(g,b,q["attributes"]["POSITION"]) for m in g["meshes"] for q in m["primitives"]]).astype(float)
        body[i]=np.c_[V[:,2],V[:,0],V[:,1]]      # forward, side, up
    return body[i]
for key in ("hub","begum_paved","n6v122"):
    J=json.load(open(I+key+".rooms.json",encoding="utf-8")); D=json.load(open(I+key+"_people.json",encoding="utf-8"))["views"]
    g,b=L.read(I+key+".glb"); T=[];N=[]
    for m in g["meshes"]:
        if m["name"].startswith("FURN"):
            for q in m["primitives"]:
                t=L.arr(g,b,q["attributes"]["POSITION"])[L.arr(g,b,q["indices"]).reshape(-1,3)].astype(float)[:,:,[0,2,1]]*[1,-1,1]; T.append(t); N+= [m["name"].split("__")[0]]*len(t)
    T=np.concatenate(T); N=np.array(N); lo,hi=T.min(1),T.max(1)
    def surf(x,y,z0,z1):
        k=np.where((lo[:,0]<=x)&(hi[:,0]>=x)&(lo[:,1]<=y)&(hi[:,1]>=y)&(hi[:,2]>=z0)&(lo[:,2]<=z1))[0]; best=(None,"")
        for i in k:
            a,c,d=T[i]; e=(c[0]-a[0])*(d[1]-a[1])-(d[0]-a[0])*(c[1]-a[1])
            if abs(e)<1e-9: continue
            u=((x-a[0])*(d[1]-a[1])-(d[0]-a[0])*(y-a[1]))/e; v=((c[0]-a[0])*(y-a[1])-(x-a[0])*(c[1]-a[1]))/e
            if u>=-1e-6 and v>=-1e-6 and u+v<=1+1e-6:
                z=a[2]+u*(c[2]-a[2])+v*(d[2]-a[2])
                if z0<=z<=z1 and (best[0] is None or z>best[0]): best=(z,N[i])
        return best
    F=J["furniture"]
    for v in USED[key]+tuple(q for q in D if q not in USED[key] and q[0] in "IGC"):
        for q in D[v]:
            if not re.search("table|chair|seated",q["id"]): continue
            B=fig(q["id"]); a=math.radians(q["face"]); f=np.array([math.cos(a),math.sin(a)]); s=np.array([-f[1],f[0]]); fl=0.0 if q["z"]<2 else 3.5
            W=np.c_[q["x"]+B[:,0]*f[0]+B[:,1]*s[0],q["y"]+B[:,0]*f[1]+B[:,1]*s[1],q["z"]+B[:,2]]
            sz,sn=surf(q["x"],q["y"],fl+.25,fl+.85)
            C=[x for x in F if SEAT.search(x["lib"]) and "Table" not in x["lib"] and abs(x["z"]-fl)<.3]; n=min(C,key=lambda x:math.hypot(x["at"][0]-q["x"],x["at"][1]-q["y"])); d=math.hypot(n["at"][0]-q["x"],n["at"][1]-q["y"])
            seatw=[p for p in C if p is n]
            k=(abs(B[:,0])<.10)&(abs(B[:,1])<.10); butt=W[k,2].min() if k.any() else 9
            cu=q.get("cushion"); cd=math.hypot(cu[0]-q["x"],cu[1]-q["y"]) if cu else None
            top=(sz or 9)+(cu[3] if cu and cd<.12 else 0)
            cut=0;tor=0;tn="-"
            for t in F:
                if "Table" not in t["lib"] or "Coffee" in t["lib"] or abs(t["z"]-fl)>.3 or math.hypot(t["at"][0]-q["x"],t["at"][1]-q["y"])>2.2: continue
                zt=surf(t["at"][0]+.05,t["at"][1]+.04,fl+.6,fl+.95)[0]
                if zt is None: continue
                k=(W[:,2]>zt-.035)&(W[:,2]<zt-.004); w=W[k]; 
                if not len(w): continue
                r=w[:,:2]-t["at"]
                if "Round" in t["lib"]: dep=t["size"][0]/2-np.hypot(r[:,0],r[:,1])
                else:
                    h=math.radians(t["turn"]); X=abs(r[:,0]*math.cos(h)+r[:,1]*math.sin(h)); Y=abs(-r[:,0]*math.sin(h)+r[:,1]*math.cos(h)); dep=np.minimum(t["size"][0]/2-X,t["size"][1]/2-Y)
                if dep.max()>cut: cut=dep.max(); tn=t["lib"]
                bk=B[k]; kk=(abs(bk[:,1])<.14)&(bk[:,0]<.28)
                if kk.any(): tor=max(tor,dep[kk].max())
            bad=[]
            if sz is None: bad.append("no seat under the hip")
            if d>.10: bad.append("%.2f m from seat centre"%d)
            if cu and cd>.12: bad.append("cushion %.2f m away"%cd)
            if sz and not -.05<butt-top<.03: bad.append("body %+.0f mm over seat"%((butt-top)*1000))
            if tor>.01: bad.append("trunk %.0f mm in table"%(tor*1000))
            print(key,v,"USED" if v in USED[key] else "old ",q["id"],"| %s %.3f m |"%(n["lib"],d),"seat %s (%s) body %+.0f mm | arms/hands in top %.0f mm, trunk %.0f mm %s |"%(None if sz is None else round(sz-fl,3),sn[5:20],(butt-top)*1000,max(cut,0)*1000,tor*1000,tn),"; ".join(bad) or "ok")