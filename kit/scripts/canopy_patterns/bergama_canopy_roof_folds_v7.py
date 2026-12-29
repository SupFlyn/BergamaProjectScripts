"""bergama_canopy_roof_folds_v7.py (29 Dec 2026): canopy 13 in the fold rhythm of the N6 roof, after Aras's pick of "Big sails" and "Growing triangles" ("so they kinda hints to our roofs").
python bergama_canopy_roof_folds_v7.py OUT      needs bergama_canopy_ideas_v6.py and its files beside it"""
from bergama_canopy_ideas_v6 import *
M=[0,25,55,76,94,103,116]                     # m, folds of the N6 roof (v23), our_roofs/our_roofs.json
F=[0,4,9,13,16,18,20]                         # the same at half size, on the 3 m grid; ridges at 0, 9, 16
OFF=[0,0,1,1,0,0]
def bay(x):
    n=max(k for k in range(6) if F[k]<=x or k==0);w=F[n+1]-F[n]
    return n,w,(F[n+1]-x if n%2 else x-F[n])  # number, width, distance from the ridge
def sails(x,y):                               # sails lean on the ridges, as big as the bay is wide
    n,w,t=bay(x);return S if t<w-(y-OFF[n])%w else G if n%2 else L
def slopes(x,y):                              # one slope closed, the next one light, as the sun shows the roof
    n,w,t=bay(x);return S if n%2 else G if t<(y-(0,0,3,0,0,0)[n])%w else L
def line(x,y):                                # the roof's front edge, up to the ridge and down to the valley, repeated as bands
    n,w,t=bay(x);p=[4,0,5,1,4,2,4];d=y-3-p[n]-(p[n+1]-p[n])*(x-F[n])/w
    return G if d>2 else S if d>0 else G if d>-1 else L if d>-3 else S
if __name__=='__main__':
    c=load(13);St=seatset(13);W,HH=1000,1640;doc=fitz.open();pg=doc.new_page(width=W,height=HH);k=46;x0=40
    lite=(.85,.85,.82);T=lambda x,y,t,b=0,s=22:pg.insert_text((x,y),t,fontname='hebo' if b else 'helv',fontsize=s,color=INK)
    T(x0,40,'N6 roof',1);T(x0+110,40,'25 / 30 / 21 / 18 / 9 / 13 m between the folds',0,18)
    m=20*k/116;y=56;X=lambda v:x0+v*m;b1,b2=y+25.2*m,y+40.8*m
    for n in range(6):
        a,b=X(M[n]),X(M[n+1]);P=[(a,y),(b,y),(b,b1 if n<3 else b2)]
        P+=[(a,b1)] if n<3 else [(X(85.6),b2),(X(85.6),b1),(a,b1)] if n==3 else [(a,b2)]
        pg.draw_polyline([fitz.Point(p) for p in P],color=r8.LINE,fill=lite if n%2 else COL[S],width=1,closePath=True)
    yy=[420,810,1200]
    for a,b in zip(M,F): pg.draw_polyline([(X(a),b1 if a<86 else b2),(X(a),b2+14),(x0+b*k,yy[0]+8)],color=(.45,.45,.45),width=.8,dashes='[5 4]')
    for n,(t,f) in enumerate((('Sails on the folds',sails),('Whole slopes',slopes),('Roof line',line))):
        o=make(c,St,f);q,s=stat(o);print(t,{z:round(100*v/q) for z,v in s.items()});q=yy[n]
        ss=sum(ar(P) for P,z,_ in o if z==S and (int(cen(P)[0]),int(cen(P)[1])) in St);print('  solid over seats %.1f of %d squares, slats %.1f'%(ss,len(St),sum(ar(P) for P,z,_ in o if z==L and (int(cen(P)[0]),int(cen(P)[1])) in St)))
        for b in F: pg.draw_line((x0+b*k,q+8),(x0+b*k,q+8+6*k),color=(.6,.6,.6),width=.6,dashes='[5 4]')
        show(pg,o,x0,q+8,k,8,.8);dots(pg,13,c,x0,q+8,k,8);T(x0,q+8+8*k-52,str(n+1),1,30);T(x0+28,q+8+8*k-52,t,0,22)
    y=HH-30;x=x0+500
    for z,u in ((S,'Solid'),(G,'Glass'),(L,'Timber slats')):
        pg.draw_rect(fitz.Rect(x,y-15,x+30,y+3),color=r8.LINE,fill=COL[z],width=1)
        if z==L:
            for d in (4,9,14): pg.draw_line((x,y-15+d),(x+30,y-15+d),color=r8.WOOD,width=1)
        T(x+38,y,u,0,17);x+=125
    O=sys.argv[1];doc.save(O+'/canopy_roof_folds_v7.pdf');doc[0].get_pixmap(dpi=110).save(O+'/canopy_roof_folds_v7.png')
