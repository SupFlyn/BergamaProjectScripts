import json; Q=json.load(open('/home/user/w/spots_N3.json'))
CANVAS=(210,143,5640/188); SHIFT=(0,0); WM=206; UP=-6.3; G=1.9; TREES=.62; FS=2.1
TITLE=((-102,63),'N3','Bazaar')
LABELS=[(('11','Tea terrace'),[Q['a'],(-76,-52)],'b'),(('12','Tabak Köprüsü'),[(60.2,32.3),(78,50)],'t')]
CARDS=[('terrace',(-102,54,34),'On the tea terrace','Drink tea, talk and watch',None),
 ('deck',(28,-35,34),'On the deck by the water','Sit, eat and talk',None),
 ('lawn',(66,-35,34),'On the green slope','Picnic, read and rest',None)]
