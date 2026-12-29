from pat import *
import re
s=json.load(open(D+'seat_squares.json'))
def frame(no):
    c=[c for c in d['canopies'] if c['canopy']==no][0];u=c['u'];v=(-u[1],u[0]);n=c['nodes']
    L=[(p[0]*u[0]+p[1]*u[1],p[0]*v[0]+p[1]*v[1]) for p in n];o=L[c['panels'][0]['nodes'][1]]
    mi=min(round((a-o[0])/3*2)/2 for a,b in L);mj=min(round((b-o[1])/3*2)/2 for a,b in L)
    return lambda x,y:((x*u[0]+y*u[1]-o[0])/3-mi,(x*v[0]+y*v[1]-o[1])/3-mj)
if __name__=='__main__':
  for no in range(1,15):
    f=frame(no);c=load(no);W=max(q[0] for q in c)+1;H=max(q[1] for q in c)+1
    print('canopy',no)
    m={k:('X' if len(v)==4 else 'D') for k,v in c.items()}
    for j in range(H-1,-1,-1): print('%2d '%j+''.join(m.get((i,j),'.') for i in range(W)))
    st={}
    for q in s:
        if q['canopy']==no:
            for n in q['seats']:
                if '@' in n:
                    a=list(map(int,re.findall(r'-?\d+',n.split('@')[1])));x=30300+(a[0]+a[3])/200;y=31800+(a[1]+a[4])/200;st[n.split(' BGA')[0].split('@')[0]+str(a[0])]=tuple(round(z,1) for z in f(x,y))
    print({k:v for k,v in st.items()}); print(Counter(re.sub(r'[\d-]+$','',n.split('@')[0].split(' BGA')[0]) for q in s if q['canopy']==no for n in q['seats']))
