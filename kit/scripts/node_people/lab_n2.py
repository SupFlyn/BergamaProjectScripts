import json; Q=json.load(open('/home/user/w/spots_N2.json'))
CANVAS=(210,136,5640/188); SHIFT=(0,-2); WM=206; UP=-10.5; G=1.9; TREES=.62; FS=2.1
TITLE=((-102,60),'N2','Cultural Heritage')
LABELS=[(('8','Ulu Cami'),[Q['a'],(-32,48)],'t'),(('9','Ulu Cami Köprüsü'),[Q['b'],(46,-19.5)],'r'),(('10','Tabaklar Hamamı'),[(45.5,30.5),(64,58)],'t')]
CARDS=[('mosque',(-102,49,34),'In the forecourt of Ulu Cami','Talk, wait and pass by',None),
 ('market',(66,-30,34),'Market in front of the hamam','Buy, sell and meet',None),
 ('steps',(28,-30,34),'On the steps to the water','Sit, watch and rest',None)]
