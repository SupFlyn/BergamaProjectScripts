# Bergama: surroundings of the hub rooms with the river as its own water sheet (packs hub_hall -> hub_hall_river), 2 Jan 2027; runs beside the project files, no FLAG = fine
import sys,numpy as np,shapely
from shapely.geometry import Polygon
from shapely.ops import unary_union
src=open('bergama_outdoor_pack_v1.py',encoding='utf-8').read()
a=src.index('    def level(M_, D_, R_, g_):'); b=src.index('    lev = level(1866')
import textwrap
Z=dict(np.load('/mnt/project-files/octane_renders_2026-12-25/rooms_pack/outdoor_hub_hall.npz'))
v,t=Z['river__v'].astype(float),Z['river__t'].astype(int); cx,cy=39.2,16.5
n_=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]); m=v[t].mean(1); a_=np.hypot(m[:,0]-cx,m[:,1]-cy)
flat=n_[:,2]>.5*np.linalg.norm(n_,axis=1)
print('tris',len(t),'flat',flat.sum(),'near75',(flat&(a_<75)).sum(),'nearest',a_[flat].min().round(1),'flat<172',(flat&(a_<172)).sum())
exec(textwrap.dedent(src[a:b]))
top=flat&(a_<120)
c_=m[top][:,:2]-m[top][:,:2].mean(0); w_=np.linalg.norm(n_[top],axis=1)
ax=np.linalg.eigh((c_*w_[:,None]).T@c_)[1][:,1]
if np.sum(w_*(c_@ax)*(m[top][:,2]-np.average(m[top][:,2],weights=w_)))>0: ax=-ax
lev=level(1866,.075,70,6); wide=level(1200,.3,180,1.5)
g=lambda q:(~np.isnan(q)).sum()
print('lev',g(lev),'wide',g(wide),'flow',ax,'z',np.nanmin(wide),np.nanmax(wide))
Z['river__t']=Z['river__t'][~(flat&(a_<172))]
np.savez_compressed('/tmp/wp/outdoor_hub_hall_river.npz',**Z); np.savez_compressed('/tmp/wp/outdoor_hub_hall_river_water.npz',lev=wide,at=np.array([cx,cy,.3]),flow=ax)      # the river is 71 m away or more: squares of .3 m are enough
