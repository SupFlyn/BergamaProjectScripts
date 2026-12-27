import json,sys,importlib,numpy as np
src=open('/home/user/w/place.py').read().split('out=[]; mod=')[0]; exec(src)
from scipy.interpolate import splprep,splev
M=importlib.import_module('spots_'+N.lower())
def ru(x,y,h=.05): p=np.array((x,y,ground(x,y)+h)); return [round(float((p-mid)@r),3),round(float((p-mid)@u),3)]
json.dump({k:ru(*v) for k,v in M.SPOTS.items()},open('spots_%s.json'%N,'w'))
o=[]
for P in M.PATHS:
    q=np.array(P,float); tck,_=splprep(q.T,s=0,k=min(3,len(q)-1)); t=np.array(splev(np.linspace(0,1,60),tck)).T; o.append([ru(*p) for p in t])
json.dump(o,open('paths_%s.json'%N,'w')); print(json.load(open('spots_%s.json'%N)))
cards={}
for k,((x,y),w) in M.CARDS.items(): a=ru(x,y,.6); cards[k]=[*a,w]
json.dump(cards,open('cards_%s.json'%N,'w')); print(cards)
