"""사각형 면 머리 — 머리를 위도·경도 줄로 나눈 사각형 면으로 만들고, 눈과 입 자리는 비운 뒤 그 둘레를 고리 모양 줄로 채운다.
겉모양은 이 저장소의 머리 덩어리(body3d.skull)에 빛줄기를 쏘아 맞춘다. 다른 모델 데이터는 쓰지 않는다.
면을 눈·입 둘레로 돌리는 구성은 3D 캐릭터 모델링의 일반적인 방법이다."""
import numpy as np,sys,os
sys.path.insert(0,os.path.dirname(__file__))
from body3d import HARU,lim,ell,sm,smax,cone,neck
def skull(P,B):   # 귀를 뺀 머리 덩어리(귀는 따로 만든다)
    S=lim(P);d=ell(P,(0,149.6,-.8),(8.,9.6,9.1));d=sm(d,ell(P,(0,143.,1.9),(7.5,6.1,6.5)),3.);d=sm(d,ell(P,(0,138.1,4.6),(2.5,1.9,2.4)),5.)
    d=sm(d,cone(P,(0,142.4,7.3),(0,141.4,8.75),.3,.2),1.1);return sm(d,neck(P),1.3)
C0=np.array((0,146.5,.5));N=96;M=56;P0=8.;DP=2.625;DT=360./N
def hit(o,d,r0=17.,r1=1.5,n=80):
    """o에서 d 방향으로 바깥에서 안으로 들어오며 처음 만나는 겉면까지의 거리"""
    o=np.asarray(o,np.float32);d=np.asarray(d,np.float32);r=np.linspace(r0,r1,n,dtype=np.float32);S=skull(o[...,None,:]+r[:,None]*d[...,None,:],HARU)<0
    k=np.argmax(S,axis=-1);k=np.maximum(k,1);a=r[k-1];b=r[k]
    for _ in range(14):
        m=(a+b)/2;s=skull(o+m[...,None]*d,HARU)<0;b=np.where(s,m,b);a=np.where(s,a,m)
    return (a+b)/2
def front(xy):
    """앞에서 본 (x,y)에 해당하는 얼굴 겉면의 점"""
    o=np.c_[xy,np.full(len(xy),16.)];d=np.tile((0,0,-1.),(len(xy),1));return o+hit(o,d,0.,15.)[:,None]*d
def lens(a,A,Bu,Bl,px=.8,py=1.2):
    c,s=np.cos(a),np.sin(a);return np.c_[A*np.sign(c)*abs(c)**px,np.where(s>0,Bu,Bl)*np.sign(s)*abs(s)**py]
def build(eye=dict(c=(3.95,144.9),A=2.75,Bu=2.05,Bl=1.75),mouth=dict(c=(0,139.15),A=2.3,smile=.5),K=5):
    i=np.arange(M+1);j=np.arange(N);ph=np.radians(P0+DP*i)[:,None];th=np.radians((j-N//2)*DT)[None,:]
    D=np.stack([np.sin(ph)*np.sin(th),np.cos(ph)*np.ones_like(th),np.sin(ph)*np.cos(th)],-1);V=C0+hit(np.broadcast_to(C0,D.shape),D)[...,None]*D
    V=[tuple(p) for p in V.reshape(-1,3)];vid=lambda a,b:a*N+b%N;Q=[];tag=[0]*len(V)
    holes=[(27,42,N//2+2,N//2+18,'eye',1),(27,42,N//2-18,N//2-2,'eye',-1),(44,50,N//2-6,N//2+6,'mouth',0)]   # 눈과 입보다 넉넉하게 비운다
    inh=lambda a,b:any(h[0]<=a<h[1] and h[2]<=b<h[3] for h in holes)
    for a in range(M):
        for b in range(N):
            if not inh(a,b):Q.append((vid(a,b),vid(a,b+1),vid(a+1,b+1),vid(a+1,b)))
    parts={'skin':Q,'eyeball':[],'lid':[]}
    for i0,i1,j0,j1,kind,s in holes:
        loop=[vid(i0,b) for b in range(j0,j1)]+[vid(a,j1) for a in range(i0,i1)]+[vid(i1,b) for b in range(j1,j0,-1)]+[vid(a,j0) for a in range(i1,i0,-1)]
        B=np.array([V[k] for k in loop]);n=len(loop)
        if kind=='eye':cx,cy=eye['c'][0]*s,eye['c'][1]
        else:cx,cy=mouth['c']
        hw=(B[:,0].max()-B[:,0].min())/2;hh=(B[:,1].max()-B[:,1].min())/2;bx=(B[:,0].max()+B[:,0].min())/2;by=(B[:,1].max()+B[:,1].min())/2
        ang=np.arctan2((B[:,1]-by)/hh,(B[:,0]-bx)/hw)
        if kind=='eye':
            T=lens(ang,eye['A'],eye['Bu'],eye['Bl']);T[:,0]=np.where(s>0,T[:,0],T[:,0]);T=T+(cx,cy);T[:,1]+=.16*(T[:,0]-cx)*s   # 눈꼬리를 살짝 올린다
            sock=1.15
        else:
            T=lens(ang,mouth['A'],.05,.05,.9,1.);T[:,1]+=mouth['smile']*(T[:,0]/mouth['A'])**2-.12;T=T+(cx,cy);sock=.35
        prev=loop
        for k in range(1,K+2):
            t=min(k/K,1.);e=t*t*(3-2*t);xy=B[:,:2]*(1-e)+T*e
            if k==K+1:xy=(cx,cy)+(T-(cx,cy))*.93   # 눈꺼풀·입술 안쪽 벽
            p=front(xy);p[:,2]-=sock*t**3+(.55 if k==K+1 else 0)
            cur=list(range(len(V),len(V)+n));V+= [tuple(q) for q in p];tag+=[1 if k>=K else 0]*n
            for m in range(n):Q.append((prev[m],cur[m],cur[(m+1)%n],prev[(m+1)%n]))
            prev=cur
        if kind=='eye':   # 눈알: 눈꺼풀 뒤에 놓인 살짝 볼록한 판
            g=13;u=np.linspace(-1,1,g);X,Y=np.meshgrid(u*eye['A']*1.02,u*max(eye['Bu'],eye['Bl'])*1.05);xy=np.c_[X.ravel()+cx,Y.ravel()+cy+.1];z=front(np.array([[cx,cy]]))[0,2]-sock-.45
            zz=z-.55*((X.ravel()/(eye['A']*1.12))**2+(Y.ravel()/(eye['Bu']*1.15))**2);o=len(V);V+=[(a,b,c) for (a,b),c in zip(xy,zz)];tag+=[2]*(g*g)
            for a in range(g-1):
                for b in range(g-1):parts['eyeball'].append((o+a*g+b,o+a*g+b+1,o+(a+1)*g+b+1,o+(a+1)*g+b))
    return np.array(V),parts,np.array(tag)
if __name__=='__main__':
    V,P,T=build();print('정점',len(V),'사각형',{k:len(v) for k,v in P.items()})
    np.savez('quadhead_haru.npz',v=V,skin=np.array(P['skin']),eyeball=np.array(P['eyeball']),tag=T)
