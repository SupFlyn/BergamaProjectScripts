import lzma,pickle,collections
F='/mnt/project-files/final_review_2026-12-23/master_fix/'
g=lambda n:pickle.load(lzma.open(F+'site_ground_up%d/geo_site_ground_up%d.pkl.xz'%(n,n)))
P=pickle.load(open('prop14.pkl','rb')); A=g(14); B=g(17); ids={e['g'] for e in A['el']}; pi={e['g'] for e in P['el']}; extra=[e for e in P['el'] if e['g'] not in ids]
print({k:type(v).__name__ for k,v in B.items()},{k:type(v).__name__ for k,v in P.items()})
c=lambda E:collections.Counter((e['layer'],e['type'],e.get('mat')) for e in E); print('A not in P',c([e for e in A['el'] if e['g'] not in pi]).most_common(8)); print('extra',c(extra).most_common(12)); print(A['el'][0].keys(),P['el'][0].keys())
surf=collections.Counter(p['surfaceId']['guid'] for e in B['el'] for b in e['bodies'] for p in b['polygons'] if 'surfaceId' in p); S=P['attr']['Surface']; print('unknown surfaces',[(k,v) for k,v in surf.items() if k.upper() not in S and k not in S][:10],len(surf))
mats=lambda E:{e.get('mat') for e in E}; print('new mats',mats(B['el'])-mats(P['el'])); print(sum('box' not in e for e in B['el']))
skip={e['g'] for e in A['el'] if e['g'] not in pi}
pickle.dump(dict(P,el=B['el']+extra),open('prop17.pkl','wb'),4)
