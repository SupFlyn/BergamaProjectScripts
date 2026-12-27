import sys
from PIL import Image,ImageDraw,ImageFont
n=sys.argv[1]; a=Image.open('top_%s.png'%n).convert('RGBA'); b=Image.new('RGBA',a.size,'white'); b.alpha_composite(a); b=b.convert('RGB'); D=ImageDraw.Draw(b); F=ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf',15)
for y in range(-90,91,10): X=(y+94)*10; D.line((X,0,X,940),fill=(255,255,0) if y%50 else (255,0,0)); D.text((X+2,2),str(y),fill=(255,0,0),font=F)
for x in range(-40,41,10): Y=(x+47)*10; D.line((0,Y,1880,Y),fill=(255,255,0) if x else (255,0,0)); D.text((2,Y+2),str(x),fill=(255,0,0),font=F)
b.save('v.jpg' if len(sys.argv)<3 else sys.argv[2],quality=85)
