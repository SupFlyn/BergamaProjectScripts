# -*- coding: utf-8 -*-
"""N6 room layout, version 26 (24 Dec 2026): every change Aras marked on the zone plans, applied to the rooms measured in v115 (zone_plans_n6_v1.json) -> zone_plans_n6_v26.json, drawn by bergama_zone_plans_v1.py.
Run from the repository root. Coordinates: building metres, x along the building, y 0 = river side front, 18 = back; the last step mirrors x -> 105 - x."""
import json
from shapely.geometry import box
from shapely.ops import unary_union
D=json.load(open('kit/Data/zone_plans_n6_v1.json',encoding='utf-8'))
R=D['rooms']
def find(f,rect): 
    m=[r for r in R if r['floor']==f and rect in r['rects']]; assert len(m)==1,(f,rect,[x['name'] for x in m]); return m[0]
E=0.36; I=0.075
def net(f,rects,outer):
    """inside the walls: 0.36 m off at an outside wall, 0.075 m at an inside wall, as the model's own rooms"""
    g=unary_union([box(*r) for r in rects])
    x0,y0,x1,y1=g.bounds
    g=g.buffer(-I,join_style=2)
    a=g.bounds
    cut=box(x0+(E if 'w' in outer else I),y0+(E if 's' in outer else I),x1-(E if 'e' in outer else I),y1-(E if 'n' in outer else I))
    return round(g.intersection(cut).area,1)
# the rule checked against measured rooms
for f,r,o in ((0,[42,9,48,18],'ne'),(0,[36,0,42,6],'s'),(1,[30,9,39,18],'n'),(1,[39,9,48,18],'n'),(0,[24,0,27,3],'s'),(0,[30,6,42,9],''),(0,[42,0,48,9],'se'),(1,[24,6,30,9],'')):
    print('check',find(f,r)['name'],find(f,r)['area'],net(f,[r],o))
def drop(f,rect): R.remove(find(f,rect))
def add(name,f,role,rects,outer): R.append({'name':name,'model_name':'proposal, not in the model yet','floor':f,'role':role,'area':net(f,rects,outer),'rects':rects,'changed':True}); print('new',name,f,R[-1]['area'])
for q in ([24,0,27,3],[27,0,30,9],[24,9,30,11.3],[24,11.3,30,18],[30,6,42,9],[42,9,48,18],[42,0,48,9]): drop(0,q)
for q in ([24,6,30,9],[24,9,30,11.3],[24,11.3,30,18],[30,9,39,18],[39,9,48,18]): drop(1,q)
c=find(1,[30,6,42,9]); R.remove(c)
for q in ([30,9,33,12],[30,12,33,18]): drop(0,q)
add('Corridor',0,'circ',[[24,6,48,9]],'e')
add('Stair core',0,'circ',[[42,9,48,16]],'e')
add('Storage',0,'service',[[42,16,48,18]],'ne')
add('Farmer workshop',0,'quiet',[[27,9,33,18]],'n')
add('Storage',0,'service',[[24,13,27,18]],'n')
add('Janitor room',0,'service',[[24,9,27,13]],'')
for q in ([30,0,33,6],[33,0,36,6],[36,0,42,6]): drop(0,q)
add('Foyer + break lounge',0,'calm',[[24,0,36,6]],'s')
add('WC women',0,'service',[[36,0,39,6]],'s')
add('WC men',0,'service',[[39,0,42,6]],'s')
add('Workshop store',0,'service',[[42,0,45,6],[45,0,48,3]],'se')
add('Info',0,'service',[[45,3,48,6]],'e')
for q in ([48,0,60,6],[48,9,52.5,18],[52.5,9,57,18],[57,9,60,12],[57,12,60,18],[39,0,48,6]): drop(1,q)
drop(1,[24,0,27,6])
add('Study lounge',1,'quiet',[[24,0,30,6]],'s')
add('Teaching lab',1,'quiet',[[39,0,48,6]],'se')
add('Corridor',1,'circ',[[24,6,48,9]],'e')
add('Bridge',1,'circ',[[48,6,60,9]],'')
add('Stair core',1,'circ',[[42,9,48,16]],'e')
add('Store',1,'service',[[42,16,48,18]],'ne')
add('Classroom A',1,'quiet',[[24,9,33,18]],'n')
add('Classroom B',1,'quiet',[[33,9,42,18]],'n')
for q in ([-12,3,-3,18],[-12,-3,-3,3],[-12,-9,-3,-3],[-12,-15,-3,-9]): drop(0,q)
add('Soil + water lab',0,'controlled',[[-12,5,-3,18]],'wn')
add('Instrument + balance room',0,'controlled',[[-12,-1,-3,5]],'w')
add('Wash-up + drying room',0,'controlled',[[-12,-7,-3,-1]],'w')
add('Growth chambers + seed suite',0,'controlled',[[-12,-12.5,-3,-7]],'w')
add('Passage',0,'circ',[[-12,-14.5,-3,-12.5]],'w')     # centre line y -13.5 = centre of the entrance hall (Aras 21:01 UTC)
# changing rooms one place down, waste store beside the passage, the old changing room women joins the entrance hall (Aras 20:54 UTC)
print('check Plant + seed lab',find(0,[-12,-30,-3,-15])['area'],net(0,[[-12,-30,-3,-15]],'ws'))
hall=find(0,[0,-15,6,-9])['area']
for q in ([-12,-30,-3,-15],[0,-18,6,-15],[0,-21,6,-18],[0,-24,6,-21],[0,-15,6,-9]): drop(0,q)
add('Plant + seed lab',0,'controlled',[[-12,-30,-3,-18]],'ws')
add('Waste store',0,'service',[[-12,-18,-3,-14.5]],'w')
add('Changing room women',0,'controlled',[[0,-21,6,-18]],'e')
add('Changing room men',0,'controlled',[[0,-24,6,-21]],'e')
add('Entrance hall',0,'circ',[[0,-18,12,-9]],'')
R[-1]['area']=round(hall+6*3.0+0.075*3,1)     # measured hall + the 6 x 3 m of the old changing room without its walls
print('entrance hall',R[-1]['area'])
# ---- public wing (Aras 15:15 UTC): x 60..66 entrance + core, x 66..87 cafe, WCs, stores, x 87..111 exhibition
for q in ([63,0,78,18],[78,0,81,6],[78,12,81,18],[81,0,93,10.24],[93,10.315,105,11.965],[93,11.965,96,18],[96,11.965,99,18],[99,11.965,102,18],[102,11.965,105,18],[105,11.965,111,15],[105,15,111,18],[93,0,111,9]): drop(0,q)
for q in ([63,0,81,18],[81,9,88.69,18]): drop(1,q)
add('Corridor',0,'circ',[[60,6,82,9]],'w')
add('Entrance hall',0,'calm',[[60,0,72,6]],'ws')
add('Exhibition store',0,'service',[[72,0,82,6]],'s')
add('Stair core',0,'circ',[[60,9,66,16]],'w')
add('Storage',0,'service',[[60,16,66,18]],'wn')
add('WC women',0,'service',[[66,9,71,18]],'n')
add('WC men',0,'service',[[71,9,75,18]],'n')
add('First aid + baby room',0,'calm',[[75,9,78,18]],'n')
add('Security',0,'service',[[78,9,82,11]],'')
add('Storage',0,'service',[[78,11,82,18]],'n')
for f in (0,1):
    s=[r for r in R if r['floor']==f and r['role']=='circ' and any(abs(q[0]-88.69)<.01 and abs(q[2]-93)<.01 for q in r['rects'])]; assert len(s)==1,s; print('old stairs out',f,s[0]['name'],s[0]['rects']); R.remove(s[0])
add('Exhibition',0,'calm',[[82,0,105,18]],'sne')     # 6 m shorter = the 6 m of the wider court (Aras 21:09 UTC)
add('Corridor',1,'circ',[[60,6,84,9]],'w')
add('Stair core',1,'circ',[[60,9,66,16]],'w')
add('Store',1,'service',[[60,16,66,18]],'wn')
add('Library',1,'quiet',[[66,0,84,6]],'s')     # library rooms 3 m shorter (Aras 21:23 UTC)
add('Storage',1,'service',[[60,0,66,6]],'ws')
add('Library working area',1,'quiet',[[66,9,84,18]],'n')
add('Café',1,'calm',[[84,0,95,18]],'sne')     # as long as its terrace (Aras 21:10 UTC)
for o in D['open']:
    if o['rect']==[81,-3,117,0]: o['rect']=[72,-3,87,0]; o['name']='River terrace'
    if o['rect']==[93,0,111,18]: o['rect']=[95,0,105,18]; o['name']='Café roof terrace'
D['void']+=[{'floor':1,'name':'Atrium, open to the roof','rect':[48,9,60,18]},{'floor':1,'name':'Atrium','rect':[48,0,60,6]}]
D['void']=[o for o in D['void'] if o['rect']!=[27,0,30,6]]
D['void']=[o for o in D['void'] if o['rect'] not in ([81,0,93,9],[12,0,24,18])]     # the upper cafe and the terrace cover them
D['open'].append({'floor':1,'name':'Roof terrace','rect':[12,0,24,18]})     # over the conference hall
D['open'].append({'floor':1,'name':'Main terrace','rect':[-12,-30,6,-18],'big':4.0})     # over the ground floor end of the laboratory (Aras 21:04 UTC)
for o in D['open']:
    if o['name']=='Covered yard': o['name']='Entrance atrium, open to the roof'; o['big']=4.0; o['label']=[49,10,59,18]
D['doors']=[d for d in D['doors'] if d['name'] not in ('Conference and teaching','Public entrance')]+[{'name':'Main entrance, education','at':[48.0,7.5],'out':[1,0]},{'name':'Main entrance, public wing','at':[60.0,7.5],'out':[-1,0]},{'name':'Lab, outer side','at':[-12.0,-13.5],'out':[-1,0]}]
D['what']+=' v26: change of Aras, 24 Dec 2026 15:12 UTC (corridor to the covered yard, new core, storage) and 15:15 UTC (public wing: entrance + core, cafe + WCs + stores, exhibition), 15:15:48 UTC (yard open to the roof), 15:24 UTC (upper cafe, so that the bridge leads somewhere), 15:25 UTC (study lounge instead of gallery bridge + notch), 15:26 + 15:27 UTC (door from the lab to its outer long side, through a 1.5 m corridor where he drew it, space from the soil + water lab), 15:29 UTC (old public stairs out on both floors, upper cafe corner as plain rooms with a corridor), 15:33 UTC (ground floor cafe out, corridor on the line of the entrance door), 15:35 UTC (foyer + break lounge in one, janitor room split, inner half to the farmer workshop), 15:37 UTC (building mirrored left to right, as in masterplan 123-son), 19:44 UTC (emergency exit from the stage to the court out), 19:46 UTC (security + storage and the exhibition store where he drew them, line x 82.5; 19:47 UTC main exhibition grows up to that line), 19:51 UTC (upper floor of the public wing: library, library working area, cafe over the full depth, roof terrace; seminar rooms, upper exhibition and cafe kitchen crossed out), 19:52 UTC (roof terrace over the conference hall), 20:54 UTC (lab: changing rooms one place down, waste store beside the passage, entrance hall as one rectangle), 20:57 UTC (public stair core forward to the corridor, storage behind it, lobbies out), 20:58 UTC (storage at the atrium end of the library), 21:01 UTC (lab passage on the centre line of the entrance hall), 21:04 UTC (main terrace over the river end of the laboratory; staff lounge over the old staff terrace, kitchen to the back corner), 21:09 UTC (court between conference and laboratory 12 m wide; exhibition 6 m shorter, so that the building stays 123 m long), 21:10 UTC (cafe and its terrace 9 m each; exhibition terrace out), 21:23 UTC (library rooms 3 m shorter, given to the cafe; every wall line on whole or half metres, cafe 11 m, its terrace 10 m, walls 0.40 and 0.20), 22:47 UTC (court out, the two buildings in one, 111 m long). Areas of v24: calculated from the layout inside these walls. Rooms marked "proposal" are not in the Archicad model yet: area = outline less 0.36 m at outside and 0.075 m at inside walls.'
# staff lounge over the whole river end of the upper laboratory, the old staff terrace closed in (Aras 21:04:57 UTC); kitchen in the back corner, so that the whole front opens to the main terrace
print('check Staff lounge',find(1,[-6,-15,6,-9])['area'],net(1,[[-6,-15,6,-9],[-1.5,-18,6,-15]],'wes'))
drop(1,[-6,-15,6,-9]); drop(1,[-6,-18,-1.5,-15])
add('Staff lounge + recreation',1,'controlled',[[-12,-18,6,-12],[-8,-12,6,-9]],'wes')
R[-1]['label']=[[-8,-18,6,-9]]
add('Staff kitchen',1,'service',[[-12,-12,-8,-9]],'w')
D['open']=[o for o in D['open'] if o['name']!='Staff terrace']
# round sizes: every wall line on a whole metre, on a half one only beside the laboratory passage (Aras 21:23-21:24 UTC "make rooms round numbers on all dimensions")
def size(f,old,new,outer):
    r=find(f,old); r['rects']=[new]; r['area']=net(f,[new],outer); r['changed']=True; print('resize',r['name'],f,new,r['area'])
for f in (0,1):
    size(f,[0,1.8,6,6],[0,2,6,6],'e'); size(f,[0,-2.4,6,1.8],[0,-2,6,2],'e'); size(f,[0,-9,6,-2.4],[0,-9,6,-2],'e')
size(0,[16.5,0,21,6],[17,0,21,6],'s'); size(0,[12,0,16.5,6],[12,0,17,6],'ws')
size(1,[-12,3,-3,10.5],[-12,3,-3,11],'w'); size(1,[-12,10.5,-3,18],[-12,11,-3,18],'wn')
for o in D['open']+D['void']:
    if o['name']=='Deck': o['rect']=[6,-9,12,0]
    if o['rect']==[6,-18,12,-10.5]: o['rect']=[6,-18,12,-9]
D['open']=[o for o in D['open'] if o['rect']!=[111,0,117,9]]     # exhibition terrace out (Aras 21:10 UTC)
# court between conference and laboratory 12 m wide like the entrance atrium: everything from x 12 on moves 6 m away from the laboratory, the public wing is 6 m shorter in return, building 123 m long as before (Aras 21:09 UTC, card "Widen it to 12 m")
far=lambda q:q[0]>=12 and q[1]>=-3
mv=lambda q:[q[0]+6,q[1],q[2]+6,q[3]]
for r in R:
    if far(r['rects'][0]):
        r['rects']=[mv(q) for q in r['rects']]
        if 'label' in r: r['label']=[mv(q) for q in r['label']]
for o in D['open']+D['void']:
    if o['name']=='Court': o['rect']=[6,0,18,18]
    elif o['name']=='Gallery deck': o['rect']=[12,-3,o['rect'][2]+6,0]     # still reaches the deck of the laboratory
    elif far(o['rect']):
        for k in ('rect','label'):
            if k in o: o[k]=mv(o[k])
for d in D['doors']:
    if d['at'][0]>=12 and d['at'][1]>0: d['at'][0]+=6
D['parts']=[[n,a+(6 if n!='Lab' else 0),b+(6 if n=='Education' else 0)] for n,a,b in D['parts']]
# court out, education and public wing stand against the laboratory, building 111 m long (Aras 22:47 UTC "lets get rid of this court", "merge two buildings together"): everything from x 18 on moves 12 m back
mv=lambda q:[q[0]-12,q[1],q[2]-12,q[3]]
for r in R:
    if r['rects'][0][0]>=18:
        r['rects']=[mv(q) for q in r['rects']]
        if 'label' in r: r['label']=[mv(q) for q in r['label']]
D['open']=[o for o in D['open'] if o['name']!='Court']
for o in D['open']+D['void']:
    if o['name']=='Gallery deck': o['rect']=[12,-3,o['rect'][2]-12,0]
    elif o['name']=='Deck': o['rect']=[6,-10.5,12,0]                   # reaches the door of the staff lounge again
    elif o['rect']==[6,-18,12,-9]: o['rect']=[6,-18,12,-10.5]
    elif o['rect'][0]>=18:
        for k in ('rect','label'):
            if k in o: o[k]=mv(o[k])
for d in D['doors']:
    if d['at'][0]>=18: d['at'][0]-=12
D['parts']=[[n,a-12,b-12] if n!='Lab' else [n,-12,6] for n,a,b in D['parts']]
size(1,[-12,3,-3,11],[-12,3,-3,10.5],'w'); size(1,[-12,11,-3,18],[-12,10.5,-3,18],'wn')     # room for the door of the administration
# the two farmer workshops are one room (Aras 22:56 UTC "merge two workshops")
q=[r for r in R if r['name']=='Farmer workshop']; assert sorted(r['rects'][0] for r in q)==[[21,9,27,18],[27,9,36,18]],[r['rects'] for r in q]
R.remove(q[1]); q[0]['rects']=[[21,9,36,18]]; q[0].pop('label',None)
# facade of education to the river shorter by CUT m (Aras 22:56 UTC "shorten the marked facade by taking the space from farmer workshop and lounge and shorten it 12meter")
import sys
CUT=int(sys.argv[1])
if CUT==12:      # lounge and workshop storage out, the janitor room takes the storage behind the core, workshop 6 m
    out=[r for r in R if r['floor']==0 and (r['name'].startswith('Foyer') or r['name']=='Janitor room' or r['rects'][0]==[18,13,21,18])]; assert len(out)==3,[(r['name'],r['rects']) for r in out]
    for r in out: R.remove(r)
mv=lambda q:[q[0]-CUT,q[1],q[2]-CUT,q[3]]
for r in R:
    q=r['rects'][0]
    if r['floor']==0 and r['name']=='Farmer workshop': r['rects']=[[18 if CUT==12 else 21,9,36-CUT,18]]
    elif r['floor']==0 and r['name']=='Corridor' and q[0]==18: r['rects']=[[18,6,42-CUT,9]]
    elif r['floor']==0 and r['name'].startswith('Foyer'): r['rects']=[[18,0,30-CUT,6]]; r.pop('label',None)
    elif q[0]>=18 and not (r['floor']==0 and q[2]==21 and q[1]>=9):
        r['rects']=[mv(q) for q in r['rects']]
        if 'label' in r: r['label']=[mv(q) for q in r['label']]
    if CUT==12 and r['floor']==0 and r['rects'][0]==[24,16,30,18]: r['name']='Janitor room'
D['open']=[o for o in D['open'] if CUT<12 or o['name'] not in ('Gallery deck','Roof terrace')]
for o in D['open']+D['void']:
    if o['name']=='Roof terrace': o['rect']=[6,0,18-CUT,18]; o.pop('label',None)
    elif o['name']=='Gallery deck': o['rect']=[12,-3,24-CUT,0]; o.pop('label',None)
    elif o['rect'][0]>=18:
        for k in ('rect','label'):
            if k in o: o[k]=mv(o[k])
for d in D['doors']:
    if d['at'][0]>=18: d['at'][0]-=CUT
D['parts']=[[n,a-(CUT if n!='Lab' and a>6 else 0),b-(CUT if n!='Lab' else 0)] for n,a,b in D['parts']]
# no two rooms overlap; outline change = the 6 m move, the roof terrace, the upper floor changes
O=json.load(open('kit/Data/zone_plans_n6_v1.json',encoding='utf-8'))['rooms']
for f in (0,1):
    B=[box(*q) for r in R if r['floor']==f for q in r['rects']]; A=[box(*q) for r in O if r['floor']==f for q in r['rects']]
    print(f,'overlap',round(sum(b.area for b in B)-unary_union(B).area,3),'outline change',round(unary_union(A).symmetric_difference(unary_union(B)).area,3))
# areas inside the walls: outside walls 0.40, inside walls 0.20 (v115: 0.36 and 0.15), so that the clear sizes are round to 0.10 m too (Aras 21:24 UTC "4meter or 4.5 meter or 4.3 meter")
JOINT={0:box(105-99.2,0,105-98.9,18),1:box(105-99.2,0,105-98.9,18 if CUT==12 else 0)}      # wall education / laboratory 0.30 (Aras 24 Dec 22:53 UTC, better insulation)
for f in (0,1):
    hull=unary_union([box(*q) for r in R if r['floor']==f for q in r['rects']]).buffer(-0.40,join_style=2)
    for r in [r for r in R if r['floor']==f]:
        g=unary_union([box(*q) for q in r['rects']]).buffer(-0.10,join_style=2); g=g if r['name']=='Bridge' else g.intersection(hull).difference(JOINT[f]); r['area']=round(g.area,1)
        e=sorted({round(v,3) for v in g.exterior.coords.xy[0]}),sorted({round(v,3) for v in g.exterior.coords.xy[1]})
        ok=all(abs(v*10-round(v*10))<1e-6 for k in e for v in k)
        print('clear %-30s %d %5.2f x %5.2f  %6.1f m2%s'%(r['name'],f,e[0][-1]-e[0][0],e[1][-1]-e[1][0],r['area'],'' if ok else '  FLAG not round'))
S=lambda L:{k:round(sum(r['area'] for r in L if r['role']==k),1) for k in ('calm','active','quiet','controlled','circ','service')}
D['before']=S(O); print(S(O),S(R)); print('exhibition',sum(r['area'] for r in O if r['name'] in ('Exhibition','Temporary exhibition')),sum(r['area'] for r in R if r['name'] in ('Exhibition','Temporary exhibition'))); print(round(sum(S(O).values()),1),round(sum(S(R).values()),1))
for r in R:
    for q in r['rects']:
        w,h=q[2]-q[0],q[3]-q[1]; print('size %-30s %d %5.2f x %5.2f%s'%(r['name'],r['floor'],w,h,'' if w%1==0 and h%1==0 else '  half metre' if w%.5==0 and h%.5==0 else '  FLAG not round'))
# mirrored left to right as masterplan 123-son draws the laboratory (tail at its right end, towards the river): x -> 105 - x, the river stays below, north stays as it was
f=lambda q:[105-q[2],q[1],105-q[0],q[3]]
c=lambda q:[round(v,3) for v in f(q)]
for r in R:
    r['rects']=[c(q) for q in r['rects']]
    if 'label' in r: r['label']=[c(q) for q in r['label']]
for o in D['open']+D['void']:
    o['rect']=c(o['rect'])
    if 'label' in o: o['label']=c(o['label'])
for d in D['doors']:
    o=d.get('out') or ((0,1) if d['at'][1]==0 else (1,0)); d['at']=[round(105-d['at'][0],3),d['at'][1]]; d['out']=[-o[0],o[1]]
D['parts']=[[n,105-b,105-a] for n,a,b in D['parts']][::-1]
D['walls']=[{'floor':f,'line':[99,0,99,18]} for f in ((0,1) if CUT==12 else (0,))]
D['legend_x']=15 if CUT==12 else 12; D['x_min']=6+CUT; D['title_up']=8; D['sheet_h']=468     # mm, room for the terrace below the first floor
json.dump(D,open('/tmp/v26_%d.json'%CUT,'w',encoding='utf-8'),indent=0,ensure_ascii=False)
