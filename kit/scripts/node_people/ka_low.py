# N4: Kizil Avlu south court wall, buttress arches and depot cut low (tilted section plane), cut faces black -> bld_n4.pkl
import pickle,numpy as np,math,trimesh
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as CC
a=math.radians(-155); X=np.array((math.cos(a),math.sin(a))); Y=np.array((-X[1],X[0])); c=np.array((30210,31935.))
w=lambda y,x:(c+x*X+y*Y)-(30300,31800)
P=[np.r_[w(y,x),z] for y,x,z in((8,27,63.0),(17,20,61.8),(25,-5,63.8))]; N=np.cross(P[1]-P[0],P[2]-P[0]); N/=np.linalg.norm(N); N*=-np.sign(N[2]) # keep below
B=pickle.load(open('bld.pkl','rb')); out=[]; caps=[]
for kd,l,m,V,F in B['ka']:
    V=np.asarray(V); U,inv=np.unique(np.round(V,4),axis=0,return_inverse=True); T=inv.reshape(-1)[F]
    if kd!='towers': out.append((kd,l,m,V,F)); continue
    n,lb=CC(coo_matrix((np.ones(2*len(T)),(np.r_[T[:,0],T[:,1]],np.r_[T[:,1],T[:,2]])),shape=(len(U),)*2),directed=False)
    d=U[:,:2]+(30300,31800)-c; y,x=d@Y,d@X; Vs,Fs,k=[],[],0
    for i in range(n):
        q=lb==i
        if not q.any(): continue
        t=T[lb[T[:,0]]==i]; 
        if not len(t): continue
        M=trimesh.Trimesh(U,t,process=False); M.remove_unreferenced_vertices()
        if (y[q].max()>12 and x[q].min()>-10 and y[q].min()>3.5) or (m=="KA_2B2A28" and x[q].min()>7 and y[q].min()>-4):
            top=M.bounds[1,2]; wt=M.is_watertight
            if ((M.vertices-P[0])@N).max()<=0: print('gone',m,q.sum()); continue
            try: S=trimesh.intersections.slice_mesh_plane(M,N,P[0],cap=wt,engine='earcut')
            except Exception as e: print('no cap',e); S=trimesh.intersections.slice_mesh_plane(M,N,P[0])
            f=abs((S.triangles-P[0])@N).max(1)<1e-4; print('cut',m,int(q.sum()),'watertight',wt,'top',round(top,1),'->',S.bounds[1,2].round(1),'cap m2',S.area_faces[f].sum().round(1))
            if f.any(): caps.append((S.vertices[S.faces[f]]).reshape(-1,3))
            S.update_faces(~f); M=S
        Vs.append(np.asarray(M.vertices)); Fs.append(np.asarray(M.faces)+k); k+=len(M.vertices)
    if Vs: out.append((kd,l,m,np.vstack(Vs),np.vstack(Fs)))
C=np.vstack(caps); out.append(('towers',out[0][1],'KA_050505',C,np.arange(len(C)).reshape(-1,3))); B['ka']=out; pickle.dump(B,open('bld_n4.pkl','wb'),4)
