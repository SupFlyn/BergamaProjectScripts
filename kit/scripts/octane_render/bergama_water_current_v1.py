# -*- coding: utf-8 -*-
"""Bergama: surface of a slow shallow river, calculated.  v1, 31 Dec 2026.  Module, numpy only.
standing()  waves that stand in the current around stones; smooth water elsewhere (drawn ripples were turned down by Aras on 29 Dec, their code is in git, PR 1868)
caustic()   light of the sun on the bed, reckoned from the surface (mean 1)"""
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
def standing(solid,size,direction,speed,mean=.55,depth=.30):
    """31 Dec 2026, after Aras on every drawn ripple: "the ripples are still fake AF".  Nothing drawn: the waves that stand in a current around things that stick out of it.
    solid: share of each cell that is stone, n x n; speed: map of the local speed, middle 1; -> height in metres
    steady linear theory of gravity and capillary waves (Rayleigh, Lamb): (g k + s k^3) tanh(k d) against (k U)^2, damped; push of the water on a stone = under half of U^2 / 2, as our stones are rounded (look choice).
    calculated for four speeds and mixed by the local one.  mean speed is a look choice, no measurement"""
    n=solid.shape[0];kx,ky=np.meshgrid(2*np.pi*np.fft.rfftfreq(n,size/n),2*np.pi*np.fft.fftfreq(n,size/n));k=np.maximum(np.hypot(kx,ky),1e-3)
    K=k*np.tanh(k*depth);w2=(9.81+7.3e-5*k*k)*K;along=kx*direction[0]+ky*direction[1];S=np.fft.rfft2(solid)*np.exp(-.5*(k*.035)**2)
    V=(.36,.48,.62,.80);H=[]
    for U in V:
        mu=.30+4e-4*k*k
        e=np.fft.irfft2(S*(U*U/4.6)*K/(w2-(along*U)**2+2j*mu*along*U),(n,n))
        H.append(e.astype(np.float32))
    s=np.clip(speed*mean,V[0],V[-1]-1e-4);out=np.zeros((n,n),np.float32)
    for a in range(3):
        t=(s-V[a])/(V[a+1]-V[a]);m=(t>=0)&(t<1);out+=np.where(m,H[a]*(1-t)+H[a+1]*t,0)
    gy,gx=np.gradient(out,size/n);q=np.hypot(gx,gy);b=np.minimum(1,.30/np.maximum(q,1e-6))      # no wave steeper than it can stand
    F=np.exp(-.5*(k*.12)**2);b=np.fft.irfft2(np.fft.rfft2(b)*F,(n,n))
    return (out*np.clip(b,0,1)).astype(np.float32)
