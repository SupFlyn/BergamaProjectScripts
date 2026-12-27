from crowd import *
P=Crowd(); c=P
# Kizil Avlu: groups in front of the hall, in the hall and in the south court
c+=[('rb_stand_m01',20.0,-55.5,140),('rb_stand_f03',21.6,-56.6,135),('rb_stand_m02',22.4,-54.9,140),('rb_stand_f01',21.0,-53.6,150),(F1+'@wave',18.6,-54.0,-40),(CF+'@up',23.2,-56.2,140),(M2+'@photo',25.0,-51.5,150),(M1+'@photo',14.5,-60.5,95)]
c.walk(9.5,-50.2,134,2); c.walk(4.5,-45.0,134); c.walk(-3,-37.8,134,2); c+=[('rb_stand_f03',-9.0,-31.0,134),(M2+'@photo',0.8,-41.8,120)]; c.walk(28,-48,140,2); c.walk(31,-37.5,175,2); c.wheel(33.5,-45,150); c.walk(34.3,-45.6,150)
c.walk(16,-33.5,120,2); c.talk(17,-24,3,.8); c+=[(M1+'@photo',8,-21.5,130),('rb_stand_m01',21,-17,150),(F1+'@squat',12.5,-29.5,40),('rb_stand_f01',5.5,-7.5,120),('rb_stand_m02',6.2,-6.4,120)]; c.walk(24,-26,220); c.walk(11,-64,60); c.walk(-6,-57,130)
# arrival square: kiosk, bicycle stands
c+=[('rb_stand_m02',42.5,-41.6,180),('rb_walk_f02',42.4,-39.6,185)]; c.talk(44,-46,2); c+=[(M1+'@lead',44,-31,200),('bicycle',44.2,-31.8,200)]; c.pram(38.8,-51,95); c.bike(43.6,-60,95); c.bike(44.2,-56.5,95,F1,140); c.bike(45.4,-22,275,M2,40); c.walk(40.8,-24,250,2); c+=[('bicycle',42.6,-29.6,5),('bicycle',42.4,-27.2,5)]
# small square in the green, paths
c.sit(24.4,7.4,-15,2); c+=[('rb_stand_m01',14.9,10.7,-45),('rb_walk_f01',14.2,13.4,-45),(CF+'@up',13.4,12.4,-45)]; c.talk(18.5,8.2,2); c.play(10.5,13.5,50); c.walk(34.0,0.9,120,2); c.dog(38.4,-6,300)
c.bike(24.5,8.5+2.6,128,F1,60) if False else None
c.bike(18.6,17.2,120); c.bike(18.2,29.5,60,F1,120); c.bike(20.6,48,287,M2,30); c.bike(13.4,67.5,107,CM,80); c.walk(14.6,60.5,107,2); c+=[(M1+'@run',12.6,72.5,107),(F1+'@run',11.9,74.8,107)]
# canopy resting area and bicycle hub (coordinates of the moved block, +22 here)
AX=113
def al(x,y,s,t=0): a=math.radians(AX); return x+s*math.cos(a)+t*math.sin(a),y+22+s*math.sin(a)-t*math.cos(a)
for i in(0,1,2,3,5,6,7,9,10): c.append(('bicycle',*al(5.6,13.2,(i-5)*.8+.15),AX-90))
for i in(0,1,2,4): c.append(('bicycle',*al(10.6,9.0,1.0+(i-2.5)*.8+.15),AX-90))
c+=[('bicycle',*al(11.2,17.6,-1.2,.35),AX),(F1+'@squat',*al(11.2,17.6,-1.0,1.2),AX+90),(M1+'@up',*al(11.2,17.6,-2.3,.2),AX) if False else None,('bicycle',*al(11.2,17.6,1.4,.35),AX),('rb_stand_m01',*al(11.2,17.6,1.5,1.3),AX+90),('rb_stand_m02',*al(8.4,20.2,-.3,.9),AX+90)]
c+=[(M1+'@lead',14.2,8.4+22,190),('bicycle',14.3,7.6+22,190),(F1+'@lead',17.4,13.4+22,215),('bicycle',17.3,12.6+22,215),('rb_stand_f01',12.9,11.6+22,200)]
c.sit(*al(15.4,21.5,-2.6),113-90,2); c.sit(*al(15.4,21.5,1.2),113-90,2); c.sit(8.4,39.5+22,113-90,2)
for (u,v),n,h in(((18.0,27.4),2,10),((16.2,31.0),3,50)):
    for i in range(n): a=math.radians(h+120*i); c.append((c._n(T),u+.85*math.cos(a),v+22+.85*math.sin(a),h+180+120*i))
c.talk(19.5,20.5+22,3,.8); c.walk(14.0,37+22,113,2); c.pram(-1,43+22,170); c.play(-4,46+22,70); c.walk(-8,57+22,20,2); c.wheel(-3,50+22,200); c.sit(-10.7,51.9+22,-17,2); c.sit(-15.7,63.4+22,-17,2); c+=[(M2+'@photo',-.5,46+22,240),('rb_stand_f03',-12,44+22,200)]
# lawns, lower path, other bank
c.rug(27,14.5+6,20); c+=[(F1+'@readlawn',24.5,24.5,-20),(M1+'@lawn',5,75,20),(F1+'@lawn',6.2,76.2,20),(M2+'@lie',3.0,79,70),(F1+'@readlawn',36,-18,-20)]; c.walk(33.5,17.5,110); c.walk(30.5,83,107,2); c.bike(33.6,87,287,F1,0); c.walk(39,60,107); c.bike(42,65.5,107,M1,90); c.dog(36.4,67,287); c+=[(M1+'@run',34.4,74,107)]; c.rug(41,83,10)
P=[q for q in P if q]
P=[(q[0],q[1],q[2]-19)+tuple(q[3:]) for q in P]     # block centre moved 19 m along the bank
