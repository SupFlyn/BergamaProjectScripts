# who does what where in node 1, the wide block. place (x towards the river, y along the bank), heading: 45 = to the right on the picture, 225 = left, -45 = to the viewer, 135 = away
M1,M2,F1,CF,CM='rb_walk_m01','rb_walk_m02','rb_stand_f01','rb_child_walk_f01','rb_child_walk_m01'
T=['rb_table_m01','rb_table_f01','rb_table_m05','rb_table_f04','rb_table_m02','rb_table_f03','rb_table_m03','rb_table_f05','rb_table_m06','rb_table_f02','rb_table_m04','rb_table_f06']
P=[]; k=[0]
def nx(): k[0]+=1; return T[(k[0]*5)%12]
def picnic(x,y,seats,child=0):
    for i,(dx,dy) in enumerate([(-.55,1.15),(.45,1.15),(-.6,-1.1),(.3,-1.1)][:seats]): P.append((nx(),x+dx,y+dy,-90 if dy>0 else 90))
    if child: P.append(('rb_child_table_m02',x+.95,y-1.1,90))
def picnicy(x,y,seats):
    for dx,dy in [(1.15,-.5),(1.15,.4),(-1.1,.5),(-1.1,-.4)][:seats]: P.append((nx(),x+dx,y+dy,180 if dx>0 else 0))
def cafe(x,y,n): 
    for (dx,dy,h) in [(-1.2,1.5,-48),(.6,1.3,-105),(-1.6,-.2,5)][:n]: P.append((nx(),x+dx,y+dy,h))
picnic(17,-30.2,3); picnic(17.2,-19.9,4,1); picnic(30.5,-21.2,4,1); picnic(35,20.3,4,1); picnic(35,32,3)
picnicy(-11.75,-35.4,3); picnicy(-6.35,-35.2,4); cafe(24.1,-35.5,2); cafe(23.9,-27.2,3); cafe(30.3,-10.3,2); cafe(28.8,7.7,2); cafe(29,15.9,3); cafe(28.6,26.4,2); cafe(28.8,38.5,3)
P+=[ # market: sellers, buyers, bags, passers-by
 ('rb_stand_m01',-9.3,-80.8,160),(F1,-8.8,-79.5,190),('rb_walk_f02',-12.6,-75.0,50),('rb_walk_m04',-12.2,-75.8,50),('rb_stand_f03',-12.7,-70.6,200),(F1+'@greet',-12.6,-72.2,40),(M1+'@hold',-10.6,-66.6,50),(CF+'@up',-9.95,-67.2,50),
 ('rb_stand_m02',-7.3,-64.8,150),(F1,-6.9,-63.3,170),('basket',-6.6,-62.4,30),('rb_walk_m02',-12.5,-62.5,225),('rb_walk_f01',-12.3,-57.4,230),(F1+'@push',-11.8,-54.0,225),('stroller',-12.35,-54.55,225),
 ('rb_stand_m01',-25.5,-51.4,190),('rb_stand_f03',-26.6,-51.0,200),('rb_walk_m04',-20.5,-49.0,215),('rb_walk_f02',-21.3,-48.2,215),(M2+'@photo',-17.0,-45.0,205),
 # square in front of the hub
 (F1+'@greet',-9.0,-46.5,50),(M1+'@greet',-8.15,-45.65,228),('rb_stand_m02',-7.3,-47.0,140),('rb_child_walk_m01',-3.0,-44.5,60),(CF+'@run',-1.2,-45.6,70),(F1+'@wave',-14.0,-41.5,210),
 ('wheelchair',2.5,-47.8,225),('rb_chair_m02',2.5,-47.8,225,dict(up=.02)),(F1,3.6,-46.6,215),
 (M1+'@ride:40',22.0,-49.0,185),('bicycle',22.0,-49.0,185),(F1+'@ride:120',26.5,-49.6,185),('bicycle',26.5,-49.6,185),(CM+'@ride:80',29.5,-48.6,185,dict(s=.95)),('bicycle',29.5,-48.6,185,dict(s=.74)),
 (M2+'@lead',12.2,-49.2,190),('dog',10.9,-49.5,185),
 # lawn on the left
 (M1+'@lawn',6.0,-66.0,20),(F1+'@lawn',7.6,-65.0,20),('rug',14.0,-57.2,25),(F1+'@cross',13.2,-56.6,-30),(M2+'@cross',14.8,-57.8,150),(CF+'@cross',14.5,-56.4,215),('basket',14.0,-57.3,40),
 (CM+'@run',0.4,-58.5,40),(CF+'@run',1.6,-55.6,45),(M1+'@run',-1.0,-61.5,40),(F1+'@readlawn',22.5,-58.0,-20),
 # hub steps and paths
 ('rb_walk_m01',11.0,-17.5,45),('rb_walk_f02',10.2,-20.5,50),('rb_walk_m02',11.2,-34.5,45),('rb_walk_f01',10.4,-35.6,45),(F1+'@push',20.0,-3.6,20),('stroller',20.7,-3.3,20),
 (M1+'@run',36.0,-36.5,30),(F1+'@run',37.6,-31.6,55),('rb_walk_m04',36.2,2.8,60),('rb_walk_f02',37.0,2.4,60),(M2+'@photo',33.9,6.5,150),(F1+'@squat',33.6,4.6,140),(CF+'@squat',34.3,3.7,140),
 # lawn before the hub: exercise, rest, play
 ('mat',28.6,19.6,0),(F1+'@warrior',28.6,19.6,-45),('mat',24.2,20.6,0),(F1+'@warrior',24.2,20.6,-45),('mat',26.6,21.0,0),(F1+'@bend',26.6,21.0,30),
 (M2+'@lie',32.0,13.5,40),(F1+'@readlawn',33.6,12.2,-15),(CM+'@run',25.2,31.6,40),(CF+'@skip',23.6,29.6,40),('rb_chair_m01',21.0,35.1,0),('rb_chair_f02',21.0,35.9,0),
 (M1+'@lawn',34.6,-31.0,30),(M2+'@knees',33.4,-29.6,-30),(F1+'@cross',35.4,-29.2,215),
 # between hub and courts
 ('rb_walk_m04',24.0,46.6,190),('rb_walk_f01',23.2,47.6,190),(M2+'@lead',34.0,47.0,20),('bicycle',34.6,46.4,20),(F1+'@wave',30.2,47.4,60),('rb_child_walk_f01',14.0,46.6,185),('rb_walk_f02',14.6,45.8,185),
 ('rb_chair_f04',7.3,52.0,90),('rb_chair_m04',12.9,52.0,90),
 # small court
 (M1+'@kick',21.6,53.6,5),(M2+'@guard',26.6,54.4,185),(CM+'@run',22.4,55.0,20),('ball',23.4,53.8,0,dict(up=1.0)),
 # big court
 (M1+'@kick',26.4,69.0,80),('ball',26.2,70.6,0,dict(up=.05)),(M2+'@guard',25.6,71.8,250),(F1+'@run',23.6,66.6,70),(M1+'@run',28.9,66.0,85),(M2+'@run',22.8,73.6,240),(F1+'@guard',26.0,77.4,265),(M1+'@guard',25.9,62.8,85),(M2+'@run',29.0,74.4,250),
 ('rb_stand_m02',32.4,68.0,170),('rb_stand_f03',32.6,69.0,175),(CF+'@child_up',32.4,70.4,175),
 # playground
 (CF+'@cross',5.7,76.5,0,dict(up=.80)),(CM+'@child_up',3.6,76.9,-20,dict(up=1.5)),(CF+'@child_up',3.5,80.6,50,dict(up=.86,s=.95)),(CM,3.5,72.8,50,dict(up=.76)),(CF+'@run',7.0,73.6,20),
 (CF+'@squat',.6,57.2,20,dict(up=.22)),(CM+'@squat',1.4,58.2,200,dict(up=.22)),(CF+'@cross',4.3,57.3,-20,dict(up=.20)),(CM+'@push',6.2,58.6,200),(CM+'@child_up',2.4,61.7,-30,dict(up=1.1)),(CF,4.9,63.6,30),
 (CM+'@skip',10.2,63.6,60,dict(up=.26)),('rb_child_table_m02',10.1,70.8,30,dict(up=.32)),(F1,8.2,68.4,20),('rb_chair_f03',-2.7,61.0,0),('rb_chair_m03',-2.7,62.0,0),(M1+'@hold',8.0,79.0,60),
 # path behind
 ('rb_walk_m02',-13.2,36.0,45),('rb_walk_f02',-12.4,35.2,45),(M1+'@ride:200',-10.0,68.0,60),('bicycle',-10.0,68.0,60),('rb_walk_f01',-8.8,75.0,235),
 # sitting on the timber steps
 ('rb_chair_f01',-28.05,-44.2,-10,dict(up=-.45)),('rb_chair_m04',-27.2,-41.0,0,dict(up=-.45)),('rb_chair_f03',-28.1,-41.4,-15,dict(up=-.45)),('rb_chair_m02',-25.6,-39.5,-70,dict(up=-.45)),('rb_chair_f04',-24.6,-39.4,-80,dict(up=-.45)),
 ('rb_chair_f02',-17.9,53.5,0,dict(up=-.45)),('rb_chair_m03',-17.9,54.6,-10,dict(up=-.45)),('rb_chair_m01',-15.5,59.5,-75,dict(up=-.45)),
]
