# block centre moved 22 m along the bank (coordinates below: old y - 22; block itself moved 19 m, so + 3)
_p,_g=put,ground
def put(col,m,x=0,y=0,z=0,h=0): _p(col,m,x,y+3,z,h)
def ground(x,y): return _g(x,y+3)
planterbench(-11,52,163); planterbench(-16,63.5,163); kiosk(40.5,-62.5,92); rack(42.5,-51,95,9)
bench(24.5,-14.4,75); table(15.8,-10.5,-45)
# bicycle hub in the first canopy bays: two double rows of stands, repair place with work bench, long bench on the edge (as on the masterplan)
AX=113
def along(x,y,s,t=0): a=math.radians(AX); return x+s*math.cos(a)+t*math.sin(a),y+s*math.sin(a)-t*math.cos(a)
rack(*along(5.6,13.2,0),AX,11); rack(*along(10.6,9.0,1.0),AX,6)
q=along(8.4,20.2,0); z=ground(*q); put(W,bx(2.6,.75,.07,(0,0,.88)),*q,z,AX); [put(Gy,bx(.07,.65,.85,(i,0,.43)),*q,z,AX) for i in(-1.2,0,1.2)]; put('hex_8B2D2D',bx(.5,.3,.25,(-.8,0,1.04)),*q,z,AX); put('hex_5C7A86',bx(.35,.3,.18,(.5,0,1.0)),*q,z,AX)
for s in(-1.2,1.4):
    q=along(11.2,17.6,s); z=ground(*q); put(Gy,t((0,0,0),(0,0,1.15),.035,10),*q,z,AX); put(Gy,t((0,0,1.12),(.45,0,1.12),.025,8),*q,z,AX); put(Gy,trimesh.creation.cylinder(.28,.03,sections=20),*q,z+.02)
bench(15.4,21.5,113-0,8.0); bench(8.4,39.5,113,4.2)
bed(11.6,31.5,113,7.0,2.4,'hex_66763F','hex_8A7BA8')
cafe(18.0,27.4,10); cafe(16.2,31.0,50)
