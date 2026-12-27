# IFC objects of the site export -> list of elements (same form as the shapes export), all furnishing objects
import re,pickle,json,collections,numpy as np
txt=open('site_rebuild7_objects.ifc',encoding='utf-8',errors='replace').read()
I={int(m[1]):(m[2],m[3]) for m in re.finditer(r'^#(\d+)\s*=\s*(\w+)\((.*)\);\s*$',txt,re.M)}
prop=pickle.load(open('prop.pkl','rb')); N={p['g'].upper():p for p in prop['plants'] if p['origin']}
rx=re.compile(r'#(\d+)'); refs=lambda s:[int(x) for x in rx.findall(s)]; num=lambda s:[float(x) for x in re.findall(r'-?\d+\.?\d*(?:E[-+]?\d+)?',s)]
def ax(i):
    parts=re.findall(r'#\d+|\$',I[i][1]); p=np.array(num(I[int(parts[0][1:])][1])); z=np.array(num(I[int(parts[1][1:])][1])) if len(parts)>1 and parts[1]!='$' else np.array((0,0,1.)); x=np.array(num(I[int(parts[2][1:])][1])) if len(parts)>2 and parts[2]!='$' else np.array((1.,0,0))
    T=np.eye(4); z=z/np.linalg.norm(z); x=x-z*(x@z); x/=np.linalg.norm(x); T[:3,0],T[:3,1],T[:3,2],T[:3,3]=x,np.cross(z,x),z,p; return T
PC={}
def place(i):
    if i not in PC:
        q=re.findall(r'#\d+|\$',I[i][1]); PC[i]=(place(int(q[0][1:])) if q[0]!='$' else np.eye(4))@ax(int(q[1][1:]))
    return PC[i]
STY={}
for i,(t,s) in I.items():
    if t=='IFCSTYLEDITEM':
        r=refs(s)
        for a in refs(I[r[1]][1]) if I[r[1]][0]!='IFCSURFACESTYLE' else [r[1]]:
            STY[r[0]]=re.search(r"'([^']*)'",I[a][1])[1] if I[a][0]=='IFCSURFACESTYLE' else None
SH={}
def shell(i):
    if i in SH: return SH[i]
    Vx,P={},[]
    def idx(j):
        if j not in Vx: Vx[j]=(len(Vx),num(I[j][1])[:3])
        return Vx[j][0]
    for f in refs(I[i][1]):
        ring,holes=None,[]
        for bd in refs(I[f][1]):
            L=[idx(j) for j in refs(I[refs(I[bd][1])[0]][1])]
            if I[bd][0]=='IFCFACEOUTERBOUND' or ring is None: ring=L
            else: holes.append(L)
        P.append((ring,holes))
    SH[i]=(np.array([p for _,p in Vx.values()]),P); return SH[i]
def items(i,T,sty,out):
    t,s=I[i]; sty=STY.get(i,sty)
    if t=='IFCPRODUCTDEFINITIONSHAPE':
        for q in refs(s): items(q,T,sty,out)
    elif t=='IFCSHAPEREPRESENTATION':
        if "'Body'" in s:
            for q in refs(s)[1:]: items(q,T,sty,out)
    elif t=='IFCMAPPEDITEM':
        a,b=refs(s)[:2]; m=refs(I[a][1]); op=re.findall(r'#\d+|\$|[-\d.E+]+',I[b][1]); v=[np.array(num(I[int(x[1:])][1])) if x.startswith('#') else x for x in op]; U=np.eye(4)
        x_=v[0] if not isinstance(v[0],str) else np.array((1.,0,0)); y_=v[1] if not isinstance(v[1],str) else np.array((0,1.,0)); z_=v[4] if len(v)>4 and not isinstance(v[4],str) else np.cross(x_,y_); k=float(v[3]) if isinstance(v[3],str) and v[3]!='$' else 1.
        U[:3,0],U[:3,1],U[:3,2],U[:3,3]=x_*k,y_*k,z_*k,v[2]; items(m[1],T@U@np.linalg.inv(ax(m[0])),sty,out)
    elif t in('IFCFACETEDBREP','IFCSHELLBASEDSURFACEMODEL'):
        for q in refs(s): items(q,T,sty,out)
    elif t in('IFCCLOSEDSHELL','IFCOPENSHELL'):
        V,P=shell(i)
        if len(V): out.append(((np.c_[V,np.ones(len(V))]@T.T)[:,:3]/1000,P,sty))
el=[]; bad=collections.Counter(); have=set()
for i,(t,s) in I.items():
    if t not in('IFCFURNISHINGELEMENT','IFCBUILDINGELEMENTPROXY','IFCRAILING','IFCFURNITURE','IFCWINDOW','IFCDOOR'): continue
    k=re.findall(r"'([^']*)'",s)[-1].upper()
    if k not in N: bad[t]+=1; continue
    r=refs(s); out=[]; items(next(q for q in r if I[q][0]=='IFCPRODUCTDEFINITIONSHAPE'),place(next(q for q in r if I[q][0]=='IFCLOCALPLACEMENT')),None,out)
    if not out: bad['empty '+N[k]['lib']]+=1; continue
    V=np.concatenate([o[0] for o in out]); el.append(dict(g=k,type='Object',layer=N[k]['layer'],id=N[k].get('id') or '',lib=N[k]['lib'],box=[*V.min(0),*V.max(0)],raw=out)); have.add(k)
print(len(el),dict(bad)); print(collections.Counter(e['lib'] for e in el)); print(collections.Counter(o[2] for e in el for o in e['raw']).most_common(60))
print('missing',collections.Counter(p['lib'] for k,p in N.items() if k not in have))
e=el[0]; print(e['lib'],e['box'],N[e['g']]['origin'])
pickle.dump(el,open('objs.pkl','wb'),4)
