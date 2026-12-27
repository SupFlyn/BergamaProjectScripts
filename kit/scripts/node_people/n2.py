from crowd import *
P=Crowd(); c=P
# forecourt of Ulu Cami, fountain, entrance
c.walk(4,-24,150,2); c.walk(8,-14,190,2); c.talk(9,-20); c.talk(13,-13,3,.8); c.walk(12.5,-7,200); c.wheel(6,-9,200); c.walk(5.2,-9,200); c.pram(17,-22,160); c+=[(F1+'@bend',14.3,-29.3,180),('rb_stand_m02',13.9,-31.5,140),('rb_stand_m01',7.6,-26.0,250),(M2+'@photo',15.5,-8.5,215),(M1+'@photo',12,-2.5,200)]
# promenade and bicycle lane on the mosque side
c.bike(30.0,-56,90); c.bike(29.8,-51.5,90,F1,140); c.bike(12.5,-10.5,300); c.bike(-17.5,22.2,125,M2,30); c.bike(24,-30,115,CM,80); c.walk(38.0,-48,90,2); c.sit(22.1,-18.4,35,2); c.walk(24.5,-23,295,2); c.dog(16.5,-6.5,128); c.walk(8.5,3.5,125); c+=[(M1+'@run',-2,12.5,128),(F1+'@run',37.4,-60,75)]
# bridge
c.walk(24.5,-5.4,34,2); c.walk(36,2.2,214); c+=[(M1+'@photo',30.6,-2.3,-50),('rb_stand_f03',29.8,-2.9,-50),(CF,34.4,1.6,214)]
# small square with kiosk, benches, bicycle stands, steps to the stream
c.sit(-24.4,24.1,38,2); c.sit(-27.8,27.3,38,1); c.talk(-30.2,24.4); c+=[('rb_stand_m02',-31.9,29.4,190),(CM+'@up',-31.7,28.0,190),(M1+'@lead',-28,20.5,120),('bicycle',-28.4,19.7,120),(CF+'@bend',-21.2,15.4,220)]; c.walk(-23,18,300); c.play(-14,17.5,100)
c+=[('rb_chair_f02',-30.9,41.0,45,dict(z=69.02)),('rb_chair_m03',-31.6,41.7,45,dict(z=69.02)),('rb_chair_m01',-32.6,43.6,45,dict(z=68.17)),('rb_chair_f04',-29.9,43.2,45,dict(z=67.0)),('rb_child_walk_m01',-28.2,42.6,45)]
# market in front of the hamam: sellers behind the tables, buyers in front
for i,(x,y) in enumerate(((21.7,26.4),(18.2,30.8),(14.9,35.2))): c+=[(ST[i],x-.95,y-.9,43),((M1+'@hold' if i==1 else W[i+1]),x+1.0,y+.9,223)]; 
c+=[(CF+'@up',19.6,32.4,223),('rb_stand_f03',23.6,27.2,215),('basket',24.0,26.4,0)]
for i,(x,y) in enumerate(((27.6,33.8),(24.2,37.8),(20.8,42.0))): c+=[(ST[(i+2)%4],x+.95,y+.85,220),(W[i],x-1.0,y-.8,40)]
c+=[(F1+'@greet',20.9,36.2,130),(M1+'@greet',20.2,37.0,310)]; c.walk(22.8,32.6,310,2); c.pram(31.5,20.5,140); c.walk(25.5,29,130)
# hamam and south promenade
c+=[(M2+'@photo',34,37,120),('rb_stand_m01',33.0,39.0,130),('rb_stand_f01',32.2,40.2,140),('rb_stand_f03',31.4,38.8,110),(F1+'@wave',31.6,42.0,300)]; c.sit(-6.3,51.9,215,2); c.walk(-9,60,125,2); c.walk(-5,67,120); c.dog(0,72,300); c+=[(M1+'@run',-20,78,130),(F1+'@run',-18.4,80,130)]; c.sit(-33.7,77.5,180,2,-.45); c.sit(-18.7,87.4,215,1); c.walk(-24,88,300,2); c.play(-14,64,120)
# lawns
c.rug(27,-60,20); c+=[(F1+'@readlawn',24,-52,-20),(M1+'@lawn',22,-63,10),(M2+'@lie',-20,68,30),(F1+'@readlawn',-22.5,70,-20)]; c.walk(38,-20,0)
P=[q for q in P if not (q[1]==38 and q[2]==-20)]
