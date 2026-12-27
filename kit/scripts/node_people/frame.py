# picture frame of a wide node block: UP (m) and height (m) for a width of 206 m
import sys,json,trimesh,numpy as np
n=sys.argv[1]; S=json.load(open('B/%s/scene.json'%n)); g=trimesh.load('B/%s/site.glb'%n,process=False); lo,hi=9e9,-9e9; r=np.array((1,1,0))/2**.5
e=np.radians(S['camera']['elevation_deg']); v=np.array((-np.cos(e)/2**.5,np.cos(e)/2**.5,-np.sin(e))); u=np.cross(r,v); mid=np.array((0,0,S['camera']['mid_z']))
R=[]
for q in g.graph.nodes_geometry:
    M,k=g.graph[q]; V=trimesh.transform_points(g.geometry[k].vertices,M); V=np.c_[V[:,0],-V[:,2],V[:,1]]-mid; lo=min(lo,(V@u).min()); hi=max(hi,(V@u).max()); R+=[(V@r).min(),(V@r).max()]
for k,x,y,z,h,*_ in S['plants']:
    if k.startswith('tree'): hi=max(hi,(np.array((x,y,z+h))-mid)@u+1)
up=round((lo+hi)/2,1); H=round(hi-lo+5); print(json.dumps(dict(UP=up,H=H,W=222 if n in("N5","N6") else 206,x=[round(min(R),1),round(max(R),1)])),file=open('frame_%s.json'%n,'w')); print(n,up,H,min(R),max(R))
