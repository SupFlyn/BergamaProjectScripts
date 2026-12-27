# end walls of the N6 greenhouses: concrete role -> glass
import trimesh,numpy as np
p='B/N6/site.glb'; g=trimesh.load(p); m=g.geometry['site__terrace']; V=np.c_[m.vertices[:,0],-m.vertices[:,2],m.vertices[:,1]]; T=V[m.faces]; lo=T.min(1); hi=T.max(1); q=(lo[:,0]>-51.75)&(hi[:,0]<-17.75)&(lo[:,1]>34)&(hi[:,1]<73)&(hi[:,2]>50.6)
s=m.submesh([np.flatnonzero(q)],append=True); m.update_faces(~q); G=g.geometry['site__glass']; n=len(G.vertices); print(q.sum(),G.visual.kind)
mat=getattr(G.visual,'material',None); N=trimesh.Trimesh(np.r_[G.vertices,s.vertices],np.r_[G.faces,s.faces+n],process=False)
if mat is not None: uv=getattr(G.visual,'uv',None); N.visual=trimesh.visual.TextureVisuals(uv=None if uv is None else np.r_[uv,np.zeros((len(s.vertices),2))],material=mat)
g.geometry['site__glass']=N; g.export(p)
