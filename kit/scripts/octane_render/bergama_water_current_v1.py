# -*- coding: utf-8 -*-
"""Bergama: surface of a slow shallow river seen from above.  v1, 29 Dec 2026.  Module, numpy only.
Why     Aras 29 Dec on ripples that are the same everywhere: "The effect itself is not realistic"; target = his photo aras_flow_turquoise_river.png
surface()  height in metres: lines of current that bend round the rocks, slow swirls, smooth and rippled places, broken water behind rocks
caustic()  light of the sun on the bed, reckoned from that surface (mean 1)
All sizes and strengths are look choices, no measurement."""
import numpy as np, math
def up(a,n):
    i=np.clip((np.arange(n)+.5)*a.shape[0]/n-.5,0,a.shape[0]-1.001);k,f=i.astype(int),(i%1).astype(np.float32)
    a=a[k]*(1-f)[:,None]+a[k+1]*f[:,None];return a[:,k]*(1-f)+a[:,k+1]*f
def sst(a,b,x):
    t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def noise(seed,short,long_,size,n,p=1.2):
    k=np.fft.fftfreq(n,size/n);q=np.hypot(*np.meshgrid(k,k));q[0,0]=1e-6
    mid,wide=-.5*(math.log(short)+math.log(long_)),.5*math.log(long_/short)
    A=np.exp(-.5*((np.log(q)-mid)/(wide*.75))**2)/q**p
    r=np.random.default_rng(seed);h=np.fft.ifft2(A*(r.standard_normal((n,n))+1j*r.standard_normal((n,n)))).real
    return (h/h.std()).astype(np.float32)
def sample(a,x,y,size):
    n=a.shape[0];q=np.clip((x/size+.5)*n-.5,0,n-1.001);p=np.clip((y/size+.5)*n-.5,0,n-1.001)
    i,j=q.astype(np.int32),p.astype(np.int32);s,t=(q-i).astype(np.float32),(p-j).astype(np.float32)
    return (a[j,i]*(1-s)+a[j,i+1]*s)*(1-t)+(a[j+1,i]*(1-s)+a[j+1,i+1]*s)*t
def field(rocks,size,n,direction,seed=5,swirls=26,wet=None):
    """unit-ish velocity on n x n: along direction, round every rock (doublet), with slow swirls behind rocks and at random"""
    g=((np.arange(n)+.5)/n-.5)*size;X,Y=np.meshgrid(g,g)
    dx,dy=direction
    psi=noise(seed,1.5,6,size,n)*.24+noise(seed+1,.5,1.6,size,n)*.030      # stream function: meanders
    r=np.random.default_rng(seed)
    V=[]
    for x,y,L in rocks:
        for s in (1,-1):
            d=r.uniform(.8,1.8)*L; V.append((x+dx*d-dy*s*.35*L,y+dy*d+dx*s*.35*L,.5*L,s*.10*L))
    for _ in range(swirls):
        V.append((*r.uniform(-size/2,size/2,2),r.uniform(.25,.80),r.choice((-1,1))*r.uniform(.08,.24)))
    for x,y,a,k in V:
        psi+=k*np.exp(-((X-x)**2+(Y-y)**2)/(2*a*a))
    across=X*-dy+Y*dx
    psi=psi+across
    for x,y,L in rocks:                                     # no flow through a rock
        q=(X-x)**2+(Y-y)**2;c=(X-x)*-dy+(Y-y)*dx;R=.55*L
        psi-=c*np.minimum(R*R/np.maximum(q,1e-6),1)
    h=size/n;py,px=np.gradient(psi,h)
    return py.astype(np.float32),-px.astype(np.float32)     # u,v; sign fixed below
def lic(src,u,v,size,length,step):
    """noise drawn out along the flow lines"""
    n=src.shape[0];g=(((np.arange(n)+.5)/n-.5)*size).astype(np.float32);X,Y=np.meshgrid(g,g)
    m=np.hypot(u,v)+1e-4;U,W=u/m,v/m;out=src.copy();w=1.0
    K=int(length/step)
    for s in (1,-1):
        x,y=X.copy(),Y.copy()
        for k in range(1,K+1):
            a,b=sample(U,x,y,size),sample(W,x,y,size)
            x+=s*step*a;y+=s*step*b
            c=.5*(1+math.cos(math.pi*k/(K+1)));out+=c*sample(src,x,y,size);w+=c
    out/=w;out-=out.mean();return out/out.std()
def caustic(h,depth,sun,size,n,blurpx=1.2,index=1.333):
    """light on the bed, mean 1: sun rays bent by the surface, counted where they land; periodic edges cut by the caller"""
    N=h.shape[0];d=size/N;gy,gx=np.gradient(h,d);z=np.sqrt(1+gx*gx+gy*gy);nx,ny,nz=-gx/z,-gy/z,1/z
    s=np.array(sun,float);s/=np.linalg.norm(s);i=-s;c=-(i[0]*nx+i[1]*ny+i[2]*nz);e=1/index
    k=np.sqrt(np.maximum(1-e*e*(1-c*c),0));f=e*c-k
    tx,ty,tz=e*i[0]+f*nx,e*i[1]+f*ny,e*i[2]+f*nz
    g=(np.arange(N)+.5)*d;X,Y=np.meshgrid(g,g)
    x=((X+tx/-tz*depth)%size)/size*n;y=((Y+ty/-tz*depth)%size)/size*n
    x-=.5;y-=.5;a,b=np.floor(x).astype(int),np.floor(y).astype(int);s_,t_=x-a,y-b;o=np.zeros(n*n)
    for q,p,w in((0,0,(1-s_)*(1-t_)),(1,0,s_*(1-t_)),(0,1,(1-s_)*t_),(1,1,s_*t_)):
        o+=np.bincount((((b+p)%n)*n+(a+q)%n).ravel(),w.ravel(),n*n)
    o=o.reshape(n,n);o/=o.mean()
    F=np.exp(-2*(math.pi*blurpx)**2*(np.fft.fftfreq(n)[:,None]**2+np.fft.rfftfreq(n)[None]**2))
    return np.fft.irfft2(np.fft.rfft2(o)*F,o.shape).astype(np.float32)
def surface(rocks,size,n,direction,P):
    m=n//2;u,v=field(rocks,size,m,direction)
    if u.mean()*direction[0]+v.mean()*direction[1]<0:u,v=-u,-v
    speed=np.hypot(u,v);d=size/n
    unit=lambda h:h/np.hypot(*np.gradient(h,size/h.shape[0])).std()
    a=unit(lic(noise(21,.10,.40,size,m),u,v,size,P['len'],.05))      # soft lines of current, short
    b=unit(lic(noise(22,.5,1.6,size,m),u,v,size,1.2,.08))            # wide folds
    live=sst(-.5,1.6,lic(noise(23,.9,3.0,size,m),u,v,size,1.2,.1)*.8+noise(25,.3,1.2,size,m)*.45)
    live=up(live.astype(np.float32),n)
    rip=unit(noise(24,.08,.30,size,n))                        # finer ripples: normal picture of the water
    h=P['thread']*up(a,n)*(.10+.90*live)+P['band']*up(b*(.25+.75*sst(-.9,1.1,noise(27,2.0,6.0,size,m))),n)+P['ripple']*rip*(.18+.82*live)
    g=((np.arange(n)+.5)/n-.5)*size;dx,dy=direction
    for x,y,L in rocks:                                     # broken water behind a rock, a small pillow before it; only the window round the rock
        i0,i1=(int(np.clip((c+size/2)/size*n,0,n)) for c in (x-5*L,x+5*L));j0,j1=(int(np.clip((c+size/2)/size*n,0,n)) for c in (y-5*L,y+5*L))
        X,Y=np.meshgrid(g[i0:i1],g[j0:j1])
        p,q=(X-x)*dx+(Y-y)*dy,(X-x)*-dy+(Y-y)*dx
        w=np.abs(q)-.38*L*np.sqrt(np.clip(1+p/L*1.6,0,None))
        e=np.exp(-(w/(.10+.05*np.maximum(p,0)))**2)*sst(-.7*L,0,p)*np.exp(-np.maximum(p,0)/(1.6*L))
        inside=np.exp(-(q/(.45*L))**2)*sst(0,.6*L,p)*np.exp(-np.maximum(p,0)/(1.3*L))
        far=1-sst(3.2*L,4.8*L,np.hypot(X-x,Y-y))
        h[j0:j1,i0:i1]+=(P['wake']*rip[j0:j1,i0:i1]*(1.2*e+.9*inside)+.012*L*e)*far
    return h.astype(np.float32),u,v,live
