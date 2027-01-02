# newest site export + objects list 24 with the moves of sites 29 to 34 -> prop17.pkl, objs_el.pkl, ctx.pkl for mk17b.py.  python mkprop34.py 29|34
import sys,json,lzma,pickle,copy,math,collections,numpy as np
M='/mnt/project-files/final_review_2026-12-23/master_fix/'; G='rebuild_guide_2026-12-25/'; n=int(sys.argv[1]); g=lambda f:pickle.load(lzma.open(M+f)); J=lambda f:json.load(open(M+G+f))
E='/root/Downloads/Bergama/cached/edge_blocks/'; P=pickle.load(open(E+'geo_proposal_r7.pkl','rb')); S=g('site_ground_up%d/geo_site_ground_up%d.pkl.xz'%(n,n))['el']
mor=g('site_ground_up24/geo_site_objects24_morphs.pkl.xz')['el']; ids={e.get('id') for e in S}; print('site',len(S),'furniture pieces',len(mor),'already in site',sum(e.get('id') in ids for e in mor))
el=[]; S+=[e for e in mor if e.get('id') not in ids]
for e in S:
    if 'Cutting planes' in e['layer'] or 'filled outside' in e['layer'] or 'hidden' in e['layer'] or any(k in e['layer'] for k in('spring','summer','autumn')): continue
    V=np.array([(v['x'],v['y'],v['z']) for b in e['bodies'] for v in b['vertices']])
    if len(V): el.append(dict(e,box=[*map(float,V.min(0)),*map(float,V.max(0))],lib=e.get('lib') or ''))
surf=collections.Counter(p['surfaceId']['guid'] for e in el for b in e['bodies'] for p in b['polygons'] if 'surfaceId' in p); SU=P['attr']['Surface']; print('surfaces',len(surf),'unknown',[k for k in surf if k not in SU and k.upper() not in SU][:8])
print('new materials',{e.get('mat') for e in el}-{e.get('mat') for e in P['el']})
# objects
O=json.load(open('SITE_objects24b.json'))['objects']; c=collections.Counter()
def move(pre,to,dz=None,z=None):
    k=[o for o in O if o['id'].startswith(pre)]; c['moves %d found'%len(k)]+=1
    for o in k: o['x'],o['y']=to[:2]; o['z']=z if z is not None else o['z']+(dz or 0)
for t in J('site29/TREES_29.json'): move(t['id_starts'],t['to_model'],z=t['ground_z_new'])
q=J('site33/OBJECTS_33_from29.json')
for t in q['step1_moves_30']: move(t['id_starts'],t['to'],dz=t['z_change'])
for t in q['step2_moves_33']: move(t['id'],t['to'],z=t['to'][2])
if n>=34:
    q=J('site34/OBJECTS_34.json')
    for t in q['moves']: move(t['id'],t['to_model'],z=t['to_model'][2])
    O=[o for o in O if not any(k in o['id'] for k in q['delete_id_contains'])]
# fields of N6 parallel to the building, furnished greenhouses (site 34, 2 Jan 2027)
if n>=34:
    q=J('site34/OBJECTS_34_fields.json'); by_={o['id']:o for o in O}; far=0
    for t in q['moves']:
        o=by_[t['id']]; far=max(far,math.dist(t['from'][:2],(o['x'],o['y']))); o['x'],o['y'],o['z']=t['to']
    print('crops moved',len(q['moves']),'largest difference of the old place %.3f m'%far)
    for t in q['plants_new']: O.append(dict(id=t['id'],part=t['part'],x=t['at'][0],y=t['at'][1],z=t['at'][2],dim=t['size'],angle=math.radians(t['angle_deg']),layer=t['layer']))
    bed=next(e for e in el if e['id']=='FURNITURE-CROP-BED-001'); soil=next(e for e in el if e.get('mat')=='Bergama ground')['bodies'][0]['polygons'][0]['surfaceId']
    def box(t):
        e=copy.deepcopy(bed); c_=t['corners']; z0,z1=t['z0'],t['z1']; e.update(id=t['id'],g=t['id'],mat=t['material'],box=[min(p[0] for p in c_),min(p[1] for p in c_),z0,max(p[0] for p in c_),max(p[1] for p in c_),z1])
        if (c_[1][0]-c_[0][0])*(c_[2][1]-c_[1][1])-(c_[1][1]-c_[0][1])*(c_[2][0]-c_[1][0])<0: c_=c_[::-1]
        sf=soil if 'ground' in t['material'] else bed['bodies'][0]['polygons'][0]['surfaceId']
        e['bodies']=[dict(vertices=[dict(x=p[0],y=p[1],z=z) for z in(z0,z1) for p in c_],polygons=[dict(vertexIds=v,surfaceId=sf) for v in([3,2,1,0],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7])])]; return e
    gone={t['id'] for t in q['boxes_replace']}; el=[e for e in el if e['id'] not in gone]+[box(t) for t in q['boxes_replace']+q['boxes_new']]
PL=('Tree','Pine','Plant','BGA Reed','BGA Shrub'); old=pickle.load(open('objs_el0.pkl','rb')); by={e['id']:e for e in old}; src=collections.defaultdict(list); P0={p['id']:p for p in P['plants'] if p['origin']}; L0={o['id']:o for o in json.load(open('SITE_objects24b.json'))['objects']}
for e in old:
    if e['id'] in P0: src[e['lib']].append(e)
plants=[]; objs=[e for e in old if 'Heritage' in e['lib'] or 'Bridge' in e['lib'] or 'Balcony' in e['lib']]
for o in O:
    b=by.get(o['id']); lib=o['part']
    if b is None and not lib.startswith(PL) and src.get(lib): b=min(src[lib],key=lambda e:sum(abs(P0[e['id']]['dim'][k]-v) for k,v in zip('xyz',o['dim'])) ); c['copied '+lib]+=1
    elif b is None and not lib.startswith(PL): c['no body '+lib]+=1
    plants.append(dict(g=o['id'],type='Object',layer=o['layer'],id=o['id'],lib=lib,origin=dict(x=o['x'],y=o['y'],z=o['z']),dim=dict(zip('xyz',o['dim'])),angle=o['angle']))
    if b is not None and not lib.startswith(PL):
        p=P0[b['id']]; a=o['angle']-p['angle']; 
        if abs(math.sin(a))<.02 and math.cos(a)>0: a=0
        e=copy.deepcopy(b); ca,sa=math.cos(a),math.sin(a); f=p['origin']
        for q in e['bodies']:
            for v in q['vertices']: X,Y=v['x']-f['x'],v['y']-f['y']; v['x'],v['y'],v['z']=o['x']+ca*X-sa*Y,o['y']+sa*X+ca*Y,o['z']+v['z']-f['z']
        V=np.array([(v['x'],v['y'],v['z']) for q in e['bodies'] for v in q['vertices']]); e['box']=[*map(float,V.min(0)),*map(float,V.max(0))]; e['id']=o['id']; e['g']=o['id']; objs.append(e)
crop=lambda i: i.startswith('FURNITURE-CROP-') and 'BED' not in i or i.startswith('GREENHOUSE-') and '-PLANT-' in i      # drawn by ex_n6.py at the same places (rows of earth, rounder plants)
json.dump([(p['id'],p['lib'],p['origin']['x'],p['origin']['y'],p['origin']['z'],p['dim']['x']) for p in plants if crop(p['id'])],open('crops34.json','w')); plants=[p for p in plants if not crop(p['id'])]; objs=[e for e in objs if not crop(e['id'])]
print(c); print(len(objs),'objects',len(plants),'plants')
pickle.dump(dict(P,el=el,plants=plants),open('prop17.pkl','wb'),4); pickle.dump(objs,open('objs_el.pkl','wb'),4)
# surroundings without the ground pieces that the site file has itself
X=pickle.load(lzma.open(M+'full_export/geo_context_ka_full_2026-12-26_rebuild7.pkl.xz')); q=J('CONTEXT_24.json'); out={d['guid'].upper() for d in q['delete']}; k=len(X['el']); X['el']=[e for e in X['el'] if e['g'].upper() not in out]; print('surroundings',k,'->',len(X['el'])); pickle.dump(X,open('ctx.pkl','wb'),4)
