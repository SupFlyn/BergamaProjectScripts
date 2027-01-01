# people of a node standing under a roof (seen through gaps)
import sys; from unp import *; import importlib
M=importlib.import_module(N.lower()); sc2=2000/F['W']; Hh=Hp/Wp*2000
for q in M.P:
    x,y=q[:2] if not isinstance(q[0],str) else q[1:3]
    for g in (None,):
        # ground height: look it up from placed list
        pass
J=json.load(open('ppl_%s.json'%N)) if __import__('os').path.exists('ppl_%s.json'%N) else None
for o in J or []:
    a=o['a']; px=(1000+a[0]*sc2, Hh/2-a[1]*sc2)
    try: p=at(*px)
    except Exception: continue
    if p[2]-o['z']>1.2: print(o['n'],[round(t,1) for t in o['xy']],[round(t) for t in px],'roof',round(p[2]-o['z'],1))
