"""박사: 성인 남자 몸, 뻗친 짙은 머리와 흰 줄, 청록 사각 안경과 둥근 안경, 셔츠·조끼·넥타이·가운. python3 doctor3d.py → pack.py doctor"""
import json,numpy as np
import body3d as b3
import wear3d as w3
from body3d import *
from sia3d import ear
clip=np.clip
B=dict(HARU,bust=((4.9,116.,3.9),(5.4,5.3,3.7)),glute=((5.6,82.6,-3.),(6.2,7.,5.9)),
 torso=[(74,12.9,-7.,7.2),(82,13.2,-7.2,7.4),(88.8,12.4,-6.9,7.3),(94,11.6,-6.3,7.2),(100,10.9,-6.1,7.1),(106,11.,-6.5,7.4),(112,11.3,-7.3,7.8),(118,11.,-7.9,7.4),(123.5,9.5,-7.8,5.9),(128,6.8,-6.6,3.5),(131,4.7,-5.4,1.9)],
 leg=[(y,i+.25*(y<60),o-(1.1*clip((y-52)/20,0,1)),b,f-.5*(y>60)) for y,i,o,b,f in HARU['leg']])
w3.B=B
def head(P):   # 여자 얼굴보다 길고 턱이 각진 어른 얼굴
    S=lim(P);d=ell(P,(0,149.6,-.8),(8.1,9.6,9.2));d=sm(d,ell(P,(0,142.9,1.5),(7.3,7.,6.7)),3.)
    d=sm(d,cone(S,(3.4,138.6,3.6),(0,136.6,5.2),2.3,1.9),3.2);d=sm(d,cone(P,(0,145.2,7.3),(0,141.2,8.75),.5,.62),1.5)
    d=smax(d,-ell(S,(3.9,145.2,10.9),(3.4,2.6,2.6)),1.6);d=sm(d,neck(P)-.35,1.3)
    return d
def curve(L):
    out=[]
    for p,R,nv in L:
        p=np.array(p,float);t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];q=np.linspace(0,t[-1],int(3.4*len(p)));out.append((I(t,p)(q),np.maximum(I(t,np.array(R,float))(q),.14),nv))
    return out
def dv(az,el):return np.array((np.sin(az)*np.cos(el),np.sin(el),np.cos(az)*np.cos(el)))
def lock(a,b,mid,tip,r,nv=0,start=-.6,n=8):
    """머리 겉면의 한 점에서 다른 점까지 지나가다 끝이 밖으로 뻗는 다발"""
    u,v=dv(*a),dv(*b);w=np.arccos(clip(u@v,-1,1));P=[];R=[]
    for i in range(n):
        t=i/(n-1);d=(np.sin((1-t)*w)*u+np.sin(t*w)*v)/np.sin(w);l=start+(mid-start)*np.sin(min(1,t*1.6)*np.pi/2)+(tip-mid)*max(0,(t-.45)/.55)**1.5;P.append(HC+(HR+l)*d);R.append(r*(.62+.5*np.sin(np.pi*min(1,t*1.15)))*(1 if t<.55 else ((1-t)/.45)**.72))
    return P,R,nv
def strands():
    L=[];rng=np.random.RandomState(11)
    # 이마선에서 위로 넘긴 앞머리. 가운데는 흰 줄
    for az,el,b,mid,tip,r,nv in((-.98,.34,(-1.9,.62),1.4,5.,1.9,0),(-.78,.42,(-1.75,.92),1.9,5.2,2.,0),(-.55,.47,(-1.5,1.16),2.5,5.4,2.05,0),(-.33,.48,(-.95,1.36),3.,5.2,1.95,0),(-.12,.42,(.5,1.34),3.3,5.,1.55,1),(.06,.38,(1.0,1.2),3.5,5.2,1.6,1),(.2,.47,(1.3,1.02),3.2,5.,1.35,1),(.4,.52,(1.45,.86),2.9,5.2,1.9,0),(.62,.5,(1.6,.62),2.4,5.4,1.95,0)):L.append(lock((az,el),b,mid,tip,r,nv))
    L.append(lock((.5,.62),(1.02,-.12),1.1,1.1,1.5));L.append(lock((.74,.6),(1.24,-.3),1.,1.5,1.5));L.append(lock((-.9,.42),(-1.24,-.16),.5,.9,1.3))   # 관자놀이로 내려온 다발
    for s in(-1,1):   # 옆으로 뻗은 끝
        for az,el,b,tip,r in((1.2,.5,(1.75,.3),5.8,1.95),(1.3,.25,(1.9,.02),5.4,1.9),(1.42,.05,(2.02,-.2),4.4,1.7),(1.1,.75,(1.72,.62),5.6,1.9)):L.append(lock((az*s,el),((b[0]+rng.uniform(-.06,.06))*s,b[1]),1.1,tip+rng.uniform(-.6,.6),r))
        L.append(([(8.1*s,148.6,1.9),(8.4*s,145.8,2.2),(8.1*s,142.6,2.4)],[1.1,.8,.14],0))
    for row,(e0,e1,tip,n) in enumerate(((1.38,.5,4.8,7),(1.02,.02,4.6,8),(.62,-.4,3.4,8),(.12,-.78,1.4,8))):   # 뒷머리
        for i in range(n):
            az=1.75+(2*np.pi-3.5)*(i+.5*(row%2))/(n-.5);L.append(lock((az,e0),(az+rng.uniform(-.2,.2),e1),1.,tip+rng.uniform(-.7,.7),2.25))
    for x,y,z,t in((5.2,131.2,-14.2,0),(7.8,132.6,-13.,1),(6.9,129.4,-12.4,2),(3.6,129.8,-13.6,3),(8.4,135.4,-12.4,4)):   # 목 뒤로 짧게 묶은 머리
        L.append(([(1.2,140.4,-9.6),(3.2,138.6,-11.6),((3.2+x)/2+.6,(138.6+y)/2+.6,(-11.6+z)/2-.4),(x,y,z)],[1.,1.6,1.35,.14],0))
    return curve(L)
ST=None
def hair(P,tag=False):
    global ST
    if ST is None:ST=strands()
    th=np.arctan2(P[...,0],P[...,2]+1.2);a=abs(th);Y=P[...,1]
    lo=np.where(a<.95,154.6-.9*np.cos(a*3.3)-3.4*clip((a-.5)/.45,0,1),np.where(a<1.45,151.5-(a-.95)*8.2,np.where(a<1.9,147.4,147.4-(a-1.9)*9)));c=smax(ell(P,HC,HR),lo-Y,.6);c=smax(c,-ell(P,(0,149.6,-.8),(7.7,9.3,8.8)),.3);p=c;q=np.full(c.shape,1e3,np.float32)
    for pts,R,nv in ST:
        d=chain(P,pts,R,.04)
        if nv:q=np.minimum(q,d)
        else:p=sm(p,d,.3)
    return clip((p-q)/.5+.5,0,1) if tag else sm(p,q,.25)
def lensq(P,cx,cy,a):
    S=lim(P);q=S-np.array((cx,cy,9.15),np.float32);return S,q[...,0]*np.cos(a)-q[...,2]*np.sin(a),q[...,1],q[...,0]*np.sin(a)+q[...,2]*np.cos(a)
def temples(S,y,r):return chain(S,[(7.15,y,8.),(8.15,y,5.2),(8.75,y-.1,1.),(8.9,y-.3,-1.6)],[r]*4,.1)
def glass(P):   # 청록 사각 안경
    S,u,v,n=lensq(P,4.15,144.65,.27);w=3.15+.14*v;qx=abs(u)-(w-.75);qy=abs(v)-1.3;r=np.hypot(np.maximum(qx,0),np.maximum(qy,0))+np.minimum(np.maximum(qx,qy),0)-.75
    d=np.hypot(r,n*.9)-.27;d=np.minimum(d,chain(S,[(0,145.35,9.95),(1.2,145.25,9.85)],[.34,.34],.1));return np.minimum(d,temples(S,145.5,.34))
def glassr(P):   # 둥근 금속 안경
    S,u,v,n=lensq(P,4.05,144.6,.27);d=np.hypot(np.hypot(u,v)-2.9,n)-.22;d=np.minimum(d,chain(S,[(0,145.5,9.95),(1.25,145.1,9.85)],[.2,.2],.1));return np.minimum(d,temples(S,145.1,.2))
def front(x,y,f):   # 앞면의 z
    z=np.linspace(0,18,720);D=f(np.stack([np.full(720,x),np.full(720,y),z],-1).astype(np.float32));k=np.where(D<0)[0];return z[k.max()] if len(k) else 3.
def shirtbody(P):return torso(P,B,1.2)-.45
def dshirt(P):   # 단추를 다 채운 긴소매 셔츠
    y=P[...,1];S=lim(P);u=sm(shirtbody(P)+.3,w3.sleeves(P,[3.5,3.75,3.7,3.45,3.35,2.95,2.35],7,.2,0),3.2)-.3;u=smax(u,98.-y,.4);u=w3.collar(P,u,(4.6,5.6,5.4),(0,134.6,.4));u=smax(u,y-130.3,.3)
    c=chain(S,[(.3,131.6,-6.1),(3.4,131.5,-5.),(4.6,131.4,-2.),(4.2,130.5,1.1),(2.9,129.4,3.6),(3.2,127.2,5.6),(3.9,124.6,7.1)],[1.,1.05,1.05,1.05,1.15,1.05,.16],.04);return sm(u,smax(c,-ell(P,(0,133.6,-.6),(3.5,5.,4.1)),.3),.3)
def vest(P):
    y=P[...,1];S=lim(P);x=S[...,0];d=shirtbody(P)-.55-.55*clip(P[...,2]/3,0,1);d=sm(d,cone(S,(3.,127.6,-2.6),(9.8,125.6,-1.9),2.3,1.9),3.)
    d=smax(d,x-(11.9-.11*(y-112)*(y>112)),.5);d=smax(d,-ell(S,(14.6,119.6,-1.),(4.7,9.,9.)),.5)
    hem=np.where(P[...,2]>0,91.2-3.*clip(1-abs(x-2.8)/3.2,0,1),91.6);d=smax(d,hem-y,.35);d=smax(d,-ell(P,(0,134.,-.6),(7.1,7.8,7.6)),.4);return np.where(P[...,2]>0,smax(d,(y-110.6)*.36-x,.3),d)
TY=np.arange(96,130,2.);TZ=None
def necktie(P):
    global TZ
    if TZ is None:TZ=np.array([front(0,y,shirtbody) for y in TY])+.28;TZ=np.where(TY>124,np.maximum(TZ,5.4),TZ)
    x=abs(P[...,0]);y=P[...,1];z=P[...,2]-np.interp(y,TY,TZ);w=np.interp(y,[97,99.6,116,123.6],[.2,2.75,2.35,1.2])
    b=smax(smax(x-w,abs(z)-(.55-.07*np.minimum(x,3)),.3),smax(y-124.2,97.-y,.2),.3);k=np.interp(y,[123.,128.],[1.35,2.2]);n=smax(smax(x-k,abs(z-.45)-1.05,.5),smax(y-128.,123.1-y,.3),.4);return sm(b,n,.12)*.8
def dslacks(P):   # 곧게 떨어지는 바지
    y=P[...,1];S=lim(P);g=[(a,min(b,3.3) if a<58 else b,max(c+.6,13.7),min(e-.9,-6.4),max(f+.7,4.9)) for a,b,c,e,f in B['leg']];g=[(4.,3.3,13.9,-6.9,5.6)]+g
    d=smax(smax(sm(torso(P,B),tube(S,g,2.3,3.,90.),2.2)-.4,4.6-y,.3),y-99.6,.4);d=d+.22*np.sin(y*.8+S[...,0]*.35)*clip((20-y)/9,0,1)
    bl=smax(torso(P,B)-.85,abs(y-98.)-1.35,.3);return sm(d,bl,.2)
def labcoat(P):
    d=w3.coat(P,53,.2,(4.8,6.4),0.);S=lim(P);y=P[...,1];o=4.8+1.6*clip((122-y)/69,0,1)
    v=smax(smax(shirtbody(P)-1.75,y-127.5,.8),88-y,1.);v=np.where(P[...,2]>1,smax(v,o-S[...,0],.3),9.);d=smax(sm(d,v,1.2),y-130.9,.3);z=lambda x,y:front(x,y,lambda Q:w3.coat(Q,53,.2,(0.,0.),0.))
    global LP
    if LP is None:LP=[(.3,131.2,-7.1),(3.4,131.2,-6.3),(5.5,130.6,-3.7),(6.1,129.2,.4)]+[(x,y,z(x,y)+.35) for x,y in((6.7,124.4),(7.4,119.),(6.9,113.6),(5.9,107.))]
    l=chain(S,LP,[1.15,1.2,1.3,1.4,1.3,1.5,1.2,.2],.04);nt=cone(S,(10.4,121.3,z(9.4,121.3)+.3),(8.1,119.9,z(8.1,120.)+.3),.5,.3);return sm(d,smax(l,-nt,.2),.6)
LP=None
def build():
    M={};W={}
    M['body']=mesh(lambda P:body(P,B),(-44,6.,-13),(44,137.6,16),.7);W['body']=body(M['body'][0],B)[1]
    M['head']=mesh(head,(-10,131,-11),(10,161,12),.34)
    for k,kd in(('hand','rest'),('fist','fist'),('open','open')):M[k]=mesh(lambda P:hand(P,B,kd),(-56,72,-9),(56,100,10),.34)
    M['foot']=mesh(lambda P:foot(P,B),(-17,-.6,-9),(17,11.5,17),.42)
    M['hairL']=mesh(lambda P:hair(P)+.00137,(-20,126,-20),(20,172,16),.42);W['hairL']=hair(M['hairL'][0],True)
    v,n,t=mesh(ear,(-12,138,-4),(12,149,4),.22);g=np.sign(v[:,0]);M['ear']=(np.stack([g*(8.05+(abs(v[:,0])-8.9)*.85),144.2+(v[:,1]-144.2)*.92,v[:,2]*.95-.3],-1).astype(np.float32),n,t);M['glass']=mesh(glass,(-11,140,-3),(11,149,12),.16);M['glassr']=mesh(glassr,(-11,140,-3),(11,149,12),.13)
    G=dict(dshirt=(dshirt,(-46,92,-13),(46,136,16),.56),vest=(vest,(-16,86,-13),(16,134,16),.42),necktie=(necktie,(-5,95,0),(5,130,14),.2),dslacks=(dslacks,(-19,2,-13),(19,101,13),.68),labcoat=(labcoat,(-46,50,-20),(46,135,18),.63),loafers=(lambda P:w3.shoe(P,8.4),(-19,-1,-9),(19,10,18),.42))
    for k,(f,lo,hi,h) in G.items():M[k]=mesh(f,lo,hi,h)
    for k,(v,n,t) in M.items():
        e=np.max([np.linalg.norm(v[t[:,i]]-v[t[:,(i+1)%3]],axis=1) for i in range(3)],0);M[k]=(v,n,t[e<3.]);assert len(v)<65536,(k,len(v))
        if k in G and k not in('necktie',):W[k]=clip(body(v,B)[0]/6,0,1)
    np.savez('doctor_all.npz',**{'w_'+k:v for k,v in W.items()},**{k+s:a for k,v in M.items() for s,a in zip(('_v','_n','_t'),v)});print({k:len(v[0]) for k,v in M.items()})
if __name__=='__main__':build()
