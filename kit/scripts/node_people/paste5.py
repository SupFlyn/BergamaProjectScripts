from PIL import Image,ImageDraw,ImageFilter
c,r,w,h=map(int,open('loc5.txt').read().split()[:4])
for f,l,k in(('a','la',1),('b','lb',2)):
    A=Image.open('old5b/N5_%s.png'%f).convert('RGBA'); L=Image.open(l+'.png').convert('RGBA'); print(A.size,L.size)
    b=A.crop((c*k,r*k,(c+w)*k,(r+h)*k)); m=Image.new('L',L.size,0); e=14*k; ImageDraw.Draw(m).rectangle((e,e,L.width-e,L.height-e),fill=255); m=m.filter(ImageFilter.GaussianBlur(5*k)); A.paste(Image.composite(L,b,m),(c*k,r*k)); A.save('out/N5_%s.png'%f)
    if k==2: o=Image.new('RGB',(960,1440)); o.paste(b,(0,0)); o.paste(A.crop((c*2,r*2,(c+w)*2,(r+h)*2)),(0,720)); o.save('v1.jpg')
# thin leftover line of the former retaining wall: covered with the grass just below it
for f in 'ab':
    p='out/N5_%s.png'%f; A=Image.open(p); W,H=A.size; m=W/222; b=(round(W/2-1.62*m),round(H/2+2.55*m),round(W/2+.95*m),round(H/2+3.3*m)); o=round(.95*m)
    P=A.crop((b[0]+round(.5*m),b[1]+o,b[2]+round(.5*m),b[3]+o)); e=max(2,round(.12*m)); M=Image.new('L',P.size,0); ImageDraw.Draw(M).rectangle((e,e,P.width-e,P.height-e),fill=255); A.paste(P,b[:2],M.filter(ImageFilter.GaussianBlur(e/2))); A.save(p)
