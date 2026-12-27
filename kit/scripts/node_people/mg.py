# final picture + metre grid + spots : python mg.py N2
import sys,json; from PIL import Image,ImageDraw
Image.MAX_IMAGE_PIXELS=None; N=sys.argv[1]; f=sys.argv[2] if len(sys.argv)>2 else 'out/%s_b.png'%N
a=Image.open(f).convert('RGBA'); w=Image.new('RGBA',a.size,'white'); w.alpha_composite(a); W=1900; a=w.convert('RGB').resize((W,round(a.size[1]*W/a.size[0]))); s=W/206; H=a.size[1]; c=Image.new('RGB',(W+100,H+100),'white'); c.paste(a,(50,50)); d=ImageDraw.Draw(c)
for i in range(-100,101,20): x=50+W/2+i*s; d.line((x,0,x,H+100),fill='red'); d.text((x+2,2),str(i),fill='red')
for j in range(-80,81,20): y=50+H/2-j*s; d.line((0,y,W+100,y),fill='red'); d.text((2,y+2),str(j),fill='red')
for k,(x,y,*r) in json.load(open('spots_%s.json'%N)).items(): X,Y=50+W/2+x*s,50+H/2-y*s; d.ellipse((X-5,Y-5,X+5,Y+5),fill='blue'); d.text((X+7,Y),k,fill='blue')
c.save('v.jpg')
