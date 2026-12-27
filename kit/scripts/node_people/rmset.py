import trimesh,numpy as np
for f in('site',):
    p='B/N5/%s.glb'%f; g=trimesh.load(p); ch=0
    for n in list(g.graph.nodes_geometry):
        M,k=g.graph[n]; m=g.geometry[k]
        if any(q in k for q in('terrace','paver','deck','ground','cut','floor','lawn')): continue
        V=trimesh.transform_points(m.vertices,M); V=np.c_[V[:,0],-V[:,2],V[:,1]]; T=V[m.faces]; lo=T.min(1); hi=T.max(1); q=np.zeros(len(T),bool)
        for x0,x1,y0,y1 in((44.15,47.95,-70.6,-66.6),(51.15,54.95,-60.7,-56.7)): q|=(lo[:,0]>x0)&(hi[:,0]<x1)&(lo[:,1]>y0)&(hi[:,1]<y1)
        if q.any(): z=T[q][...,2]; print(k,int(q.sum()),z.min().round(2),z.max().round(2)); m.update_faces(~q); ch=1
    if ch and __import__('sys').argv[1:]==['do']: g.export(p)
