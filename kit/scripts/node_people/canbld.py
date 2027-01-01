# canopies v10 (roofs of build_input_v09, supports of build_input_v10) as meshes, model coordinates -> can10.pkl : [(kind,layer,material,V,F)]
import json,pickle,numpy as np,trimesh,shapely
from shapely.geometry import Polygon
B='/mnt/project-files/archicad_rebuild_2026-12-25/canopies/'; O=np.array((30300,31800,0.)); G={}
def put(k,l,m,V,F): G.setdefault((k,l,m),[]).append((np.asarray(V,float)-O,np.asarray(F)))
def prism(P,d):     # polygon P (n,3) in one plane, pushed by vector d
    P=np.asarray(P,float); n=len(P); nr=np.cross(P-P[0],np.roll(P,-1,0)-P[0]).sum(0); nr/=np.linalg.norm(nr); a=P[1]-P[0]; a/=np.linalg.norm(a); b=np.cross(nr,a); Q=np.c_[(P-P[0])@a,(P-P[0])@b]
    t=[]; key={tuple(np.round(q,5)):i for i,q in enumerate(Q)}
    for h in shapely.constrained_delaunay_triangles(Polygon(Q)).geoms: t.append([key[tuple(np.round(w,5))] for w in list(h.exterior.coords)[:3]])
    F=[]
    for q in t:
        u,v=Q[q[1]]-Q[q[0]],Q[q[2]]-Q[q[0]]; q=q if u[0]*v[1]-u[1]*v[0]>0 else q[::-1]; F.append(q if d@nr<0 else q[::-1]); F.append([i+n for i in (q[::-1] if d@nr<0 else q)])
    for i in range(n): j=(i+1)%n; s=[[i,j,j+n],[i,j+n,i+n]]; F+=s if d@nr>0 else [r[::-1] for r in s]
    return np.r_[P,P+d],F
def bar(a,b,w,h,down=True):     # rectangular bar, a-b = top axis
    a,b=np.array(a,float),np.array(b,float); x=b-a; L=np.linalg.norm(x); x/=L; y=np.cross((0,0,1),x); y/=np.linalg.norm(y); z=np.cross(x,y); off=(-h,0) if down else (-h/2,h/2)
    V=[p+s*y*w/2+q*z for p in(a,b) for s,q in((-1,off[0]),(1,off[0]),(1,off[1]),(-1,off[1]))]; return V,[[0,2,1],[0,3,2],[4,5,6],[4,6,7],[0,1,5],[0,5,4],[1,2,6],[1,6,5],[2,3,7],[2,7,6],[3,0,4],[3,4,7]]
K,L='BGA Canopy ','Bergama '
for c in json.load(open(B+'build_input_v09/canopy_roofs.json'))['canopies']:
    N=np.array(c['nodes'])
    for p in c['panels']: put('ROOF',K+'roof skins',L+('shading facet white' if p['type']=='solid' else 'roof glass'),*prism(N[p['nodes']],np.array((0,0,-.06 if p['type']=='solid' else -.02))))
    for a,b in c['beams']: put('BEAM',K+'beams',L+'shading frame grey',*bar(a,b,.10,.20))
    for a,b in c['slats']: put('BEAM',K+'slats',L+'timber deck',*bar(a,b,.05,.15))
    for r in c['drain_runs']:
        for a,b in zip(r,r[1:]):
            if np.hypot(a[0]-b[0],a[1]-b[1])>.01: put('BEAM',K+'drains',L+'shading frame grey',*bar(a,b,.10,.10))
M=dict(steel='Paint - Light Gray',timber='Wood - Pine Grained Horizontal',concrete='Concrete - 02')
for s in json.load(open(B+'build_input_v10/support_pieces.json')).values():
    for p in s:
        if p['k']=='plate':
            P=np.array(p['pts']); nr=np.cross(P-P[0],np.roll(P,-1,0)-P[0]).sum(0); nr/=np.linalg.norm(nr); V,F=prism(P-nr*p['th']/2,nr*p['th'])
        elif p['sec']=='circle':
            a,b=np.array(p['a']),np.array(p['b']); q=np.linspace(0,2*np.pi,24,endpoint=False); e=np.c_[np.cos(q),np.sin(q),0*q]/2; V=np.r_[a+e*p['w'][0],b+e*p['w'][2],[a],[b]]; F=[f for i in range(24) for j in [(i+1)%24] for f in([i,j,24+j],[i,24+j,24+i],[j,i,48],[24+i,24+j,49])]
        else: V,F=bar(p['a'],p['b'],p['w'][0],p['w'][1],False)
        put('COLUMN',K+'supports',M[p['m']],V,F)
out=[]
for (k,l,m),q in G.items(): o=np.cumsum([0]+[len(v) for v,_ in q]); out.append((k,l,m,np.concatenate([v for v,_ in q]),np.concatenate([f+a for (_,f),a in zip(q,o)]))); print(k,l,m,len(q),out[-1][3].min(0).round(1),out[-1][3].max(0).round(1))
pickle.dump(out,open('can10.pkl','wb'),4)
