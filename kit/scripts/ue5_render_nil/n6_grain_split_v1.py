# -*- coding: utf-8 -*-
"""Bergama N6: faces of rails (BEAM), timber door and window frames that run level go into own mesh groups GRAIN-<group>, so that the wood grain can follow the piece.  v1, 25 Dec 2026
No point is moved, no triangle added or lost: only the index lists are split.  Reads and writes cached/bergama_ue5/ifc/n6v122.glb (the untouched file: n6v122_as_delivered.glb beside it)."""
import json,struct,os,shutil,numpy as np
I=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), *(("Assets",) if os.path.isdir(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Assets", "cached", "bergama_ue5")) else ()), "cached", "bergama_ue5","ifc"); F=os.path.join(I,"n6v122.glb"); O=os.path.join(I,"n6v122_as_delivered.glb")
if not os.path.isfile(O): shutil.copy2(F,O)
B=open(O,"rb").read(); n=struct.unpack("<I",B[12:16])[0]; g=json.loads(B[20:20+n]); p=20+n; m_=struct.unpack("<I",B[p:p+4])[0]; b=bytearray(B[p+8:p+8+m_])
def arr(i):
    a=g["accessors"][i]; v=g["bufferViews"][a["bufferView"]]; o=v.get("byteOffset",0)+a.get("byteOffset",0); k={"SCALAR":1,"VEC3":3}[a["type"]]; t={5125:"<u4",5126:"<f4",5123:"<u2"}[a["componentType"]]
    assert "byteStride" not in v or v["byteStride"]==12; return np.frombuffer(bytes(b[o:o+a["count"]*k*int(t[-1])]),t).reshape(-1,k)
def add(ix):
    while len(b)%4: b.append(0)
    o=len(b); d=ix.astype("<u4").tobytes(); b.extend(d); g["bufferViews"].append({"buffer":0,"byteOffset":o,"byteLength":len(d),"target":34963}); g["accessors"].append({"bufferView":len(g["bufferViews"])-1,"componentType":5125,"count":int(ix.size),"type":"SCALAR"}); return len(g["accessors"])-1
for k in range(len(g["meshes"])):
    m=g["meshes"][k]; c=m["name"].split("__")
    if c[0] not in ("BEAM","DOOR","WINDOW") or "Wood" not in c[1]: continue
    q=m["primitives"][0]; assert len(m["primitives"])==1; V=arr(q["attributes"]["POSITION"]); ix=arr(q["indices"]).reshape(-1,3); T=V[ix].astype(float)      # glTF: x, up, -y
    e=T.max(1)-T.min(1); N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); N/=np.maximum(np.linalg.norm(N,axis=1),1e-12)[:,None]; flat=abs(N[:,1])>.7; hor=np.hypot(e[:,0],e[:,2])
    turn=np.where(flat,e[:,0]>e[:,2],hor>e[:,1])&(e.max(1)>.25)
    q["indices"]=add(ix[~turn]) if (~turn).any() else q["indices"]
    g["meshes"].append({"name":"GRAIN-"+m["name"],"primitives":[dict(q,indices=add(ix[turn]))]}); g["nodes"].append({"name":"GRAIN-"+m["name"],"mesh":len(g["meshes"])-1}); g["scenes"][0]["nodes"].append(len(g["nodes"])-1)
    print(m["name"],"faces",len(ix),"turned",int(turn.sum()),"left",int((~turn).sum())); assert (~turn).any() and turn.any()
while len(b)%4: b.append(0)
g["buffers"][0]["byteLength"]=len(b); s=json.dumps(g,separators=(",",":")).encode(); s+=b" "*(-len(s)%4)
open(F,"wb").write(b"glTF"+struct.pack("<II",2,28+len(s)+len(b))+struct.pack("<I",len(s))+b"JSON"+s+struct.pack("<I",len(b))+b"BIN\x00"+bytes(b)); print("written",os.path.getsize(F))