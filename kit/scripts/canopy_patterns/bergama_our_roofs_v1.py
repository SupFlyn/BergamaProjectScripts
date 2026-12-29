"""bergama_our_roofs_v1.py (29 Dec 2026): the big roof planes of N6, the hub and the community building, measured in their 3D exports -> our_roofs.json, our_roofs.pdf/png
python bergama_our_roofs_v1.py N6.glb HUB.glb COMMUNITY.glb OUT      planes under 60 m2 (ramps, small roofs) are left out"""
import trimesh,numpy as np,sys,re,json,math,fitz
from collections import defaultdict
from shapely.geometry import Polygon
from shapely.ops import unary_union
INFO=[('N6','N6','v18 (28 Dec); folds of v23 from its handover note','ROOF@Shell - Roof__Timber - Roof',325.1244),('Hub','Connection hub','v08','ROOF@Shell - Roof__',310.094),('Community','Community building','v11','ROOF@Kabuk',321.588)]
def planes(path,key):
    s=trimesh.load(path);out=[]
    for n in s.graph.nodes_geometry:
        if key not in n: continue
        T,g=s.graph[n];m=s.geometry[g].copy();m.apply_transform(T);P=defaultdict(list)
        for f,nn in enumerate(m.face_normals):
            if nn[1]>.3: P[tuple((nn/nn[1]).round(2))+(round(float(m.triangles[f][0]@(nn/nn[1])),1),)].append(f)
        for fs in P.values():
            if m.area_faces[fs].sum()<60: continue
            u=unary_union([Polygon(m.triangles[f][:,[0,2]]).buffer(.01) for f in fs]).simplify(.05);u=max(getattr(u,'geoms',[u]),key=lambda q:q.area)
            nn=m.face_normals[fs[int(np.argmax(m.area_faces[fs]))]];p0=m.triangles[fs[0]][0];sx,sy=-nn[0]/nn[1],nn[2]/nn[1]
            c=[(round(x,2),round(-z,2),round(float(p0[1]+sx*(x-p0[0])+sy*(-z+p0[2])),2)) for x,z in list(u.exterior.coords)[:-1]]
            q=[a for i,a in enumerate(c) if abs((a[0]-c[i-1][0])*(c[(i+1)%len(c)][1]-a[1])-(a[1]-c[i-1][1])*(c[(i+1)%len(c)][0]-a[0]))>.5]
            xs=[a[0] for a in q];ys=[a[1] for a in q]
            out.append(dict(corners_x_y_z_m=q,length_m=round(max(xs)-min(xs),1),depth_m=round(max(ys)-min(ys),1),area_m2=round(u.area),rise_along_x_percent=round(100*float(sx),1),rise_along_y_percent=round(100*float(sy),1)))
    return sorted(out,key=lambda q:min(a[0] for a in q['corners_x_y_z_m']))
if __name__=='__main__':
    O=sys.argv[4];D={}
    for (k,name,ver,key,turn),p in zip(INFO,sys.argv[1:4]):
        P=planes(p,key);D[k]=dict(name=name,model=ver,turn_in_survey_degrees=turn,note='x along the building, y across, z above its ground floor; metres; corner points of the top faces',planes=P)
        print(k,[(q['length_m'],q['depth_m'],q['rise_along_x_percent'],q['rise_along_y_percent']) for q in P])
    D['N6']['v23_folds_x_m']=[5,30,60,81,99,108,121];D['N6']['v23_bays_m']=[25,30,21,18,9,13]
    D['shared']='All folds are straight parallel lines across the building; ridge and valley alternate (only the 5 m link in the middle of the hub steps up); the bays between them are unequal.'
    json.dump(D,open(O+'/our_roofs.json','w'),indent=1,ensure_ascii=False)
    doc=fitz.open();pg=doc.new_page(width=760,height=900);y0=30;k=5.6
    for n in ('N6','Hub','Community'):
        P=D[n]['planes'];A=[a for q in P for a in q['corners_x_y_z_m']];mx=min(a[0] for a in A);My=max(a[1] for a in A);my=min(a[1] for a in A)
        pg.insert_text((30,y0+12),D[n]['name'],fontname='hebo',fontsize=15);X=lambda a:fitz.Point(30+(a[0]-mx)*k,y0+24+(My-a[1])*k)
        for q in P:
            pg.draw_polyline([X(a) for a in q['corners_x_y_z_m']],color=(.35,.35,.34),fill=(0x8E/255,0x8F/255,0x8A/255) if q['rise_along_x_percent']<0 else (.85,.85,.82),width=.8,closePath=True)
            c=np.mean([X(a) for a in q['corners_x_y_z_m'][:4]],0);t='%.0f m'%q['length_m'];pg.insert_text((c[0]-12,c[1]+4),t,fontname='helv',fontsize=11)
        y0+=(My-my)*k+48
    pg.set_cropbox(fitz.Rect(0,0,760,y0));doc.save(O+'/our_roofs.pdf');doc[0].get_pixmap(dpi=150).save(O+'/our_roofs.png')
