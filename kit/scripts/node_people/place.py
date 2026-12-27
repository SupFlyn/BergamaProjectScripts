# people of one node -> outlines on the picture of the block (metres right / up from the middle of the block); what stands before them is taken off
import sys,json,math,importlib,os; os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
import numpy as np,cv2,trimesh; import people as PP
N=sys.argv[1]; D='B/'+N; S=json.load(open(D+'/scene.json')); mid=np.array((0,0,S['camera']['mid_z'])); E=float(os.environ.get('ELEV','14'))
v=np.array(S['camera']['view_direction_local'],float); v/=np.linalg.norm(v); r=np.cross(v,(0,0,1)); r/=np.linalg.norm(r); u=np.cross(r,v); mid=mid+u*float(os.environ.get('UP','4')); cam=mid-v*300
Z=np.load('depth_%s.npy'%N); Z=np.where(Z<=0,9e9,Z).astype(np.float32); Hp,Wp=Z.shape; W0=float(os.environ.get('W0','184')); sc=Wp/W0
g=trimesh.load(D+'/site.glb'); T=[]
for n in g.graph.nodes_geometry:
    M,k=g.graph[n]
    if any(q in n+k for q in ('pavers','lawn','ground','terrace','step','kerb','deck','cycle','path','bank','quay','asphalt','B7A88F','bridge')): m=g.geometry[k]; V=trimesh.transform_points(m.vertices,M); T.append(V[m.faces])
T=np.concatenate(T)
if np.ptp(T[...,1])<np.ptp(T[...,2]): T=np.stack([T[...,0],-T[...,2],T[...,1]],-1)
_L=T[...,:2].min(1).astype(np.float32)-1e-3; _H=T[...,:2].max(1).astype(np.float32)+1e-3; _x0,_x1,_y0,_y1=[q.copy() for q in(_L[:,0],_H[:,0],_L[:,1],_H[:,1])]; _T=T
def ground(x,y):
    i=np.flatnonzero((_x0<=x)&(_x1>=x)); i=i[(_y0[i]<=y)&(_y1[i]>=y)]; T=_T[i]
    if not len(T): print('FLAG no ground',x,y); return mid[2]
    a,b,c=T[:,0],T[:,1],T[:,2]; d=(b[:,1]-c[:,1])*(a[:,0]-c[:,0])+(c[:,0]-b[:,0])*(a[:,1]-c[:,1]); d=np.where(abs(d)<1e-9,1e9,d); p=((b[:,1]-c[:,1])*(x-c[:,0])+(c[:,0]-b[:,0])*(y-c[:,1]))/d; q=((c[:,1]-a[:,1])*(x-c[:,0])+(a[:,0]-c[:,0])*(y-c[:,1]))/d; k=(p>=0)&(q>=0)&(p+q<=1)&(d<1e8)
    if not k.any(): print('FLAG no ground',x,y); return mid[2]
    return float((p*a[:,2]+q*b[:,2]+(1-p-q)*c[:,2])[k].max())
out=[]; mod=importlib.import_module(N.lower())
for i,q in enumerate(mod.P):
    n,x,y,h=q[:4]; o=q[4] if len(q)>4 else {}; 
    if o.get('skip'): continue
    z=(o['z'] if 'z' in o else ground(x,y)+o.get('up',0)); t=PP.turn(PP.tris(n)*o.get('s',1),h); R=PP.outline([t],E); p=np.array((x,y,z)); a=np.array(((p-mid)@r,(p-mid)@u)); K=150
    lo=np.min([c.min(0) for c in R],0)-.03; hi=np.max([c.max(0) for c in R],0)+.03; w_,h_=np.ceil((hi-lo)*K).astype(int); im=np.zeros((h_,w_),np.uint8); cv2.fillPoly(im,[np.round((c-lo)*K*8).astype(np.int32) for c in R],255,cv2.LINE_8,3)
    if n not in ('ball','rug','mat'):
        Y,X=np.mgrid[0:h_,0:w_]; X=X/K+lo[0]; Y=Y/K+lo[1]; dep=float((p-cam)@v)-Y/.8165*.57735     # upright board through the feet
        px=np.clip(((a[0]+X)*sc+Wp/2).astype(int),0,Wp-1); py=np.clip((Hp/2-(a[1]+Y)*sc).astype(int),0,Hp-1); im[(Z[py,px]<dep-.42)&(Y>.03)]=0
        im=cv2.morphologyEx(im,cv2.MORPH_OPEN,np.ones((3,3),np.uint8)); im=((cv2.GaussianBlur(im,(0,0),1.2)>127)*255).astype(np.uint8)
    C,_=cv2.findContours(im,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE); ring=[]
    for c in C:
        if cv2.contourArea(c)<20: continue
        c=cv2.approxPolyDP(c,.6,True).reshape(-1,2)
        if len(c)>2: ring.append(((c+.5)/K+lo+a).round(4).tolist())
    if n not in('bicycle','stroller','wheelchair') and ring: A_=[abs(cv2.contourArea(np.array(q,np.float32))) for q in ring]; ring=[q for q,w_ in zip(ring,A_) if w_>.12*max(A_) or w_>.03]
    ar=sum(abs(cv2.contourArea(np.array(q,np.float32))) for q in ring)
    if ring and ar<.32 and n not in('ball','basket','book','phone','pigeon','dog','mat','rug') and max(abs(cv2.contourArea(np.array(q,np.float32))) for q in ring)<.62*ar: print('dropped, in pieces',n,x,y); continue
    if ar<.09 and n not in('ball','basket','book','phone','pigeon'): print('dropped, nearly hidden',n,x,y); continue
    if not ring: print('FLAG hidden',i,n,x,y); continue
    out.append(dict(n=n,a=a.round(4).tolist(),d=float((p-cam)@v),z=round(z,2),r=ring,xy=[x,y],flat=n in('rug','mat','ball') or o.get('up',0)>0))
out.sort(key=lambda q:(not (q['n'] in('rug','mat')),-q['d'])); json.dump(out,open('ppl_%s.json'%N,'w')); print(len(out),'figures')
