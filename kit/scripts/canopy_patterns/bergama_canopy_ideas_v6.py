"""bergama_canopy_ideas_v6.py (29 Dec 2026): six different ideas for the canopy roofs, all on canopy 13. python bergama_canopy_ideas_v6.py OUT"""
import bergama_canopy_patterns_v5 as r8
from bergama_canopy_patterns_v5 import *
r8.COL=COL=dict(COL); COL['solid']=tuple(v/255 for v in(0x8E,0x8F,0x8A));COL['sliced']=tuple(v/255 for v in(0xE3,0xD2,0xBD));COL['glazed']=tuple(v/255 for v in(0xDD,0xE8,0xEE))
r8.WOOD=tuple(v/255 for v in(0xB9,0x90,0x66)); r8.LINE=tuple(v/255 for v in(0x5A,0x5B,0x58))
S,G,L='solid','glazed','sliced';HT=[tuple(h) for h in r8.HJ['13']['hearts'][:3]]
def make(c,St,f):
    out=[]
    for (i,j),v in c.items():
        q=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)];m=(i+.5,j+.5);T4=[[m,q[n],q[(n+1)%4]] for n in range(4)];t=[f(*cen(P)) for P in T4]
        if (i,j) in St: t=[G if z==L else z for z in t]
        if len(v)==4: out+=[(P,z,True) for P,z in zip(T4,t)];continue
        A=(t[0]==t[1])+(t[2]==t[3]);B=(t[1]==t[2])+(t[3]==t[0])
        out+=[([q[0],q[1],q[2]],t[0],False),([q[2],q[3],q[0]],t[2],False)] if A>=B else [([q[1],q[2],q[3]],t[1],False),([q[3],q[0],q[1]],t[3],False)]
    return out
BAY=[[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]]
def fade(x,y):
    i,j=int(x),int(y);d=min(math.hypot(i+.5-a,j+.5-b) for a,b in HT+[(17,5)]);v=1.0-d/5.2;low=(x-i)+(y-j)<1
    b=(BAY[j%4][i%4]+.5)/16
    if v>.70: return S
    if low: return S if v>b*.75+.12 else L
    return G if v>b*.4+.18 else L
def ribbon(x,y):
    P=[(0,3),(3,6),(8,6),(12,2),(17,7),(20,4)]
    f=next(a[1]+(b[1]-a[1])*(x-a[0])/(b[0]-a[0]) for a,b in zip(P,P[1:]) if a[0]<=x<=b[0]);d=y-f
    return S if -1<d<1 else G if d>=1 else (G if d>-2 else L)
def pin(x,y):
    for n,(a,b) in enumerate([(2,5),(8,2),(8,6),(12,4),(17,5)]):
        dx,dy=x-a,y-b
        if max(abs(dx),abs(dy))<2:
            k=int((math.degrees(math.atan2(dy,dx))%360)//45)+n
            return S if k%2 else G
    return L
def sails(x,y):
    y=max(y-1,.05);r=math.floor(y/4);yy=y-4*r;u=(x+1+(4 if r%2 else 0))%8;up=yy<4-abs(u-4);n=math.floor((x+1+(4 if r%2 else 0))/8)
    if up: return S if (n+r)%2==1 or r else G
    k=math.floor((x+1+(4 if r%2 else 0)+4)/8);return L if (k+r)%2==0 else G
def carpet(x,y):
    c=min([(4,6),(11,4),(17,5)],key=lambda h:abs(x-h[0])+abs(y-h[1]));dx,dy=abs(x-c[0]),abs(y-c[1]);a,b=int(dx),int(dy);d=dx+dy;t=a+b
    if d<1: return L
    if d<2: return S
    if d<3: return S if t==2 else G                 # teeth
    if d<4: return G if t==3 else L
    if d<5: return L if t==4 else S if t==3 else L
    return L
def grow(x,y):
    n,x0=(1,0) if x<4 else (2,4) if x<12 else (4,12);u,v=(x-x0)%n,y%n
    if u+v<n: return S
    return G if (int((x-x0)//n)+int(y//n))%2==0 else L
I=[('A','Fading leaves',fade),('B','Folding ribbon',ribbon),('C','Windmills',pin),('D','Big sails',sails),('E','Bergama carpet',carpet),('F','Growing triangles',grow)]
if __name__=='__main__':
    no=13;c=load(no);St=seatset(no);doc=fitz.open();doc.new_page(width=1600,height=1120);pg=doc[0];k=36
    for n,(a,t,f) in enumerate(I):
        x,y=30+(n%2)*800,20+(n//2)*365;o=make(c,St,f);T,s=stat(o);print(a,t,{q:round(100*z/T) for q,z in s.items()})
        pg.insert_text((x,y+24),a,fontname='hebo',fontsize=26,color=INK);pg.insert_text((x+34,y+24),t,fontname='helv',fontsize=22,color=INK)
        show(pg,o,x,y+40,k,8,.8);dots(pg,no,c,x,y+40,k,8)
    x=30
    for t,u in ((S,'Solid'),(G,'Glass'),(L,'Timber slats')):
        pg.draw_rect(fitz.Rect(x,1086,x+34,1106),color=r8.LINE,fill=COL[t],width=1)
        if t==L:
            for q in (5,10,15): pg.draw_line((x,1086+q),(x+34,1086+q),color=r8.WOOD,width=1)
        pg.insert_text((x+44,1102),u,fontname='helv',fontsize=17,color=INK);x+=150
    pg.draw_circle((x+8,1096),4,color=None,fill=INK);pg.insert_text((x+22,1102),'Support',fontname='helv',fontsize=17,color=INK)
    O=sys.argv[1]
    doc.save(O+'/canopy_ideas_v6.pdf');doc[0].get_pixmap(dpi=100).save(O+'/canopy_ideas_v6.png')
