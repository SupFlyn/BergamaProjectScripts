# joins square cuts that stand side by side along the bank into one long block. python merge.py OUT A B ... (first = lowest y)
import json,sys,os,trimesh,numpy as np
import pickle
out,*L=sys.argv[1:]; W='/home/user/h2/Downloads/Bergama/cached/edge_blocks/'; J=[json.load(open(W+n+'/scene.json')) for n in L]; T=J[0]['size_m']; H=T/2; n=len(L); base=min(j['base_level'] for j in J); os.makedirs(W+out,exist_ok=True)
rng=np.random.default_rng(3); KEEP=float(os.environ.get('GRASS','1'))
for part in ('site','things','water'):
    P={}
    for i,(m,j) in enumerate(zip(L,J)):
        off=(i-(n-1)/2)*T; f=W+m+'/'+part+'.glb'
        if os.path.getsize(f)<400: continue
        g=trimesh.load(f,process=False)
        for q in g.graph.nodes_geometry:
            M,k=g.graph[q]; me=g.geometry[k]; V=trimesh.transform_points(me.vertices,M); V=np.c_[V[:,0],-V[:,2],V[:,1]]; F=np.asarray(me.faces)
            if 'cut' in q:
                V[np.abs(V[:,2]-j['base_level'])<.02,2]=base; y=V[F][:,:,1]; seam=np.zeros(len(F),bool)
                if i>0: seam|=(np.abs(y+H)<.01).all(1)
                if i<n-1: seam|=(np.abs(y-H)<.01).all(1)
                F=F[~seam]
            V=V+(0,off,0); p=P.setdefault(q,[]); p.append((V,F))
    s=trimesh.Scene()
    for q,p in P.items():
        k=np.cumsum([0]+[len(v) for v,_ in p]); V=np.concatenate([v for v,_ in p]); F=np.concatenate([f+a for (_,f),a in zip(p,k)]); s.add_geometry(trimesh.Trimesh(np.c_[V[:,0],V[:,2],-V[:,1]],F,process=False),node_name=q,geom_name=q)
    if P: s.export(W+out+'/'+part+'.glb')
    else: open(W+out+'/'+part+'.glb','wb').write(b'')
S=dict(J[0],block=out,rect=[H,H*n]); S['plants']=[]
for i,j in enumerate(J):
    off=(i-(n-1)/2)*T
    for k,x,y,z,h,yaw,w in j['plants']:
        if k=='kit_short':
            if rng.random()>KEEP: continue
            h=h*KEEP**-.35
        S['plants'].append([k,x,y+off,z,h,yaw,w])
S['base_level']=base; S['centre_survey']=np.mean([j['centre_survey'] for j in J],0).tolist(); S['size_m']=T*n; S['camera']=dict(J[0]['camera'],mid_z=float(sys.argv[0] and os.environ.get('MIDZ','79'))); json.dump(S,open(W+out+'/scene.json','w')); print(out,len(S['plants']),'plants',S['centre_survey'],[p for p in S['plants'] if p[0].startswith('tree')].__len__(),'trees')
