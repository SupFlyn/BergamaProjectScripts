# N5: timber seat turned 180 degrees as on the masterplan, lawn closed behind it; writes B/N5/site.glb + scene.json (originals in old5b)
import trimesh,numpy as np,json,shapely
from shapely.geometry import Polygon,LineString,Point; from shapely.ops import unary_union,split
g=trimesh.load('old5b/site.glb',process=False); S=json.load(open('old5b/scene.json')); DX,DY=0.0,-1.5
I={}
def get(k):
    for n in g.graph.nodes_geometry:
        M,q=g.graph[n]
        if q==k: assert np.allclose(M,np.eye(4)); return g.geometry[k]
P=lambda V:np.c_[V[:,0],-V[:,2],V[:,1]]; Q=lambda V:np.c_[V[:,0],V[:,2],-V[:,1]]
box=lambda c:(c[:,0]>4.5)&(c[:,0]<13.2)&(c[:,1]>-27.5)&(c[:,1]<-6)
pol=lambda T:unary_union([Polygon(x[:,:2]).buffer(.003) for x in T if Polygon(x[:,:2]).area>1e-5]).buffer(0)
d=get('site__deck'); V=P(d.vertices); q=box(V[d.faces].mean(1)); idx=np.unique(d.faces[q]); O=V[idx]; old=pol(V[d.faces][q])
pl=lambda x,y:-.02433*x+.0282*y+55.2942
N=O.copy(); N[:,0]=2*9.135-O[:,0]+DX; N[:,1]=2*-16.68-O[:,1]+DY; N[:,2]=O[:,2]-pl(O[:,0],O[:,1])+pl(N[:,0],N[:,1])
V=V.copy(); V[idx]=N; d.vertices=Q(V); seat=pol(V[d.faces][q]); print('seat',[round(v,1) for v in seat.bounds],'z',N[:,2].min().round(2),N[:,2].max().round(2))
p=get('site__pavers'); W=P(p.vertices)[p.faces]; n=np.cross(W[:,1]-W[:,0],W[:,2]-W[:,0]); q=(abs(n[:,2])>1e-6)&(W[...,0].max(1)>-3)&(W[...,0].min(1)<16)&(W[...,1].max(1)>-34)&(W[...,1].min(1)<0); pav=pol(W[q])
L1=lambda y:4.7-.3*(y+8)
wedge=Polygon([(L1(-5),-5),(L1(-30),-30),(20,-30),(20,-5)]); area=pav.intersection(wedge).union(old.intersection(wedge)).buffer(.12).buffer(-.12)
# close both ends of the seat against path edge and promenade edge
b=np.array(seat.exterior.coords); r=b[np.argmin(b[:,0]-.3*0+ -.6*b[:,1])]; l=b[np.argmax(b[:,0]*.35-b[:,1])]
bar=unary_union([seat.buffer(.03),LineString([r,(L1(r[1])-.6,r[1]+.15)]).buffer(.03),LineString([l,(l[0]+1.6,l[1]-1.0)]).buffer(.03)])
R=[a for a in getattr(area.difference(bar),'geoms',[area.difference(bar)]) if a.area>.05]
lawn=[a for a in R if a.distance(Point(6.5,-7))<.8 or a.distance(Point(12.6,-22))<.8]
for a in R: print(round(a.area,1),[round(v,1) for v in a.bounds],a in lawn)
patch=unary_union(lawn); patch=patch.buffer(-.02)
json.dump(dict(patch=shapely.to_geojson(patch),seat=shapely.to_geojson(seat),r=list(r),l=list(l)),open('seat5.json','w'))
# lawn surface on the paving
tri=[]; D=.4
for x in np.arange(patch.bounds[0],patch.bounds[2],D):
    for y in np.arange(patch.bounds[1],patch.bounds[3],D):
        c=patch.intersection(shapely.box(x,y,x+D,y+D))
        for a in getattr(c,'geoms',[c]):
            if a.geom_type=='Polygon' and a.area>1e-4: a=shapely.segmentize(a,1); tri+=[np.array(t.exterior.coords)[:3] for t in shapely.constrained_delaunay_triangles(a).geoms]
T=np.array(tri); z=pl(T[...,0],T[...,1])+.10; T=np.dstack([T[...,:2],z]); f=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])[:,2]<0; T[f]=T[f][:,::-1]
def add(k,T): m=get(k); n=len(m.vertices); A=np.vstack([m.vertices,Q(T.reshape(-1,3))]); B=np.vstack([m.faces,np.arange(len(T)*3).reshape(-1,3)+n]); m2=trimesh.Trimesh(A,B,process=False); m2.visual=m.visual if type(m.visual).__name__=='ColorVisuals' and False else trimesh.visual.TextureVisuals(material=getattr(m.visual,'material',None)); g.geometry[k]=m2
add('site__lawn',T)
# kerb and wall along the former lawn edge out where lawn is now on both sides
inner=patch.buffer(.35)
for k in('site__kerb','site__wall'):
    m=get(k); C=P(m.vertices)[m.faces].mean(1); q=np.array([box(C[i:i+1]+0)[0] or (abs(C[i,0]-9)<6 and abs(C[i,1]+16)<11) for i in range(len(C))]); q[q]=[inner.contains(Point(c[:2])) and c[0]<13.4 for c in C[q]]; q|=(k=='site__wall')&(C[:,0]>6)&(C[:,0]<9.5)&(C[:,1]>-10)&(C[:,1]<-5.5); q|=(k=='site__kerb')&(C[:,0]>12)&(C[:,0]<13.75)&(C[:,1]>-22.2)&(C[:,1]<-20.5); print(k,'out',int(q.sum())); m.update_faces(~q)
# new kerb: lawn against the promenade and against the path
edge=[np.array(a.exterior.coords) for a in patch.geoms]; ln=unary_union([LineString(a) for a in edge]); old_=patch.buffer(0)
e1=ln.intersection(shapely.box(12.3,-28,16,-20.8)).difference(seat.buffer(.12)).difference(shapely.box(12.3,-21.9,13.55,-20)); e2=ln.intersection(LineString([(L1(-4),-4),(L1(-10),-10)]).buffer(.12)); st=unary_union([e1,e2]).buffer(.07,cap_style='flat'); T2=[]
for a in getattr(st,'geoms',[st]): T2+=[np.array(t.exterior.coords)[:3] for t in shapely.constrained_delaunay_triangles(a).geoms]
T2=np.array(T2); T2=np.dstack([T2[...,:2],pl(T2[...,0],T2[...,1])+.16]); f=np.cross(T2[:,1]-T2[:,0],T2[:,2]-T2[:,0])[:,2]<0; T2[f]=T2[f][:,::-1]; add('site__kerb',T2); print('kerb m',round(st.area/.14,1))
# grass: copy from the lawn next to it
pt=S['plants']; src=[e for e in pt if 9<e[1]<16 and -3<e[2]<17 and e[0].startswith('kit_') and e[0] not in('kit_reed',)]; sp=shapely.prepare(patch); s2=seat.buffer(.12)
pt=[e for e in pt if not(4<e[1]<14 and -29<e[2]<-6 and s2.contains(Point(e[1],e[2])))]; k0=len(pt); in_=patch.buffer(-.08)
for e in src:
    for ox,oy in((-2,-24),(-1,-22)):
        x,y=e[1]+ox,e[2]+oy
        if in_.contains(Point(x,y)): e2=list(e); e2[1:4]=[x,y,pl(x,y)+.10]; pt.append(e2); break
S['plants']=pt; json.dump(S,open('B/N5/scene.json','w')); g.export('B/N5/site.glb'); print('grass',len(pt)-k0,'tri',len(T))
