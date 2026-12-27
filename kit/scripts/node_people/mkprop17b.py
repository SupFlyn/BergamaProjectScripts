import pickle,numpy as np,collections,lzma
P=pickle.load(open('prop14.pkl','rb')); Q=pickle.load(open('prop17.pkl','rb')); S=P['attr']['Surface']
u=lambda E:{p['surfaceId']['guid'] for e in E for b in e['bodies'] for p in b['polygons'] if 'surfaceId' in p}
print('unknown in 14',len([k for k in u(P['el']) if k not in S and k.upper() not in S]),'in 17',len([k for k in u(Q['el']) if k not in S and k.upper() not in S]))
A=pickle.load(lzma.open('/mnt/project-files/final_review_2026-12-23/master_fix/site_ground_up14/geo_site_ground_up14.pkl.xz')); pi={e['g'] for e in P['el']}; sk=[e for e in A['el'] if e['g'] not in pi and 'hidden' not in e['layer']]; print([(e['id'],e['type'],e['mat']) for e in sk]); ids={e['id'] for e in sk}
el=[]
for e in Q['el']:
    if 'hidden' in e['layer'] or ('box' not in e and e['id'] in ids and 'GREENHOUSE' in e['id'].upper()): continue
    if 'box' not in e:
        V=[[v['x'],v['y'],v['z']] for b in e['bodies'] for v in b['vertices']]
        if not V: continue
        V=np.array(V); e['box']=[*V.min(0),*V.max(0)]
    el.append(e)
print(len(P['el']),len(Q['el']),len(el)); Q['el']=el; pickle.dump(Q,open('prop17.pkl','wb'),4)
