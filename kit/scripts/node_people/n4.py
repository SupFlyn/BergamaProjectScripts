from crowd import *
P=Crowd(); c=P
# Kizil Avlu: groups in front of the hall, in the hall and in the south court
c+=[('rb_stand_m01',20.0,-55.5,140),('rb_stand_f03',21.6,-56.6,135),('rb_stand_m02',22.4,-54.9,140),('rb_stand_f01',21.0,-53.6,150),(F1+'@wave',18.6,-54.0,-40),(CF+'@up',23.2,-56.2,140),(M2+'@photo',25.0,-51.5,150),(M1+'@photo',14.5,-60.5,95)]
c.walk(9.5,-50.2,134,2); c.walk(4.5,-45.0,134); c.walk(-3,-37.8,134,2); c+=[('rb_stand_f03',-9.0,-31.0,134),(M2+'@photo',0.8,-41.8,120)]; c.walk(28,-48,140,2); c.walk(31,-37.5,175,2); c.wheel(33.5,-45,150); c.walk(34.3,-45.6,150)
c.walk(16,-33.5,120,2); c.talk(17,-24,3,.8); c+=[(M1+'@photo',8,-21.5,130),('rb_stand_m01',21,-17,150),(F1+'@squat',12.5,-29.5,40),('rb_stand_f01',5.5,-7.5,120),('rb_stand_m02',6.2,-6.4,120)]; c.walk(24,-26,220); c.walk(11,-64,60); c.walk(-6,-57,130)
# arrival square: kiosk, bicycle stands
c+=[('rb_stand_m02',42.5,-41.6,180),('rb_walk_f02',42.4,-39.6,185)]; c.talk(44,-46,2); c+=[(M1+'@lead',44,-31,200),('bicycle',44.2,-31.8,200)]; c.pram(38.8,-51,95); c.bike(43.6,-60,95); c.bike(44.2,-56.5,95,F1,140); c.bike(45.4,-22,275,M2,40); c.walk(40.8,-24,250,2); c+=[('bicycle',42.6,-29.6,5),('bicycle',42.4,-27.2,5)]
# small square in the green, paths
c.sit(24.4,7.4,-15,2); c+=[('rb_stand_m01',14.9,10.7,-45),('rb_walk_f01',16.8,12.5,135),(CF+'@up',17.6,11.6,135)]; c.talk(18.5,8.2,2); c.play(12,13.5,50); c.walk(34.0,0.9,120,2); c.dog(38.4,-6,300)
c.bike(24.5,8.5+2.6,128,F1,60) if False else None
c.bike(18.6,17.2,120); c.bike(18.2,29.5,60,F1,120); c.bike(20.6,48,287,M2,30); c.bike(13.4,67.5,107,CM,80); c.walk(14.6,60.5,107,2); c+=[(M1+'@run',12.6,72.5,107),(F1+'@run',11.9,74.8,107)]
# canopy resting area and bicycle hub
c.sit(16.6,46.5,-18,3); c.sit(13.8,57.6,-18,2); 
for i in(0,1): a=math.radians(10+120*i); c.append((c._n(T),12.8+.85*math.cos(a),52.5+.85*math.sin(a),190+120*i))
for i in(0,1,2): a=math.radians(50+120*i); c.append((c._n(T),14.2+.85*math.cos(a),49.6+.85*math.sin(a),230+120*i))
c+=[('bicycle',18.2,38.8,70),('bicycle',17.8,40.4,70),(M1+'@lead',19.4,36.6,80),('bicycle',19.0,37.4,80),(F1+'@squat',19.2,41.8,200)]; c.talk(17.5,55,3,.8); c.walk(10.5,63.5,190,2); c.pram(4,66,170); c.play(-4,66,70); c.walk(-8,79,20,2); c.wheel(-3,72,200); c.sit(-10.7,73.9,-17+0,2); c.sit(-15.7,85.4,-17,2); c+=[(M2+'@photo',1.5,61.5,240),('rb_stand_f03',-12,66,200)]
# lawns, lower path, other bank
c.rug(27,14.5+6,20); c+=[(F1+'@readlawn',24.5,24.5,-20),(M1+'@lawn',5,75,20),(F1+'@lawn',6.2,76.2,20),(M2+'@lie',3.0,79,70),(F1+'@readlawn',36,-18,-20)]; c.walk(33.5,17.5,110); c.walk(30.5,83,107,2); c.bike(33.6,87,287,F1,0); c.walk(39,60,107); c.bike(42,65.5,107,M1,90); c.dog(36.4,67,287); c+=[(M1+'@run',34.4,74,107)]; c.rug(41,83,10)
P=[q for q in P if q]
