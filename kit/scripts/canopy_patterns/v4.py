from loc import *
def xs(c): return sorted({k[0] for k,v in c.items() if len(v)==4})
def seatset(no):
    f=frame(no);o=set()
    for q in s:
        if q['canopy']==no and not any('next' in n for n in q['seats']):
            g=f(*q['centre']);o.add((math.floor(g[0]),math.floor(g[1])))
    return o
def orient(c,no,mode,ax):
    """(sx,sy) of every square: the side its first triangle looks to (+1 right/up)"""
    X=xs(c);x0=X[0]%3;o={}
    for (i,j) in c:
        b=(i-x0-1)//3                      # bay number: the two squares between two support lines
        if mode=='bay': sx=-1 if b%2 else 1; sy=1
        if mode=='bayrow': sx=-1 if b%2 else 1; sy=-1 if ((j-ax)//3)%2 else 1
        if mode=='pair': sx=1 if (i-x0)%3==1 else -1; sy=-1 if b%2 else 1     # the two squares of a bay mirror each other; next bay upside down
        if mode=='pairrow': sx=1 if (i-x0)%3==1 else -1; sy=-1 if (j-ax)%2 else 1
        o[(i,j)]=(sx,sy)
    return o
def tris(i,j,sx,sy):
    """inner triangle (its right angle in the corner sx,sy) and the outer one"""
    cx=i+(sx+1)/2;cy=j+(sy+1)/2;ox=i+(1-sx)/2;oy=j+(1-sy)/2
    return [(cx,cy),(ox,cy),(cx,oy)],[(ox,oy),(ox,cy),(cx,oy)]
def roof(no,mode,ax,level):
    c=load(no);S=seatset(no);o=orient(c,no,mode,ax);out=[]
    for k,v in c.items():
        i,j=k;x=len(v)==4;L=level(k,k in S,x);sx,sy=o[k]
        a,b={0:('solid','solid'),1:('solid','glazed'),2:('glazed','sliced'),3:('solid','sliced')}[L]
        if k in S and b=='sliced': b='glazed'
        if x:
            for P,_ in v:
                m=cen(P);dx=m[0]-i-.5;dy=m[1]-j-.5
                out.append((P,a if (dx*sx+dy*sy)>0 else b,True))
        else:
            p,q=tris(i,j,sx,sy);out+=[(p,a,False),(q,b,False)]
    return c,out
if __name__=='__main__':
    k=20;doc=fitz.open();pg=doc.new_page(width=900,height=1000)
    y=10
    for mode in ('bay','bayrow','pair','pairrow'):
        x=10
        for no in (2,13):
            c,out=roof(no,mode,2 if no==2 else 1,lambda q,st,x:1 if st else 3);H=max(q[1] for q in c)+1
            pg.insert_text((x,y+14),'%d %s'%(no,mode),fontsize=12);draw(pg,out,x,y+20,k,H);T,a=stat(out);print(no,mode,{q:round(z) for q,z in a.items()});x+=430
        y+=215
    pg.get_pixmap(dpi=150).save('v4.png')
