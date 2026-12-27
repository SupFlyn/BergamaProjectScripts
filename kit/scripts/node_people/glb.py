# building + canopy GLB -> geo_canopies-style elements in model coordinates
import trimesh,numpy as np,math,pickle
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as CC
PL=dict(canopies=('canopies_v04.glb',30300,31800,0,0,0,0),hub=('hub_rev2_v03.glb',29695.203,32668.687,310.094,24,-2,81.915),community=('community_v15.glb',30523.937,31516.079,321.588,54,-77,54.479),n6=('Guideline_N6_v18.glb',30887.153,31207.937,325.1244,7,-30,50.20))
out={}
for k,(f,ox,oy,rot,dx,dy,z) in PL.items():
    s=trimesh.load(f,process=False); c,q=math.cos(math.radians(rot)),math.sin(math.radians(rot)); L=[]; foot=[]
    for n in s.graph.nodes_geometry:
        if n.startswith('SITE'): continue
        M,g=s.graph[n]; me=s.geometry[g]; v=trimesh.transform_points(me.vertices,M); x,y,h=v[:,0]+dx,-v[:,2]+dy,v[:,1]+z
        V=np.c_[ox+c*x-q*y-30300,oy+q*x+c*y-31800,h]; kind,lay=n.split('@')[0],n.split('@')[1].split('__')
        L.append((kind,lay[0],lay[1],V,np.asarray(me.faces)))
        if 'ROOF' in kind or 'slats' in lay[0] or k!='canopies': foot.append(V[::7,:2]+(30300,31800))
    np.save(k+'_foot.npy',np.concatenate(foot)); out[k]=L; print(k,len(L),np.concatenate([l[3] for l in L]).min(0)+(30300,31800,0),np.concatenate([l[3] for l in L]).max(0)+(30300,31800,0))
pickle.dump(out,open('bld.pkl','wb'),4)
