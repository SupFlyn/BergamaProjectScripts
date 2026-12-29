"""bergama_corridor_map_shapes_v1.py: shapes of the town out of the masterplan copy -> town.pkl (plan units)
python bergama_corridor_map_shapes_v1.py MASTERPLAN_COPY.svg town.pkl      (town.pkl stays with the project files)"""
import sys,pickle;SVG,OUT=sys.argv[1:3];sys.argv=['x']
import numpy as np,bergama_section_zones_v1 as Z
from lxml import etree
r=etree.parse(SVG,etree.XMLParser(huge_tree=True)).getroot();T={}
for k,a,f in(('existing_buildings',3,None),('evler',3,lambda i,f:'shadow' not in i),('building_shadow',3,None),('araba_yolu',20,None),('existing_parks',5,None),('greenary_outline',2,None),('su_outline',20,None),('tarihi_bina_hardscape',10,None),('hardscape_general_circulation',4,None),('Doldurma_renk',5,None)):
    T[k]=[[np.array(g.exterior.coords)]+[np.array(i.coords) for i in g.interiors] for q in Z.shapes(r,k,a,f) for g in (q.geoms if hasattr(q,'geoms') else [q]) if g.geom_type=='Polygon'];print(k,len(T[k]))
def lines(k):
    e0=next(e for e in r.iter() if isinstance(e.tag,str) and e.get('id')==k);out=[]
    for e in e0.iter():
        t=e.tag.split('}')[1]
        if t=='line': P=[[(float(e.get('x1') or 0),float(e.get('y1') or 0)),(float(e.get('x2') or 0),float(e.get('y2') or 0))]]
        elif t in('path','polyline','polygon'): P=Z.rings(e)
        else: continue
        m=Z.matrix(e);out+=[(np.c_[np.array(p),np.ones(len(p))]@m.T)[:,:2] for p in P if len(p)>1]
    return out
T['contours']=lines('Layer_64');T['roads']=lines('existing_roads');print(len(T['contours']),len(T['roads']))
pickle.dump(T,open(OUT,'wb'))
