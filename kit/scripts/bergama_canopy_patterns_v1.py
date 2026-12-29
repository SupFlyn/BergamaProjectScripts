"""Canopy roof patterns in plan: today and three mirrored versions. Reads canopy_roofs.json (build_input_v06). Use: python3 bergama_canopy_patterns_v1.py OUT_FOLDER"""
import json,math,sys
from collections import Counter,defaultdict
import fitz
D='/mnt/project-files/archicad_rebuild_2026-12-25/canopies/build_input_v06/'
d=json.load(open(D+'canopy_roofs.json'))
def hx(h): return tuple(int(h[i:i+2],16)/255 for i in(0,2,4))
COL={'solid':hx('B4B4B4'),'glazed':hx('D5E0E6'),'sliced':hx('FFFFFF')}
LINE=hx('7B7C79');WOOD=hx('B08A5E');INK=hx('171614')
def ar(p): return abs(sum(p[i][0]*p[(i+1)%len(p)][1]-p[(i+1)%len(p)][0]*p[i][1] for i in range(len(p))))/2
def load(no):
    c=[c for c in d['canopies'] if c['canopy']==no][0];u=c['u'];v=(-u[1],u[0]);n=c['nodes']
    L=[(p[0]*u[0]+p[1]*u[1],p[0]*v[0]+p[1]*v[1]) for p in n]
    o=L[c['panels'][0]['nodes'][1]]
    G=[((a-o[0])/3,(b-o[1])/3) for a,b in L]
    mi=min(round(g[0]*2)/2 for g in G);mj=min(round(g[1]*2)/2 for g in G)
    G=[(round((a-mi)*2)/2,round((b-mj)*2)/2) for a,b in G]
    cells=defaultdict(list)
    for p in c['panels']:
        P=[G[k] for k in p['nodes']]
        cells[(math.floor(sum(q[0] for q in P)/3),math.floor(sum(q[1] for q in P)/3))].append((P,p['type']))
    return cells
def split(i,j,dg):
    a,b,c,e=(i,j),(i+1,j),(i+1,j+1),(i,j+1)
    return [[a,b,c],[a,c,e]] if dg=='/' else [[a,b,e],[b,c,e]]
def cen(P): return sum(p[0] for p in P)/3,sum(p[1] for p in P)/3
def shape_inside(kind,x,y,xc,yc):
    """is a point in the solid (merged) figure; every border lies on a grid line or a 45 degree line through grid corners"""
    if kind=='zig':            # rows mirrored: zigzag bands two rows high
        yy=y%2; t=yy if yy<1 else 2-yy
        return ((x-xc-t)%3)<1.5 if False else ((x-xc+t)%3)<1
    if kind=='dia':            # diamonds of 2 x 2 squares between the columns
        u=(x-xc)%3; w=(y-yc)%2
        return abs(u-2)+abs(w-1)<1
    if kind=='big':            # large diamonds over several bays, one figure nested in the next
        P=12; u=abs(((x-xc)%P)-P/2); w=abs(y-yc); r=u+w
        return (r%4)<2
def build(cells,kind):
    out=[]
    if kind=='now': return [(P,t,len(v)==4) for v in cells.values() for P,t in v]
    X=[k for k,v in cells.items() if len(v)==4]; xc=Counter(k[0]%3 for k in X).most_common(1)[0][0]
    H=max(k[1] for k in cells)+1; yc=H//2
    for (i,j),v in cells.items():
        shut=all(t!='sliced' for _,t in v); isX=len(v)==4
        if isX: T=[P for P,_ in v]
        else:
            best=None
            for dg in ('\\','/'):
                T=split(i,j,dg);s=[shape_inside(kind,*cen(P),xc,yc) for P in T]
                # does the border run along this diagonal? test points close to the corners as well
                ok=0
                for P,q in zip(T,s):
                    cx,cy=cen(P)
                    ok+=sum(shape_inside(kind,cx+(p[0]-cx)*.9,cy+(p[1]-cy)*.9,xc,yc)==q for p in P)
                pref=(dg=='/')==(((i-xc)//1+j)%2==0)
                if best is None or (ok,pref)>best[0]: best=((ok,pref),T)
            T=best[1]
        for P in T:
            ins=shape_inside(kind,*cen(P),xc,yc)
            out.append((P,'solid' if ins else ('glazed' if (shut or isX) else 'sliced'),isX))
    return out
class SH:
    def __init__(s,pg): s.s=pg.new_shape()
    def draw_polyline(s,p,color=None,fill=None,closePath=False): s.s.draw_polyline(p);s.s.finish(color=color,fill=fill,closePath=closePath,width=0)
    def draw_line(s,a,b,color,width): s.s.draw_line(a,b);s.s.finish(color=color,width=width,lineCap=1)
    def draw_circle(s,c,r,color,fill): s.s.draw_circle(c,r);s.s.finish(color=color,fill=fill,width=0)
def draw(page,tri,x0,y0,s,H):
    pg=SH(page);f=lambda p:fitz.Point(x0+p[0]*s,y0+(H-p[1])*s)
    for P,t,x in tri:
        pg.draw_polyline([f(p) for p in P],color=None,fill=COL[t],closePath=True)
        if t=='sliced':
            # slats along the canopy, 0.6 m apart in the drawing
            for k in range(1,5):
                yy=min(p[1] for p in P)+k/5;xs=[]
                for a,b in ((P[0],P[1]),(P[1],P[2]),(P[2],P[0])):
                    if (a[1]-yy)*(b[1]-yy)<0: xs.append(a[0]+(b[0]-a[0])*(yy-a[1])/(b[1]-a[1]))
                if len(xs)==2: pg.draw_line(f((xs[0],yy)),f((xs[1],yy)),color=WOOD,width=s*.035)
    E={}
    for P,t,x in tri:
        for a,b in ((P[0],P[1]),(P[1],P[2]),(P[2],P[0])):
            E.setdefault(tuple(sorted((a,b))),[]).append(t)
    for (a,b),t in E.items():
        thin=len(t)==2 and t[0]==t[1]
        pg.draw_line(f(a),f(b),color=LINE if not thin else hx('C9C9C6') if t[0]=='solid' else hx('B9C2C6') if t[0]=='glazed' else LINE,width=s*(.05 if not thin else .025))
    for (a,b),t in E.items():
        if len(t)==1: pg.draw_line(f(a),f(b),color=INK,width=s*.07)
    for q in {tuple(cen4) for cen4 in [max(P,key=lambda p:(p[0]%1==.5)) for P,t,x in tri if x]}:
        pg.draw_circle(f(q),s*.09,color=None,fill=INK)
    pg.s.commit()
def stat(tri):
    A=Counter()
    for P,t,_ in tri: A[t]+=ar(P)*9
    T=sum(A.values());return T,{k:A[k] for k in('solid','glazed','sliced')}
K=[('now','Today'),('zig','Zigzag bands'),('dia','Diamonds between the columns'),('big','Large diamonds')]
out=sys.argv[1]
import os
tot={};flip={}
for k,_ in K:
    S=Counter();fl=0
    for no in range(1,15):
        c=load(no);b=build(c,k);T,a=stat(b);S.update(a);S['T']+=T
        if k!='now':
            # squares of two panels whose diagonal turns
            old={frozenset(map(tuple,P)) for v in c.values() for P,t in v if len(v)==2};new={frozenset(map(tuple,P)) for P,t,x in b if not x}
            fl+=len(new-old)//2
            # seat squares stay closed, same outline
            shut={q for q,v in c.items() if all(t!='sliced' for _,t in v)}
            for P,t,x in b:
                q=(math.floor(cen(P)[0]),math.floor(cen(P)[1])); assert not(q in shut and t=='sliced')
    assert abs(S['T']-7389)<5,S
    print(k,{q:round(v) for q,v in S.items()},'closed',round(S['solid']+S['glazed']),'squares turned',fl)
def key(pg,x,y):
    for t,n in(('solid','Solid panel'),('glazed','Glass'),('sliced','Timber slats')):
        r=fitz.Rect(x,y,x+26,y+16);pg.draw_rect(r,color=LINE,fill=COL[t],width=.7)
        if t=='sliced':
            for q in(4,8,12): pg.draw_line((x,y+q),(x+26,y+q),color=WOOD,width=.9)
        pg.insert_text((x+34,y+13),n,fontname='helv',fontsize=14,color=INK);x+=160
    pg.draw_circle((x+6,y+8),3,color=None,fill=INK);pg.insert_text((x+18,y+13),'Support, unchanged',fontname='helv',fontsize=14,color=INK)
doc=fitz.open();s=22;c2=load(2);c13=load(13)
pg=doc.new_page(width=1000,height=4*235+70)
for r,(k,n) in enumerate(K):
    y=36+r*235;pg.insert_text((30,y),n,fontname='hebo',fontsize=20,color=INK)
    draw(pg,build(c2,k),30,y+16,s,5);draw(pg,build(c13,k),500,y+16,s,8)
key(pg,30,4*235+34)
doc.save(out+'/canopy_patterns_v1.pdf');pg.get_pixmap(dpi=144).save(out+'/canopy_patterns_v1.png')
for k,n in K[1:]:
    e=fitz.open();p=e.new_page(width=900,height=790);draw(p,build(c2,k),40,30,42,5);draw(p,build(c13,k),30,290,42,8);key(p,60,730)
    p.get_pixmap(dpi=120).save(f'{out}/pattern_{k}.png')
