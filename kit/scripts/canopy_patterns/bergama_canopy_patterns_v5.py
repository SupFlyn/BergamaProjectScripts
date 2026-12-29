"""bergama_canopy_patterns_v5.py (29 Dec 2026): one large figure per canopy (Aras: "those canopies can evolve into greater upper level patterns", "you can rewrite some rules").
python bergama_canopy_patterns_v5.py OUT      needs pat.py, loc.py, v4.py, hearts.json beside it (hearts.json stays with the project files)
Rule: a heart (grid corner) over every sitting place; rings of whole squares run outwards from it, |dx| + |dy|; where two hearts meet the rings fold. Every edge is a square's side or diagonal, so the frame does not change."""
from v4 import *
import os
HJ=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'hearts.json')))
N={'S':'solid','G':'glazed','L':'sliced'}
def field(c,S,hearts,seq):
    out=[]
    dist=lambda p:min(abs(p[0]-h[0])+abs(p[1]-h[1]) for h in hearts)
    typ=lambda p:N[seq[min(int(dist(p)+1e-9),len(seq)-1)]]
    for (i,j),v in c.items():
        q=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)];m=(i+.5,j+.5);T4=[[m,q[n],q[(n+1)%4]] for n in range(4)];t=[typ(cen(P)) for P in T4]
        if (i,j) in S: t=['glazed' if z=='sliced' else z for z in t]           # never slats over a seat
        if len(v)==4: out+=[(P,z,True) for P,z in zip(T4,t)];continue
        A=(t[0]==t[1])+(t[2]==t[3]);B=(t[1]==t[2])+(t[3]==t[0])
        out+=[([q[0],q[1],q[2]],t[0],False),([q[2],q[3],q[0]],t[2],False)] if A>=B else [([q[1],q[2],q[3]],t[1],False),([q[3],q[0],q[1]],t[3],False)]
    return out
def roof(no):
    c=load(no);h=HJ[str(no)];S=seatset(no);out=field(c,S,h['hearts'],h['rings'])
    for P,t,x in out: assert not((math.floor(cen(P)[0]),math.floor(cen(P)[1])) in S and t=='sliced')
    return c,out
def show(pg,tri,x0,y0,k,H,w=1):
    """panels, thin joints, strong edge only where the panel type changes"""
    s=pg.new_shape();px=lambda p:fitz.Point(x0+p[0]*k,y0+(H-p[1])*k);E=defaultdict(list)
    for P,t,x in tri:
        s.draw_polyline([px(p) for p in P]);s.finish(color=None,fill=COL[t],closePath=True)
        for a,b in zip(P,P[1:]+P[:1]): E[tuple(sorted((tuple(a),tuple(b))))].append(t)
    n=6
    for P,t,x in tri:
        if t!='sliced': continue
        lo,hi=min(p[1] for p in P),max(p[1] for p in P)
        for m in range(int(lo*n)-1,int(hi*n)+2):
            y=(m+.5)/n
            if not lo<y<hi: continue
            xs_=[a[0]+(b[0]-a[0])*(y-a[1])/(b[1]-a[1]) for a,b in zip(P,P[1:]+P[:1]) if (a[1]-y)*(b[1]-y)<0]
            if len(xs_)>1: s.draw_line(px((min(xs_),y)),px((max(xs_),y)))
    s.finish(color=WOOD,width=.032*k*w,closePath=False)
    for (a,b),v in E.items():
        if len(v)==2 and v[0]==v[1]: s.draw_line(px(a),px(b))
    s.finish(color=(.66,.70,.72),width=.010*k*w,closePath=False)
    for (a,b),v in E.items():
        if len(v)==2 and v[0]!=v[1]: s.draw_line(px(a),px(b))
    s.finish(color=LINE,width=.035*k*w,lineCap=1,closePath=False)
    for (a,b),v in E.items():
        if len(v)==1: s.draw_line(px(a),px(b))
    s.finish(color=INK,width=.065*k*w,lineCap=1,closePath=False);s.commit()
def dots(pg,no,c,x0,y0,k,H):
    s=pg.new_shape()
    for (i,j),v in c.items():
        if len(v)==4: s.draw_circle((x0+(i+.5)*k,y0+(H-j-.5)*k),k*.08)
    f=frame(no)
    for q in json.load(open(D+'support_list.json'))['supports']:
        if q['canopy']==no and q['type']=='D': g=f(q['x'],q['y']);s.draw_circle((x0+g[0]*k,y0+(H-g[1])*k),k*.08)
    s.finish(color=None,fill=INK);s.commit()
if __name__=='__main__':
    O=sys.argv[1];doc=fitz.open();doc.new_page(width=1600,height=850);pg=doc[0];k=48
    tx=lambda x,y,t,z=20,b=0,c=INK:pg.insert_text((x,y),t,fontname='hebo' if b else 'helv',fontsize=z,color=c)
    y=24
    for no in(2,13):
        c,out=roof(no);H=max(q[1] for q in c)+1;tx(30,y+20,'Canopy %d'%no,26,1);show(pg,out,30,y+40,k,H);dots(pg,no,c,30,y+40,k,H)
        T,a=stat(out);print(no,{q:round(z) for q,z in a.items()},'closed',round(100*(T-a['sliced'])/T));tx(190,y+20,'%d %% solid, %d %% glass, %d %% timber slats'%tuple(round(100*a[q]/T) for q in('solid','glazed','sliced')),18,0,LINE);y+=40+H*k+44
    X=1070;g={(i,j):[0,0] for i in range(10) for j in range(6)};sq=HJ['13']['rings']
    def mini(x,y,w,h,he,seq,k=20): show(pg,field({(i,j):[0,0] for i in range(w) for j in range(h)},set(),he,seq),x,y,k,h,1.1)
    P=[('1  Hearts where people stay',[(4,3)],'SS'+'G'*20,8,'Closed diamond, every table gets one'),
       ('2  Rings run outwards',[(4,3)],sq,8,'Glass, slats, glass, solid'),
       ('3  Rings meet and fold',[(4,3),(14,3)],sq,18,'One figure over the whole canopy')]
    yy=44
    for t,h,s,w,u in P: tx(X,yy,t,20,1);mini(X,yy+14,w,6,h,s);tx(X,yy+158,u,17);yy+=202
    for n,(t,u) in enumerate((('solid','Solid panel'),('glazed','Glass'),('sliced','Timber slats'))):
        r=fitz.Rect(X+(n%2)*220,yy+(n//2)*36,X+(n%2)*220+36,yy+(n//2)*36+22);pg.draw_rect(r,color=LINE,fill=COL[t],width=1)
        if t=='sliced':
            for q in(5.5,11,16.5): pg.draw_line((r.x0,r.y0+q),(r.x1,r.y0+q),color=WOOD,width=1.2)
        tx(r.x1+12,r.y0+17,u,17)
    pg.draw_circle((X+238,yy+47),4.5,color=None,fill=INK);tx(X+268,yy+53,'Support',17)
    doc.save(O+'/canopy_patterns_v5.pdf');doc[0].get_pixmap(dpi=100).save(O+'/canopy_patterns_v5.png')
