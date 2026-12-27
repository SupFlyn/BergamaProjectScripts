# sheet picture of one node: render + drawn people + close-ups + labels -> SVG (editable, pictures linked) and PNG
import json,sys,math,importlib,numpy as np,subprocess,os
from PIL import Image
N=sys.argv[1]; L=importlib.import_module('lab_'+N.lower()); CW,CH,K=L.CANVAS; ox,oy=CW/2+L.SHIFT[0],CH/2-L.SHIFT[1]; X=lambda a,b:((a+ox)*K,(oy-b)*K)      # metres on the picture -> px
OUT='out/sheet_%s/'%N; os.makedirs(OUT,exist_ok=True); F=json.load(open('ppl_%s.json'%N)); C=json.load(open('cards_%s.json'%N)); INK='#171614'
A,B=[Image.open('out/%s_%s.png'%(N,q)).convert('RGBA') for q in 'ab']; 
if A.size!=B.size:      # pass a at half size: only used where a tree crown stands in front
    from PIL import ImageChops,ImageFilter
    A2=A.resize(B.size,Image.LANCZOS); d=ImageChops.difference(A2.convert('RGB').resize(A.size),B.convert('RGB').resize(A.size)).convert('L').filter(ImageFilter.GaussianBlur(2)).point(lambda v:255 if v>14 else 0).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(2)).resize(B.size)
    A=Image.composite(A2,B,d); A.putalpha(A2.split()[3])
q=Image.blend(A,B,L.TREES); out_=A.split()[3].point(lambda v:255 if v<128 else 0); q.paste(B,(0,0),out_); q.save(OUT+'block.png'); m=A.split()[3].point(lambda v:255 if v>128 else 0); Image.merge('RGB',(m,)*3).save(OUT+'mask.png')
w,h=A.size; wm=getattr(L,'WM',90.0); UP=getattr(L,'UP',0); G=getattr(L,'G',1.0); hm=wm*h/w; x0,y0=X(-wm/2,hm/2)
import shutil,glob
FONTS=[(p.split('-')[-2],os.path.basename(p),'U+0100-0130,U+0132-024F,U+1E00-1EFF' if '-ext-' in p else 'U+0000-00FF,U+0131,U+2000-206F') for p in sorted(glob.glob('fonts/*.woff2'))]; [shutil.copy(p,OUT) for p in glob.glob('fonts/*.woff2')]
path=lambda R,f:' '.join('M'+' L'.join('%.1f %.1f'%f(*p) for p in c)+'Z' for c in R)
def people(f,k,only=None):
    o=[]
    for q in F:
        if only and not only(q): continue
        a=q['a']; px,py=f(*a); 
        if not q['flat'] and min(p[1] for c in q['r'] for p in c)<q['a'][1]+.12 and not q['n'].startswith(('rb_table','rb_chair','rb_child_table','book')): o.append('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="#10120c" opacity=".30"/>'%(px,py,.30*k,.13*k))
        o.append('<path d="%s" fill="#fff" fill-rule="evenodd" stroke="#2b2d22" stroke-opacity="%s" stroke-width="%.2f" stroke-linejoin="round"%s/>'%(path(q['r'],f),'.95' if q['n'] in('bicycle','wheelchair','dog','stroller') else '.6',.022*k if k<70 else .012*k,' fill-opacity=".72"' if q['n'] in('rug','mat') else ''))
    return ''.join(o)
s=['<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="%d" height="%d" viewBox="0 0 %d %d" font-family="Montserrat">'%((round(CW*K),round(CH*K))*2),
 '<defs><mask id="on" maskUnits="userSpaceOnUse" x="0" y="0" width="100%%" height="100%%"><image href="mask.png" x="%.1f" y="%.1f" width="%.1f" height="%.1f"/></mask></defs>'%(x0,y0,wm*K,hm*K),
 '<style>'+''.join('@font-face{font-family:Montserrat;font-weight:%s;src:url(%s);unicode-range:%s}'%q for q in FONTS)+'</style>','<rect width="100%" height="100%" fill="#fff"/>','<image id="render" href="block.png" x="%.1f" y="%.1f" width="%.1f" height="%.1f"/>'%(x0,y0,wm*K,hm*K)]
s.append('<g id="movement" fill="none" stroke="#fff" stroke-linecap="round" stroke-width="%.1f" stroke-dasharray="0 %.1f" opacity=".95">'%(.13*K,.42*K))
P=json.load(open('paths_%s.json'%N)); s+=['<path d="M%s"/>'%' L'.join('%.1f %.1f'%X(*p) for p in q) for q in P]; s.append('</g>')
s.append('<g id="people">'+people(X,K)+'</g>')
def lead(P):
    d='M'+' L'.join('%.1f %.1f'%X(*p) for p in P); g=lambda c,e:'<path d="%s" fill="none" stroke="%s" stroke-linecap="round" stroke-width="%.1f" stroke-dasharray="0 %.1f"%s/>'%(d,c,.085*K*G,.24*K*G,e); x,y=X(*P[0])
    return g(INK,'')+'<g mask="url(#on)">'+g('#fff',' ').replace('%.1f" stroke-dash'%(.085*K*G),'%.1f" stroke-dash'%(.10*K*G))+'</g>'+'<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#fff" stroke="%s" stroke-width="%.1f"/>'%(x,y,.21*K*G,INK,.05*K*G)
FS=L.FS*K
s.append('<g id="labels">')
for t,P,an in L.LABELS:
    x,y=X(*P[-1]); s.append(lead(P)); dx,dy={'l':(-.35*K,FS*.35),'r':(.35*K,FS*.35),'t':(0,-.45*K),'b':(0,.4*K+FS*.75)}[an]
    s.append('<text x="%.1f" y="%.1f" font-size="%.1f" font-weight="400" fill="%s" text-anchor="%s">%s</text>'%(x+dx,y+dy,FS,INK,dict(l='end',r='start',t='middle',b='middle')[an],t if isinstance(t,str) else '<tspan font-weight="600" fill="#4A4846">%s</tspan><tspan dx="%.1f">%s</tspan>'%(t[0],FS*.45,t[1])))
s.append('</g><g id="closeups">')
for i,(k,(cx,cy,cw),t,sub,P) in enumerate(L.CARDS):
    ar=.72; ch=cw*ar; x,y=X(cx,cy); a,b,wd=C[k]; kk=cw*K/wd; f=lambda p,q_:(x+(p-a+wd/2)*kk,y+(b+wd*ar/2-q_)*kk)
    if P: s.append(lead(P))
    s.append('<clipPath id="c%d"><rect x="%.1f" y="%.1f" width="%.1f" height="%.1f"/></clipPath><g id="closeup_%s" clip-path="url(#c%d)"><image href="card_%s.jpg" x="%.1f" y="%.1f" width="%.1f" height="%.1f" preserveAspectRatio="none"/>'%(i,x,y,cw*K,ch*K,k,i,k,x,y,cw*K,ch*K))
    s.append(people(f,kk,lambda q:all(abs(p[0]-a)<wd/2-.05 and abs(p[1]-b)<wd*ar/2-.05 for c in q['r'] for p in c))+'</g><rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="none" stroke="%s" stroke-width="%.1f"/>'%(x,y,cw*K,ch*K,INK,.05*K*G))
    s.append('<text x="%.1f" y="%.1f" font-size="%.1f" font-weight="600" fill="%s">%s</text><text x="%.1f" y="%.1f" font-size="%.1f" fill="#55524c">%s</text>'%(x,y+ch*K+FS*1.25,FS*1.12,INK,t,x,y+ch*K+FS*2.45,FS*.86,sub))
    im=Image.open('out/card_%s_%s.png'%(N,k)).convert('RGBA'); bg=Image.new('RGBA',im.size,'white'); bg.alpha_composite(im); bg.convert('RGB').save(OUT+'card_%s.jpg'%k,quality=93)
s.append('</g>'); x,y=X(*L.TITLE[0]); s.append('<text x="%.1f" y="%.1f" font-size="%.1f" font-weight="600" fill="#C69666">%s<tspan dx="%.1f" font-weight="400" fill="%s">%s</tspan></text>'%(x,y,FS*2.1,L.TITLE[1],FS*.9,INK,L.TITLE[2])); s.append('</svg>')
open(OUT+'%s_people.svg'%N,'w').write('\n'.join(s)); W,H=round(CW*K),round(CH*K)
open('shot.js','w').write("const{chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:%d,height:%d}});await p.goto('file://%s');await p.waitForTimeout(800);await p.screenshot({path:'%s',type:'png'});await b.close()})()"%(W,H,os.path.abspath(OUT+'%s_people.svg'%N),os.path.abspath(OUT+'%s_people.png'%N)))
subprocess.run(['node','shot.js'],check=True); print(W,H)
