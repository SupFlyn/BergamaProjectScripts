from crowd import *
P=Crowd(); c=P
def round_(x,y,h,n):          # guests on the chairs of cafe(x,y,h,n) in extras.py
    for i in range(n): a=math.radians(h+360*i/3 if n<4 else h+90*i); c.append((c._n(T),x+.85*math.cos(a),y+.85*math.sin(a),math.degrees(a)+180))
# tea terrace: tables at both ends of the canopy, people on the deck along the stream
for x,y,k,n in((7.5,-84,30,2),(5.5,-79.5,30,3),(9.0,-81.0,30,2)): round_(x,y,k*x,n)
round_(13.6,-81.5,272,4); round_(12.2,-78.0,244,3); round_(-3.2,-53.5,10,3); round_(-1.8,-51.2,70,2); round_(-3.6,-42.6,40,4)
c+=[('rb_stand_m01',7.2,-81.8,120),(M1+'@hold',10.6,-83.2,60),(M2+'@photo',11.2,-75,-20),('rb_stand_f03',7.8,-64,20),(F1+'@greet',7.2,-58.5,80),(M1+'@greet',7.4,-57.6,260),('rb_stand_m02',4.8,-49.0,10),(CF+'@up',3.6,-44.5,40)]
c.walk(8.9,-70,75,2); c.walk(2.6,-41,75); c.pram(-7.6,-37.5,95); c.walk(-6.5,-47,80); c.dog(11.4,-90.8,75)
c+=[(M1+'@lawn',15.2,-83.6,45),(F1+'@lawn',9.6,-66.6,30)] if False else []
# bicycle lane and promenade on the bazaar side
c.bike(-6.6,-28,94); c.bike(-6.2,-24,94,F1,150); c.bike(-3.6,8,274,M2,20); c.bike(-8.6,43,262); c.bike(-10,64,85,CM,90); c.walk(-4.3,-20,94,2); c.walk(-3.1,-6,274); c+=[(M1+'@run',-3.4,2,94),(F1+'@run',-3.0,4.2,94),(M2+'@photo',-1.9,12.5,20)]; c.walk(-6.5,30,82,2); c.walk(-8.6,52,262)
# lawn behind the terrace
c.rug(-14,-30,20); c.rug(-13,-8,60); c+=[(F1+'@readlawn',-12.5,-20,-10),(M2+'@lie',-15,-16.5,60),('mat',-13,-62,0),(F1+'@warrior',-13,-62,-45),('mat',-15,-59,0),(F1+'@warrior',-15,-59,-45),(M1+'@kick',-16,-43,95),('ball',-15.8,-41.8,0),(CM+'@run',-15.4,-38.8,275)]; c.play(-13,2,60)
# timber deck and seating on the other bank
def st(x,y,h): 
    for i,k in((0,1),(1,1),(2,1),(3,0)):
        if k: a=math.radians(h+90*i); c.append((c._n(T),x+1.25*math.cos(a),y+1.25*math.sin(a),h+90*i+180))
st(14.6,13.5,20); st(8.6,26.6,-25); c+=[(CM+'@run',16.6,8.6,60),(CF+'@run',11.0,20.5,70),(M2+'@photo',7.5,31.5,200),('rb_stand_f01',8.3,32.5,200)]; c.walk(17,-3,90,2); c.wheel(17.6,3,90); c.walk(16.6,3.2,90); c.talk(16.6,16.5,3,.8)
# paths, lawn and bridge
c.walk(20.6,-9,265,2); c.dog(20.8,-20,265); c.walk(24.5,-34,300); c.walk(25,12,92,2); c.walk(24,45,270); c.pram(23.6,60,92); c+=[(M1+'@run',28.5,-41,300),(F1+'@lawn',20.5,54,10),(M1+'@lawn',20,55.6,10),(F1+'@readlawn',19,66,-20)]; c.rug(20,34,15); c.rug(24.0,-21,20)
c.walk(-3,78.6,18,2); c.walk(7,82,198); c.walk(14,84.7,18); c.bike(2,83.8,18,F1,20); c.bike(9,86.6,198,M2,80); c+=[(M1+'@photo',4,80.3,-60)]
