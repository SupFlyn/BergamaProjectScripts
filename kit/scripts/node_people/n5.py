from crowd import *
P=Crowd(); c=P
# courtyard of the Community Production Center
O=11.75      # the open strip of the court, west of the canopies of community v16; places in metres of the block
c.table(-29.3-O,39.6,((.85,.45),(.85,-.45),(-.85,.1))); c.table(-27.8-O,35.2,((.85,.4),(-.85,-.3)))
c.talk(-30.3-O,46.5,4,.9); c.walk(-32.3-O,57.5,272,2); c.play(-31.2-O,51,62); c+=[(F1+'@hold',-33-O,63.5,300),('rb_stand_m02',-32.2-O,62.4,130),('basket',-33.5-O,62.7,0)]
# in front of the buildings
c.walk(-24.5,41,180,2); c.play(-26,49.5,60); c+=[(M1+'@push',-22.6,54.5,175),('stroller',-23.4,54.6,175)]; c.walk(-20.5,62,95,2); c.talk(-22.4,71,3,.8); c.walk(-22,83,275)
c+=[(M2+'@photo',-20.5,46.5,100)]; c.wheel(-17.6,37.8,180); c.walk(-17.3,38.5,180); c.walk(-15.5,22,100,2); c.walk(-14.5,10,280); c.talk(-21,1.5,2)
# path to the water
c.walk(-8,38.4,5,2); c.dog(-2.5,41.5,185); c.walk(4.5,43,10,3); c.bike(-11.5,41.2,190,F1,40)
# timber seat and the lawns
c.sit(-4.9,-12.2,180,1); c.sit(-.63,-18.06,180,2); c.sit(-1.63,-23.86,180,2); c.talk(1.2,-31.5,3,.8); c.play(-1.8,-36.5,70); c.walk(-9,-9,260,2)
c.rug(2.6,9,10); c.rug(0,27,30); c+=[(F1+'@readlawn',7.5,28.8,0),(M1+'@lawn',-4,18,0),(F1+'@lawn',-3.3,19.3,0),(M2+'@kick',-6,58,80),(CM+'@kick',-5.2,62.6,260),('ball',-5.7,60,0),(CF+'@run',-3.4,60.8,250),(F1+'@warrior',1.2,55,0),(M1+'@warrior',1.8,57.8,0),(F1+'@readlawn',4.6,68,-10),(M2+'@lie',0,74,60)]; c.rug(-9.5,77,20); c.dog(3.2,81,270)
c.rug(-13,-60,20); c+=[(F1+'@readlawn',-9,-72,0),(M1+'@kick',-20,-44,70),(F1+'@kick',-18.5,-38.5,250),('ball',-19.4,-41.5,0),(CM+'@run',-21.4,-40.5,300)]
c.walk(-16,-56.6,48,2); c.walk(-30,-68.3,228); c+=[(M1+'@run',-38.5,-75.4,48)]
# lane and promenade
c.bike(-3.0,-80,96,M1,20); c.bike(.6,-61,97,F1,100); c.bike(1.0,-58,97,CM,20); c.bike(5.3,-22,277,M2,40); c.bike(8.8,3,103,F1,60); c.bike(15.4,30,283,M1,90); c.bike(13.9,54,263,F1,10); c.bike(10.6,73,83,M2,70)
c.walk(-5.8,-74,96,2); c+=[(F1+'@run',-1.4,-50,277),(M1+'@run',-1.0,-52,277)]; c.pram(1.2,-39.5,276); c.walk(4.0,-17.5,96,2); c.wheel(6.3,5.5,103); c.walk(6.0,4.6,103); c.walk(9.4,17.5,283,3); c.dog(12.8,33.5,103); c+=[(M2+'@photo',13.1,40.5,0),('rb_stand_f03',12.9,42.2,10)]; c.walk(10.7,62,263,2); c.walk(8.0,80.5,83)
# riverside canopy square on the other bank
c.table(36.5,-67); c.table(43,-57.4);
c.walk(31,-64,175,2); c+=[(M1+'@photo',29.8,-56,180),('rb_stand_f03',29.9,-54.2,185)]; c.walk(32.0,-45,95,2); c.talk(33.8,-60.8,4,.9); c.play(38.5,-63.6,20); c.walk(32.6,-33,275); c.pram(40.5,-71.5,60); c.sit(30.3,-74.5,190,1) if False else None; c+=[(F1+'@squat',30.2,-73,200),(CF+'@squat',30.4,-72.2,170)]; c.walk(24.6,-85.5,110,2)
# river steps
c.walk(39.6,24,95,2); c.walk(39.8,45,275,2); c.walk(41.6,71,95,3); c.sit(35.4,66.5,180,2); c.sit(36.6,75.5,180,3); c.sit(34.2,72.2,180,1); c+=[('rb_stand_f01',37.8,58.5,170),(M2+'@photo',37.4,60.2,180)]; c.bike(41.6,86,275,F1,30); c.play(38.8,84,250); c.rug(45,56,0); c.walk(40.2,14,320)
# behind and beside the building
c.walk(-27,82,275,2); c.walk(-40,-4,60,2)
P=[q for q in P if q]
P=[(q[0],q[1]+11.75)+tuple(q[2:]) for q in P]     # block centre moved 11.75 m to the land
