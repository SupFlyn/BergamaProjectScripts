"""Canopy roofs 2 and 13: today beside the proposal of 29 Dec (mirrored strips, closed roofs over sitting places, half glass half slats over a walking route).
python bergama_canopy_patterns_v3.py OUT 4 7   needs bergama_canopy_patterns_v1 pieces (pat.py, loc.py) beside it, reads build_input_v06"""
import random
from loc import *
s_all=s
SUP=json.load(open(D+'support_list.json'))['supports']
ORG=hx('C46A3C')
# sitting places: centre (grid corner), radius in squares, label
SIT={2:[((5,2),2,'1'),((13,3),2,'2')],13:[((10,3),2,'1'),((5,6),2,'2'),((8,7),1,'3'),((18,4),2,'4')]}
FIX={2:[],13:[('V',2,3,7),('H',2,6,8)]}      # his two marked strips
ROUTE={2:[(7,j) for j in range(1,5)]+[(8,j) for j in range(1,5)],13:[(13,j) for j in range(2,6)]+[(14,j) for j in range(2,6)]}   # walking routes across, between two rows of supports
SEED={2:int(sys.argv[2]) if len(sys.argv)>2 else 1,13:int(sys.argv[3]) if len(sys.argv)>3 else 1}
def cells_of(s): return [(s[1],k) for k in range(s[2],s[3]+1)] if s[0]=='V' else [(k,s[1]) for k in range(s[2],s[3]+1)]
def mk(no):
    c=load(no);dia={}
    for (cx,cy),r,l in SIT[no]:
        for (i,j) in c:
            if abs(i+.5-cx)+abs(j+.5-cy)<=r+.01: dia[(i,j)]=(cx,cy,r)
    X={k for k,v in c.items() if len(v)==4}
    st=[s for s in FIX[no]];cand=[]
    for L in (3,4,5):
        for (i,j) in c:
            for s in (('V',i,j,j+L-1),('H',j,i,i+L-1)):
                q=cells_of(s)
                if all(k in c and k not in dia and k not in ROUTE[no] for k in q) and not(s[0]=='V' and i in {x[0] for x in X}): cand.append(s)
    rnd=random.Random(SEED[no]);rnd.shuffle(cand);n=0;want=.42*len(c)
    used=set(k for s in st for k in cells_of(s))
    for s in cand:
        q=cells_of(s)
        if len(used)>want: break
        ok=True
        for t in st:
            a=set(q);b=set(cells_of(t))
            if t[0]==s[0] and any(abs(x[0]-y[0])+abs(x[1]-y[1])<=1 for x in a for y in b): ok=False
            if t[0]!=s[0] and len(a&b)==0 and False: ok=False
        if ok: st.append(s);used|=set(q)
    out=[]
    for k,v in c.items():
        i,j=k;x=len(v)==4
        if k in dia:
            cx,cy,r=dia[k];ed=abs(abs(i+.5-cx)+abs(j+.5-cy)-r)<.01
            shut=all(t!='sliced' for _,t in v)
            if not ed: out+=[(P,'solid',x) for P,_ in v];continue
            dg='\\' if ((i+.5-cx)*(j+.5-cy)>0) else '/'
            T=[P for P,_ in v] if x else split(i,j,dg)
            for P in T:
                a,b=cen(P);ins=abs(a-cx)+abs(b-cy)<r
                out.append((P,'solid' if ins else ('glazed' if shut or x else 'sliced'),x))
            continue
        if k in ROUTE[no] and not x:
            left=i==ROUTE[no][0][0]
            for P in split(i,j,'/' if left else '\\'):
                low=cen(P)[1]-j<.5; out.append((P,'glazed' if low else 'sliced',x))
            continue
        V=any(s[0]=='V' and k in cells_of(s) for s in st);Hh=any(s[0]=='H' and k in cells_of(s) for s in st)
        for P,t in v:
            Q=[((2*i+1-p[0]) if Hh else p[0],(2*j+1-p[1]) if V else p[1]) for p in P];out.append((Q,t,x))
    return c,out,st,dia
def outline(pg,s,x0,y0,k,H):
    q=cells_of(s);a=min(z[0] for z in q);b=max(z[0] for z in q)+1;u=min(z[1] for z in q);w=max(z[1] for z in q)+1
    pg.draw_rect(fitz.Rect(x0+a*k+2,y0+(H-w)*k+2,x0+b*k-2,y0+(H-u)*k-2),color=ORG,width=2)
if __name__=='__main__':
    O=sys.argv[1];k=36;doc=fitz.open();pg=doc.new_page(width=1520,height=930)
    tx=lambda x,y,t,z=20,b=0,c=INK:pg.insert_text((x,y),t,fontname='hebo' if b else 'helv',fontsize=z,color=c)
    y=30
    for no in (2,13):
        c,out,st,dia=mk(no);H=max(q[1] for q in c)+1;W=max(q[0] for q in c)+1;now=build(c,'now')
        for n,(t,nm) in enumerate(((now,'Canopy %d today'%no),(out,'Canopy %d, proposal'%no))):
            x0=20+n*760;tx(x0,y+20,nm,24,1);draw(pg,t,x0,y+62,k,H)
        x0=780
        for q in SUP:
            if q['canopy']==no and q['type']=='D':
                g=frame(no)(q['x'],q['y'])
                for x1 in (20,780): pg.draw_circle((x1+g[0]*k,y+62+(H-g[1])*k),k*.09,color=None,fill=INK)
                pass
        for s in st: outline(pg,s,x0,y+62,k,H)
        rs=[q for q in ROUTE[no] if q in c];xm=x0+(ROUTE[no][0][0]+1)*k;ya=y+62+(H-max(q[1] for q in rs)-1)*k-22;yb=y+62+(H-(0 if no==2 else min(q[1] for q in rs)))*k+26
        for q in range(int(ya)+12,int(yb)-12,14): pg.draw_line((xm,q),(xm,q+8),color=ORG,width=3)
        for yy,s_ in((ya,1),(yb,-1)): pg.draw_polyline([(xm-8,yy+13*s_),(xm,yy),(xm+8,yy+13*s_)],color=None,fill=ORG,closePath=True)
        for (cx,cy),r,l in SIT[no]:
            p=(x0+cx*k,y+62+(H-cy)*k);pg.draw_circle(p,15,color=ORG,fill=(1,1,1),width=2);tx(p[0]-5.5,p[1]+7,l,20,1)
        if no==13:
            q0=(20+6*0,0)
        for q in s_all:
            if q['canopy']==no and not any('next' in n for n in q['seats']):
                g=frame(no)(*q['centre']);kk=(math.floor(g[0]),math.floor(g[1])); assert not any(t=='sliced' and (math.floor(cen(P)[0]),math.floor(cen(P)[1]))==kk for P,t,_ in out),('seat under slats',no,kk,q['seats'])
        T0,a0=stat(now);T1,a1=stat(out);print(no,round(T0),round(T1),{q:(round(a0[q]),round(a1[q])) for q in a0},'mirrored squares',len({z for s in st for z in cells_of(s)}),'of',len(c),st)
        print('solid roof at places',[(l,round(sum(ar(P)*9 for P,t,_ in out if t=='solid' and abs(cen(P)[0]-cx)+abs(cen(P)[1]-cy)<r))) for (cx,cy),r,l in SIT[no]],'supports inside',[(l,sum(1 for (i,j),v in c.items() if len(v)==4 and abs(i+.5-cx)+abs(j+.5-cy)<=r)) for (cx,cy),r,l in SIT[no]])
        y+=62+H*k+(130 if no==2 else 60)
    yy=880;x=20
    for t,n in(('solid','Solid panel'),('glazed','Glass'),('sliced','Timber slats')):
        r=fitz.Rect(x,yy,x+36,yy+22);pg.draw_rect(r,color=LINE,fill=COL[t],width=1)
        if t=='sliced':
            for q in(5.5,11,16.5): pg.draw_line((x,yy+q),(x+36,yy+q),color=WOOD,width=1.2)
        tx(x+46,yy+18,n);x+=210
    pg.draw_circle((x+8,yy+11),4.5,color=None,fill=INK);tx(x+24,yy+18,'Support, unchanged');x+=250
    pg.draw_rect(fitz.Rect(x,yy,x+36,yy+22),color=ORG,width=2);tx(x+46,yy+18,'Mirrored strip');x+=210
    pg.draw_circle((x+11,yy+11),13,color=ORG,fill=(1,1,1),width=2);tx(x+34,yy+18,'Closed roof over a sitting place');x+=0
    pg.draw_line((20,yy-26),(56,yy-26),color=ORG,width=3);tx(66,yy-19,'Walking route, proposed: half glass, half slats')
    tx(780,322,'1, 2  Benches round the supports',20)
    tx(780,806,'1, 2, 3  Tables and chairs in the plan     4  Proposed sitting place',20)
    # page 2: the same roofs without marks
    p2=doc.new_page(width=1520,height=760);y=30
    for no in (2,13):
        c,out,st,dia=mk(no);H=max(q[1] for q in c)+1
        for n,(t,nm) in enumerate(((build(c,'now'),'Canopy %d today'%no),(out,'Canopy %d, proposal'%no))):
            p2.insert_text((20+n*760,y+20),nm,fontname='hebo',fontsize=24,color=INK);draw(p2,t,20+n*760,y+44,k,H)
            for q in SUP:
                if q['canopy']==no and q['type']=='D':
                    g=frame(no)(q['x'],q['y']);p2.draw_circle((20+n*760+g[0]*k,y+44+(H-g[1])*k),k*.09,color=None,fill=INK)
        y+=44+H*k+60
    p2.get_pixmap(dpi=100).save(O+'/canopy_patterns_v3_clean.png')
    doc.save(O+'/canopy_patterns_v3.pdf');doc[0].get_pixmap(dpi=100).save(O+'/canopy_patterns_v3.png')
