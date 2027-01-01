# newest buildings + canopies v10 -> bld.pkl (model coordinates).  hub v13, community v16, N6 v26 (= v29 as building), canopies v10
import trimesh,numpy as np,math,pickle
P='/mnt/project-files/'; X='building_context_2026-12-27/'
PL=dict(hub=(X+'hub_v13/export_3d/hub_v13.glb',29695.203,32668.687,310.094,24,-2,81.915),community=(X+'begum_v16/render_model/community_v16_outside.glb',30523.937,31516.079,321.588,54,-77,54.479),n6=('archicad_rebuild_2026-12-25/n6/v26_export_3d/Guideline_N6_v26.glb',30887.153,31207.937,325.1244,7,-30,50.20))
TR={'Cam':'glass','Ahşap':'wood','Kereste':'wood','Çelik':'steel','Metal':'metal','Taş':'stone','Seramik':'porcelain','Boya - Fildişi Siyahı':'ivory black','Kabuk - Çatı':'roof'}
out=dict(canopies=pickle.load(open('can10.pkl','rb')))
for k,(f,ox,oy,rot,dx,dy,z) in PL.items():
    s=trimesh.load(P+f,process=False); c,q=math.cos(math.radians(rot)),math.sin(math.radians(rot)); L=[]
    for n in s.graph.nodes_geometry:
        if n.startswith('SITE'): continue
        M,g=s.graph[n]; me=s.geometry[g]; v=trimesh.transform_points(me.vertices,M); x,y,h=v[:,0]+dx,-v[:,2]+dy,v[:,1]+z
        kind,(lay,mat)=n.split('@')[0],n.split('@')[1].split('__')[:2]
        for a,b in TR.items(): mat=mat.replace(a,b); lay=lay.replace(a,b)
        L.append((kind,lay,mat,np.c_[ox+c*x-q*y-30300,oy+q*x+c*y-31800,h],np.asarray(me.faces)))
    A=np.concatenate([l[3] for l in L]); out[k]=L; print(k,len(L),(A.min(0)+(30300,31800,0)).round(1),(A.max(0)+(30300,31800,0)).round(1))
pickle.dump(out,open('bld.pkl','wb'),4)
