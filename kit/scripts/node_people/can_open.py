# N4: roof of the first canopy bays (old local y < 46) cut open 2.6 m above the paving so that the bicycle hub below is visible -> bld_n4.pkl
import pickle,numpy as np,math,trimesh
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as CC
a=math.radians(-155); X=np.array((math.cos(a),math.sin(a))); Y=np.array((-X[1],X[0])); o=np.array((30210,31935.))-(30300,31800)
YC,ZC=47.5,62.0; n3=np.r_[Y,0]; p3=np.r_[o+YC*Y,0]; sl=trimesh.intersections.slice_mesh_plane; down=np.array((0,0,-1.)); pz=np.array((0,0,ZC))
def cut(M,n,p,caps=None):
    d=(M.vertices-p)@n
    if d.min()>=0: return M
    if d.max()<=0: return None
    w=M.is_watertight
    try: S=sl(M,n,p,cap=w,engine='earcut')
    except Exception: S=sl(M,n,p)
    if caps is not None and w and len(S.faces):
        f=abs((S.triangles-p)@n).max(1)<1e-4
        if f.any(): caps.append(S.triangles[f].reshape(-1,3)); S.update_faces(~f)
    return S if len(S.faces) else None
B=pickle.load(open('bld_n4.pkl','rb')); out=[]; caps=[]; cnt=[0,0,0]; cols=[]
for kd,l,m,V,F in B['canopies']:
    V=np.asarray(V); U,inv=np.unique(np.round(V,4),axis=0,return_inverse=True); T=inv.reshape(-1)[F]; d=U[:,:2]-o; y,x=d@Y,d@X
    n,lb=CC(coo_matrix((np.ones(2*len(T)),(np.r_[T[:,0],T[:,1]],np.r_[T[:,1],T[:,2]])),shape=(len(U),)*2),directed=False); lt=lb[T[:,0]]
    lo=np.full(n,9e9); np.minimum.at(lo,lb,y); xx=np.full(n,9e9); np.minimum.at(xx,lb,abs(x)); hi=np.full(n,-9e9); np.maximum.at(hi,lb,y)
    hit=(lo<YC)&(hi>20)&(xx<25); keep=~hit[lt]; Vs=[U]; Fs=[T[keep]]; k=len(U)
    for i in np.flatnonzero(hit):
        t=T[lt==i]
        if not len(t): continue
        M=trimesh.Trimesh(U,t,process=False); M.remove_unreferenced_vertices(); cnt[0]+=1
        for q in (cut(M,n3,p3),cut(M,-n3,p3)):
            if q is None: continue
            if ((q.vertices-p3)@n3).mean()<0:
                b=q.vertices[q.vertices[:,2]<60.2]
                if len(b): c=b[:,:2].mean(0)-o; cols.append((round(c@X,1),round(c@Y-22,1)))
                q=cut(q,down,pz,caps)
                if q is None: cnt[1]+=1; continue
            Vs.append(np.asarray(q.vertices)); Fs.append(np.asarray(q.faces)+k); k+=len(q.vertices)
    out.append((kd,l,m,np.vstack(Vs),np.vstack(Fs)))
B['canopies']=out; C=np.vstack(caps); B['ka'].append(('towers',B['ka'][0][1],'KA_050505',C,np.arange(len(C)).reshape(-1,3)))
pickle.dump(B,open('bld_n4c.pkl','wb'),4); print(cnt,len(C)//3,sorted(set(cols)))
