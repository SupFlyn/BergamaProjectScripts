"""bergama_canopy_fold_trials_v8.py (29 Dec 2026): four trials on canopy 13, all with the bay widths of the N6 roof folds (4/5/4/3/2/2 squares), after Aras: "this idea is good however we need to improve upon it try few distinct trials".
python bergama_canopy_fold_trials_v8.py OUT      needs bergama_canopy_roof_folds_v7.py and its files beside it"""
from bergama_canopy_roof_folds_v7 import *
R=[4,5,4,3,2,2];CY=(S,G,S,L)
def band(u,o):                                 # number, width and place in the bay; the rhythm repeats after 20 squares
    u-=o;b=math.floor(u/20);u-=20*b;a=0
    for n,w in enumerate(R):
        if u-a<w: return n+6*b,w,u-a
        a+=w
def slanted(x,y):                              # folds at 45 degrees; the light slopes are cut into triangles as big as the bay
    n,w,v=band(x-y+4,17);return S if n%2 else G if (x+2)%w>v else L
def turning(x,y):                              # folds run straight, then all turn at one line
    return CY[band(x-max(0,y-5),13)[0]%4]
def arrows(x,y):                               # folds mirrored along the middle line
    return CY[band(x-abs(y-4),12)[0]%4]
def teeth(x,y):                                # straight folds, every edge folded into teeth that shrink with the bays
    n=0
    for q,p in zip(F[1:6],(3,3,2,2,1)):
        z=(y+6)%(2*p);n+=x>q+min(z,2*p-z)
    return (G,S,L,S)[n%4]
if __name__=='__main__':
    c=load(13);St=seatset(13);doc=fitz.open();pg=doc.new_page(width=1640,height=1130);k=37
    T=lambda x,y,t,b=0,s=22:pg.insert_text((x,y),t,fontname='hebo' if b else 'helv',fontsize=s,color=INK)
    m=20*k/116;X=lambda v:40+v*m;T(40,36,'N6 roof',1);b1,b2=50+25.2*m,50+40.8*m
    for n in range(6):
        a,b=X(M[n]),X(M[n+1]);P=[(a,50),(b,50),(b,b1 if n<3 else b2)]
        P+=[(a,b1)] if n<3 else [(X(85.6),b2),(X(85.6),b1),(a,b1)] if n==3 else [(a,b2)]
        pg.draw_polyline([fitz.Point(p) for p in P],color=r8.LINE,fill=(.85,.85,.82) if n%2 else COL[S],width=1,closePath=True)
        t='%d m'%(M[n+1]-M[n]);pg.insert_text(((a+b)/2-fitz.get_text_length(t,fontsize=17)/2,135),t,fontname='helv',fontsize=17,color=INK if n%2 else (1,1,1))
    x=860
    for z,u in ((S,'Solid'),(G,'Glass'),(L,'Timber slats')):
        pg.draw_rect(fitz.Rect(x,50,x+38,73),color=r8.LINE,fill=COL[z],width=1)
        if z==L:
            for d in (5,11,17): pg.draw_line((x,50+d),(x+38,50+d),color=r8.WOOD,width=1)
        T(x+48,69,u,0,20);x+=150
    for n,(t,f) in enumerate((('Slanted folds',slanted),('Turning folds',turning),('Arrow folds',arrows),('Toothed folds',teeth))):
        o=make(c,St,f);A,s=stat(o);ins=lambda P:(int(cen(P)[0]),int(cen(P)[1])) in St
        print(t,{z:round(100*v/A) for z,v in s.items()},'solid over seats %.1f of %d squares, slats %.1f'%(sum(ar(P) for P,z,_ in o if z==S and ins(P)),len(St),sum(ar(P) for P,z,_ in o if z==L and ins(P))))
        x,y=40+(n%2)*820,370+(n//2)*390;show(pg,o,x,y,k,8,.8);dots(pg,13,c,x,y,k,8);T(x,y+8*k-32,str(n+1),1,30);T(x+28,y+8*k-32,t)
    O=sys.argv[1];doc.save(O+'/canopy_fold_trials_v8.pdf');doc[0].get_pixmap(dpi=100).save(O+'/canopy_fold_trials_v8.png')
