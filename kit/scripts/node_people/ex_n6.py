# block 23.5 m deeper towards the river: its centre moved 11.75 m, old places below
_p,_g=put,ground
def put(col,m,x=0,y=0,z=0,h=0): _p(col,m,x-11.75,y,z,h)
def ground(x,y): return _g(x-11.75,y)
field(18.6,42.6,6,34,14,'hex_7F9A4A',None,1.1,.2)
field(16,54.6,6,13.5,4.6,'hex_5F7F3C','hex_A8574A',1.0,.2,1.8); field(16.7,60.0,6,13.5,4.6,'hex_8FA65A',None,.9,.16)
field(27.5,53.2,6,9.5,4.6,'hex_6E5A78',None,.9,.15); field(28.3,58.4,6,9.5,4.6,'hex_5F7F3C','hex_D3A24E',1.0,.2,1.6)
field(14.2,69.4,6,7,9.6,'hex_7F9A4A',None,.9,.15); field(24.8,76.6,6,8.0,26.5,'hex_6B8F45','hex_D3A24E',1.2,.22,2.2); field(33.2,75.8,6,7.2,26.5,'hex_9DB068',None,1.0,.18)
for i,(x,y) in enumerate(((39.6,70.4),(40.6,78.2),(41.6,85.4))): bed(x-1.7,y,96,6.4,1.4,('hex_7F9A4A','hex_5F7F3C','hex_8E6A7A')[i]); bed(x+.6,y,96,6.4,1.4,('hex_5F7F3C','hex_8FA65A','hex_7F9A4A')[i],'hex_A8574A')
table(8,36,96); bench(12.5,34.3,96)
# greenhouses: glazing bars on roofs and end walls, planting beds inside (the model has plain faces)
def house(c1,r1,c2,L,zf,ze,zr,n=12,col='hex_E8E4DA'):     # end wall corners c1,c2, ridge point r1, L = vector along the ridge
    P=lambda q,z,k:(q[0]+L[0]*k,q[1]+L[1]*k,z); b=lambda p,q,r=.035:put(col,t(p,q,r,6))
    for i in range(n+1): k=i/n; e=.06 if i in(0,n) else .035; b(P(c1,ze+.05,k),P(r1,zr+.05,k),e); b(P(r1,zr+.05,k),P(c2,ze+.05,k),e); b(P(c1,zf,k),P(c1,ze,k),e); b(P(c2,zf,k),P(c2,ze,k),e)
    for f in(0,.33,.66,1):
        for c in(c1,c2): q=(c[0]+(r1[0]-c[0])*f,c[1]+(r1[1]-c[1])*f); z=ze+(zr-ze)*f+.05; b(P(q,z,0),P(q,z,1),.06 if f in(0,1) else .035)
    for k in(-.004,1.004):
        for i in range(1,10):
            f=i/10; q=(c1[0]+(c2[0]-c1[0])*f,c1[1]+(c2[1]-c1[1])*f); b(P(q,zf,k),P(q,ze+(zr-ze)*(1-abs(2*f-1)),k))
        b(P(c1,zf+1.5,k),P(c2,zf+1.5,k))
    h=math.degrees(math.atan2(L[1],L[0]))
    for i,f in enumerate((.12,.31,.5,.69,.88)):
        q=(c1[0]+(c2[0]-c1[0])*f+L[0]/2,c1[1]+(c2[1]-c1[1])*f+L[1]/2); bed(*q,h,17,1.8,('hex_7F9A4A','hex_5F7F3C','hex_8FA65A')[i%3],('hex_A8574A',None,'hex_D3A24E')[i%3])
house((-38.85,44.4),(-35.25,51.1),(-31.7,57.85),(16.93,-9.03),49.95,53.0,54.5); house((-31.25,58.6),(-27.7,65.3),(-24.2,72.05),(16.93,-8.95),49.7,52.7,54.2)
