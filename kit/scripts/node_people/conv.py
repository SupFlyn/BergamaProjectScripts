# site, surroundings, objects, canopies, buildings -> el lists in model coordinates (survey - 30300,31800); buildings as one pkl per file
import pickle,json,collections,sys,numpy as np,trimesh
objs=pickle.load(open('objs.pkl','rb'))
for e in objs:
    b=[]
    for V,P,s in e.pop('raw'):
        b.append(dict(vertices=[dict(x=float(p[0]),y=float(p[1]),z=float(p[2])) for p in V],polygons=[dict(vertexIds=r,holes=[dict(vertexIds=h) for h in H]) for r,H in P],surf=s))
    e['bodies']=b; e['mat']='Bergama bridge stone' if 'Bridge' in e['lib'] or 'Heritage' in e['lib'] else None
pickle.dump(objs,open('objs_el.pkl','wb'),4)
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as CC
OFF=dict(canopies_v04=(0,0),hub_v18=None,community_v15=None)
for f in OFF:
    s=trimesh.load(f+'.glb',process=False); names=list(s.graph.nodes_geometry); print(f,len(names),names[:4],s.bounds)
    c=collections.Counter()
    for n in names: c['__'.join(n.split('@')[-1].split('__')[:2])]+=1
    print(c.most_common(25))
