import lzma,pickle,numpy as np,collections
P=pickle.load(open('prop.pkl','rb')); Q=pickle.load(lzma.open('/mnt/project-files/final_review_2026-12-23/master_fix/site_ground_up14/geo_site_ground_up14.pkl.xz'))
print(P.keys(),P['el'][0].keys(),Q['el'][0].keys(),len(P['el']),len(Q['el']))
f=lambda E:collections.Counter((e.get('layer'),e.get('type'),e.get('mat')) for e in E)
a,b=f(P['el']),f(Q['el'])
for k in sorted(set(a)|set(b),key=str): print(k,a.get(k,0),b.get(k,0))
