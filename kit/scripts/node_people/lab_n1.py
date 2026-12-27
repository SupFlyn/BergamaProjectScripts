import json; Q=json.load(open('/home/user/w/spots_N1.json'))
CANVAS=(188,134,5640/188); SHIFT=(0,-5.5); WM=184; UP=4; G=1.9; TREES=.62; FS=2.0
TITLE=((-90,66),'N1','Neighbourhoods')
def up(k,dy,dx=0): x,y=Q[k]; return [Q[k],(x+dx,y+dy)]
LABELS=[(('1','Market canopy'),[Q['market'],(-72,5)],'t'),(('3','Connection Hub'),[Q['hub'],(3,60)],'t'),(('4','Playground and sports courts'),[Q['courts'],(75,46)],'t')]
CARDS=[('market',(-90,48,33),'At the market canopy','Buy, sell and meet',None),
 ('picnic',(24.5,-32,33),'On the picnic lawns','Eat, rest and exercise',None),
 ('play',(60,-32,33),'At the playground','Slide, climb and balance',None)]
