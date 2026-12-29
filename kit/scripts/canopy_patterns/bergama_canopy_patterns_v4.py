"""bergama_canopy_patterns_v4.py (29 Dec 2026): canopy roofs by four rules, canopies 2 and 13 (Aras: "do such rules", "singular ones can flip aswell").
python bergama_canopy_patterns_v4.py OUT      needs pat.py, loc.py, v4.py beside it; reads build_input_v06 and tables_by_bay.json (kept with the project files, beside the script)"""
from v4 import *
TAB={int(a):{int(b):tuple(q) for b,q in v.items()} for a,v in json.load(open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)),"tables_by_bay.json"))).items()}   # canopy, bay number, table group under it (grid corner)
FIRST={2:0,13:0}
def bays(c):
    x0=xs(c)[0]%3;B=defaultdict(set)
    for (i,j),v in c.items():
        if len(v)==2: B[(i-x0-1)//3].add((i,j))
    return x0,B
def diamonds(no,c):
    """one diamond in every bay that is two squares wide: over the tables, else one row further than in the bay before, turning at the edges"""
    x0,B=bays(c);out={};last=None;step=1
    for b in sorted(B):
        i=x0+1+3*b
        if b in TAB.get(no,{}): out[b]=TAB[no][b][1];last=out[b];continue
        ok=[j for j in range(1,12) if all((ii,jj) in B[b] for ii in(i,i+1) for jj in(j-1,j))]
        if not ok: continue
        want=ok[len(ok)//2] if last is None else last+step
        if want not in ok:
            step=-step;want=last+step if last is not None else ok[0]
            if want not in ok: want=min(ok,key=lambda j:abs(j-want))
        out[b]=want;last=want
    return out
def roof6(no,dia=True):
    c=load(no);S=seatset(no);x0,B=bays(c);D_=diamonds(no,c) if dia else {};out=[]
    for (i,j),v in c.items():
        if len(v)==4: out+=[(P,'glazed',True) for P,_ in v];continue
        b=(i-x0-1)//3;sx=1 if (i-x0)%3==1 else -1;rest=(b+FIRST.get(no,0))%2==0;sy=-1 if rest else 1;jc=D_.get(b);tab=b in TAB.get(no,{})
        a='solid' if rest else 'glazed';o='sliced'
        if jc is not None and j in(jc-1,jc):
            sy=1 if j<jc else -1
            if tab: a,o='solid','glazed'
        if (i,j) in S: o='glazed'
        p,q=tris(i,j,sx,sy);out+=[(p,a,False),(q,o,False)]
    for P,t,x in out:
        kk=(math.floor(cen(P)[0]),math.floor(cen(P)[1]));assert not(kk in S and t=='sliced')
    return c,out
def dots(pg,no,x0,y0,k,H):
    for q in json.load(open(D+'support_list.json'))['supports']:
        if q['canopy']==no and q['type']=='D':
            g=frame(no)(q['x'],q['y']);pg.draw_circle((x0+g[0]*k,y0+(H-g[1])*k),k*.09,color=None,fill=INK)
def mini(pg,x,y,k,rows,cols,f):
    """small picture: columns 'X' = support square, 'L','R' = the two squares of a bay"""
    t=[]
    for i,ch in enumerate(cols):
        for j in range(rows):
            if ch=='X': m=(i+.5,j+.5);q=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)];t+=[([m,q[n],q[(n+1)%4]],'glazed',True) for n in range(4)]
            else:
                a,o,sy=f(i,j);p,q=tris(i,j,1 if ch=='L' else -1,sy);t+=[(p,a,False),(q,o,False)]
    draw(pg,t,x,y,k,rows)
if __name__=='__main__':
    O=sys.argv[1];doc=fitz.open();pg=doc.new_page(width=1600,height=850);k=46
    tx=lambda x,y,t,z=20,b=0,c=INK:pg.insert_text((x,y),t,fontname='hebo' if b else 'helv',fontsize=z,color=c)
    y=30
    for no in(2,13):
        c,out=roof6(no);H=max(q[1] for q in c)+1;tx(30,y+20,'Canopy %d'%no,26,1);draw(pg,out,30,y+44,k,H);dots(pg,no,30,y+44,k,H)
        n=build(c,'now');xx=1010 if no==2 else 1310;tx(xx,692,'Canopy %d today'%no,18,1);draw(pg,n,xx,706,14,H);dots(pg,no,xx,706,14,H)
        T,a=stat(n);T,b=stat(out);print(no,'today',{q:round(z) for q,z in a.items()},'closed %',round(100*(T-a['sliced'])/T),'| new',{q:round(z) for q,z in b.items()},'closed %',round(100*(T-b['sliced'])/T),diamonds(no,c))
        tx(30+300,y+20,'closed roof %d %%, today %d %%'%(round(100*(T-b['sliced'])/T),round(100*(T-a['sliced'])/T)),18,0,LINE)
        y+=44+H*k+50
    g=lambda a,o,sy:(lambda i,j:(a,o,sy))
    m=26;X1,X2=1010,1310
    tx(X1,50,'1  Mirror',20,1);mini(pg,X1,64,m,3,'XLRX',g('solid','sliced',-1));tx(X1,168,'Two squares mirror',17);tx(X1,190,'into one triangle',17)
    tx(X2,50,'2  Turn',20,1);mini(pg,X2,64,m,3,'XLRXLRX',lambda i,j:('solid','sliced',-1 if i<3 else 1));tx(X2,168,'The next bay stands',17);tx(X2,190,'upside down',17)
    tx(X1,260,'3  Use',20,1);mini(pg,X1,274,m,3,'XLRXLRX',lambda i,j:('solid','sliced',-1) if i<3 else ('glazed','sliced',1));tx(X1,378,'Solid: resting',17);tx(X1,400,'Glass: walking through',17)
    tx(X2,260,'4  Single flip',20,1);mini(pg,X2,274,m,3,'XLRXLRX',lambda i,j:(('solid','sliced',1 if j==0 else -1) if i<3 else ('glazed','sliced',-1 if j==2 else 1)));tx(X2,378,'One pair per bay flips',17);tx(X2,400,'to a diamond, over tables first',17)
    yy=470
    for t,n in(('solid','Solid panel'),('glazed','Glass'),('sliced','Timber slats')):
        r=fitz.Rect(X1,yy,X1+36,yy+22);pg.draw_rect(r,color=LINE,fill=COL[t],width=1)
        if t=='sliced':
            for q in(5.5,11,16.5): pg.draw_line((X1,yy+q),(X1+36,yy+q),color=WOOD,width=1.2)
        tx(X1+48,yy+17,n,17);yy+=34
    pg.draw_circle((X1+18,yy+11),4.5,color=None,fill=INK);tx(X1+48,yy+17,'Support, unchanged',17)
    doc.save(O+'/canopy_patterns_v4.pdf');doc[0].get_pixmap(dpi=100).save(O+'/canopy_patterns_v4.png')
