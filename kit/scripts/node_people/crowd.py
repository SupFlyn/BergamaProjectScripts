# shared helpers of the people lists n2.py ... n6.py
M1,M2,F1,CF,CM='rb_walk_m01','rb_walk_m02','rb_stand_f01','rb_child_walk_f01','rb_child_walk_m01'
T=['rb_table_m01','rb_table_f01','rb_table_m05','rb_table_f04','rb_table_m02','rb_table_f03','rb_table_m03','rb_table_f05','rb_table_m06','rb_table_f02','rb_table_m04','rb_table_f06']
W=['rb_walk_m01','rb_walk_f01','rb_walk_m04','rb_walk_f02','rb_walk_m02']; C=['rb_chair_f01','rb_chair_m03','rb_chair_f03','rb_chair_m01','rb_chair_f02','rb_chair_m04','rb_chair_f04','rb_chair_m02']; ST=['rb_stand_m01','rb_stand_f03','rb_stand_m02','rb_stand_f01']
import math
class Crowd(list):
    k=0
    def _n(s,L): s.k+=1; return L[s.k%len(L)]
    def walk(s,x,y,h,n=1):              # n people side by side
        for i in range(n): a=math.radians(h+90); s.append((s._n(W),x+.75*i*math.cos(a)+.2*i*math.cos(math.radians(h)),y+.75*i*math.sin(a)+.2*i*math.sin(math.radians(h)),h))
    def sit(s,x,y,h,n=1,up=0,step=.75):  # n people side by side on a bench
        for i in range(n): a=math.radians(h+90); q=(i-(n-1)/2)*step; s.append((s._n(C),x+q*math.cos(a),y+q*math.sin(a),h,dict(up=up)))
    def talk(s,x,y,n=2,r=.55,h0=20):
        for i in range(n): a=h0+360*i/n; s.append((s._n(ST)+'' if i%2 else F1+'@greet' if n==2 else s._n(ST),x+r*math.cos(math.radians(a)),y+r*math.sin(math.radians(a)),a+180))
    def table(s,x,y,seats=((1.1,0),(-1.1,0),(0,1.1))):
        for dx,dy in seats: s.append((s._n(T),x+dx,y+dy,math.degrees(math.atan2(-dy,-dx))))
    def bike(s,x,y,h,who=M1,p=60): s+= [(who+'@ride:%d'%p,x,y,h),('bicycle',x,y,h)]
    def pram(s,x,y,h): a=math.radians(h); s+=[(F1+'@push',x,y,h),('stroller',x+.8*math.cos(a),y+.8*math.sin(a),h)]
    def dog(s,x,y,h): a=math.radians(h); s+=[(M2+'@lead',x,y,h),('dog',x+1.3*math.cos(a),y+1.3*math.sin(a),h)]
    def rug(s,x,y,h=20): s+=[('rug',x,y,h),(F1+'@cross',x-.8,y+.6,-30),(M2+'@cross',x+.8,y-.6,150),(CF+'@cross',x+.5,y+.8,215),('basket',x,y,40)]
    def wheel(s,x,y,h): s+=[('wheelchair',x,y,h),('rb_chair_m02',x,y,h,dict(up=.02))]
    def play(s,x,y,h=40): s+=[(CM+'@run',x,y,h),(CF+'@run',x+1.6,y+2.2,h+5)]
