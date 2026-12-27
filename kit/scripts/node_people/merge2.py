# joins square cuts of any size into one block. python merge2.py OUT cx cy halfdepth halflength A B ...
import json,sys,os,trimesh,numpy as np
import pickle
out,cx_,cy_,HX,HY,*L=sys.argv[1:]; cx_,cy_,HX,HY=map(float,(cx_,cy_,HX,HY)); import math; W='/home/user/h2/Downloads/Bergama/cached/edge_blocks/'; J=[json.load(open(W+n+'/scene.json')) for n in L]; n=len(L); T=2*HX; H=HX; an=math.radians(J[0]['direction_land_to_water_deg']); OF=[((q['centre_survey'][0]-cx_)*math.cos(an)+(q['centre_survey'][1]-cy_)*math.sin(an),-(q['centre_survey'][0]-cx_)*math.sin(an)+(q['centre_survey'][1]-cy_)*math.cos(an)) for q in J]; print(OF); base=min(j['base_level'] for j in J); os.makedirs(W+out,exist_ok=True)
rng=np.random.default_rng(3); KEEP=float(os.environ.get('GRASS','1'))
for part in ('site','things','water'):
    P={}
    for i,(m,j) in enumerate(zip(L,J)):
        ox,oy=OF[i]; f=W+m+'/'+part+'.glb'
        if os.path.getsize(f)<400: continue
        g=trimesh.load(f,process=False)
        for q in g.graph.nodes_geometry:
            M,k=g.graph[q]; me=g.geometry[k]; V=trimesh.transform_points(me.vertices,M); V=np.c_[V[:,0],-V[:,2],V[:,1]]; F=np.asarray(me.faces)
            if 'cut' in q:
                V[np.abs(V[:,2]-j['base_level'])<.02,2]=base; A=V[F]; x=A[:,:,0]+ox; y=A[:,:,1]+oy; seam=(np.ptp(x,1)<.01)&(np.abs(x[:,0])<HX-.05)|(np.ptp(y,1)<.01)&(np.abs(y[:,0])<HY-.05); F=F[~seam]
            V=V+(ox,oy,0); p=P.setdefault(q,[]); p.append((V,F))
    s=trimesh.Scene()
    for q,p in P.items():
        k=np.cumsum([0]+[len(v) for v,_ in p]); V=np.concatenate([v for v,_ in p]); F=np.concatenate([f+a for (_,f),a in zip(p,k)]); s.add_geometry(trimesh.Trimesh(np.c_[V[:,0],V[:,2],-V[:,1]],F,process=False),node_name=q,geom_name=q)
    if P: s.export(W+out+'/'+part+'.glb')
    else: open(W+out+'/'+part+'.glb','wb').write(b'')
S=dict(J[0],block=out,rect=[HX,HY]); S['plants']=[]
for i,j in enumerate(J):
    ox,oy=OF[i]
    for k,x,y,z,h,yaw,w in j['plants']:
        if k=='kit_short':
            if rng.random()>KEEP: continue
            h=h*KEEP**-.35
        S['plants'].append([k,x+ox,y+oy,z,h,yaw,w])
S['base_level']=base; S['centre_survey']=[cx_,cy_]; S['size_m']=2*max(HX,HY); S['camera']=dict(J[0]['camera'],mid_z=float(sys.argv[0] and os.environ.get('MIDZ','79'))); json.dump(S,open(W+out+'/scene.json','w')); print(out,len(S['plants']),'plants',S['centre_survey'],[p for p in S['plants'] if p[0].startswith('tree')].__len__(),'trees')
