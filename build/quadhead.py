"""사각형 면 머리 — 머리를 위도·경도 줄로 나눈 사각형 면으로 만들고, 눈 자리는 비운 뒤 그 둘레를 고리 모양 줄로 채운다.
겉모양은 이 저장소의 머리 덩어리에 빛줄기를 쏘아 맞추고, 눈꺼풀 선은 화면에서 눈을 그리는 식과 같은 곡선을 쓴다.
면을 눈 둘레로 돌리는 구성은 3D 캐릭터 모델링의 일반적인 방법이며, 다른 모델 데이터는 쓰지 않는다."""
import numpy as np,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from body3d import HARU,lim,ell,sm,smax,cone,neck,mesh
def skull(P,B=None):   # 귀를 뺀 머리 덩어리(귀는 따로 붙인다)
    d=ell(P,(0,149.6,-.8),(8.,9.6,9.1));d=sm(d,ell(P,(0,143.,1.9),(7.5,6.1,6.5)),3.);d=sm(d,ell(P,(0,138.1,4.6),(2.5,1.9,2.4)),5.)
    d=sm(d,cone(P,(0,142.4,7.3),(0,141.4,8.75),.3,.2),1.1);return sm(d,neck(P),1.3)
def ear(P):S=lim(P);return smax(ell(S,(8.,144.2,-.8),(.9,2.6,1.6)),-ell(S,(9.,144.4,-.1),(.7,1.6,.9)),.3)
C0=np.array((0,146.5,.5));N=96;M=56;P0=8.;DP=2.625;DT=360./N
def hit(o,d,r0=17.,r1=1.5,n=80):
    """o에서 d 방향으로 바깥에서 안으로 들어오며 처음 만나는 겉면까지의 거리"""
    o=np.asarray(o,np.float32);d=np.asarray(d,np.float32);r=np.linspace(r0,r1,n,dtype=np.float32);S=skull(o[...,None,:]+r[:,None]*d[...,None,:])<0
    k=np.maximum(np.argmax(S,axis=-1),1);a=r[k-1];b=r[k]
    for _ in range(14):
        m=(a+b)/2;s=skull(o+m[...,None]*d)<0;b=np.where(s,m,b);a=np.where(s,a,m)
    return (a+b)/2
def front(xy):
    o=np.c_[xy,np.full(len(xy),16.)];d=np.tile((0,0,-1.),(len(xy),1));return o+hit(o,d,0.,15.)[:,None]*d
def lid(a,es=1.,ey=0.):
    """눈꺼풀 선 위의 점(눈 가운데 기준 cm). viewer.js가 눈을 그리는 식과 같다: 위 1.62·q^.55+.03x, 아래 −1.5·q^.7, q=1−x²/5.3"""
    c,s=np.cos(a),np.sin(a);ex=2.28*np.sign(c)*abs(c)**.8;q=np.clip(1-ex*ex/5.3,0,1);return np.c_[ex,np.where(s>=0,1.62*q**.55+.03*ex,-1.5*q**.7)]*1.19*es+(0,ey)
def traced(a,E):
    """그림에서 읽은 눈꺼풀 선(eyetex.EYE) 위에서, 눈 가운데에서 본 방향이 a인 점(cm, 바깥쪽이 +x)"""
    import eyetex;P=(eyetex.outline(E,80)-E['c'])*E['k']*(1,-1);hw,hh=np.ptp(P[:,0])/2,np.ptp(P[:,1])/2;m=(P.max(0)+P.min(0))/2
    pa=np.arctan2((P[:,1]-m[1])/hh,(P[:,0]-m[0])/hw);d=np.angle(np.exp(1j*(np.asarray(a)[:,None]-pa[None,:])));return P[np.abs(d).argmin(1)],m,hw,hh
def build(es=1.,ey=0.,K=6,sock=.45,tr=None):
    i=np.arange(M+1);j=np.arange(N);ph=np.radians(P0+DP*i)[:,None];th=np.radians((j-N//2)*DT)[None,:]
    D=np.stack([np.sin(ph)*np.sin(th),np.cos(ph)*np.ones_like(th),np.sin(ph)*np.cos(th)],-1);G=C0+hit(np.broadcast_to(C0,D.shape),D)[...,None]*D;last=G[-1];Kn=6;rows=[G]
    for k in range(1,Kn+1):   # 목: 마지막 줄에서 몸통 위까지 수평으로 쏘아 잇는다
        y=last[:,1]+(131.-last[:,1])*k/Kn;o=np.c_[np.zeros(N),y,-2.9+(y-126)/14*3.1];d=np.c_[np.sin(th[0]),np.zeros(N),np.cos(th[0])];rows.append((o+hit(o,d,12.,.3)[:,None]*d)[None])
    V=np.vstack(rows).reshape(-1,3).tolist();MM=M+Kn
    vid=lambda a,b:a*N+b%N;Q=[];W=[.5]*len(V);holes=[(27,42,N//2+2,N//2+18,1),(27,42,N//2-18,N//2-2,-1)]
    for a in range(MM):
        for b in range(N):
            if not any(h[0]<=a<h[1] and h[2]<=b<h[3] for h in holes):Q.append((vid(a,b),vid(a,b+1),vid(a+1,b+1),vid(a+1,b)))
    RQ=[];BQ=[]
    for i0,i1,j0,j1,s in holes:
        loop=[vid(i0,b) for b in range(j0,j1)]+[vid(a,j1) for a in range(i0,i1)]+[vid(i1,b) for b in range(j1,j0,-1)]+[vid(a,j0) for a in range(i1,i0,-1)]
        B=np.array([V[k] for k in loop]);n=len(loop);cx,cy=(tr['cm'][0]*s,tr['cm'][1]) if tr else (3.9*s,144.9+ey)
        bx=(B[:,0].max()+B[:,0].min())/2;by=(B[:,1].max()+B[:,1].min())/2;ang=np.arctan2((B[:,1]-by)/np.ptp(B[:,1]),(B[:,0]-bx)/np.ptp(B[:,0]))
        if tr:T,tm,thw,thh=traced(ang if s>0 else np.pi-ang,tr);T=T*(s,1)+(cx,cy)
        else:T=lid(ang if s>0 else np.pi-ang,es);T[:,0]*=s;T=T+(cx,cy-ey)
        X=np.stack([B[:,:2]*(1-k/K)+T*(k/K) for k in range(K+1)])
        for _ in range(60):   # 안쪽 고리의 점을 이웃 넷의 가운데로 옮겨 구김을 편다(바깥 네모와 눈꺼풀 선은 그대로)
            X[1:K]=(np.roll(X,1,1)[1:K]+np.roll(X,-1,1)[1:K]+X[:K-1]+X[2:])/4
        prev=loop
        for k in range(1,K+2):
            if k<=K:t=k/K;xy=X[k];u=np.clip((t-.5)/.5,0,1);dz=sock*u*u*(3-2*u)
            else:xy=(cx,cy)+(T-(cx,cy))*.95;dz=sock+.3   # 눈꺼풀 안쪽 벽
            p=front(xy);p[:,2]-=dz;cur=list(range(len(V),len(V)+n));V+=p.tolist();W+=[.5]*n
            for m in range(n):RQ.append((prev[m],cur[m],cur[(m+1)%n],prev[(m+1)%n]))
            prev=cur
        g=13;u=np.linspace(-1,1,g);hw,hh=(thw*1.1,thh*1.1) if tr else (2.28*1.19*es*1.06,1.95*1.19*es*1.08);X2,Y2=np.meshgrid(u*hw,u*hh);pxy=np.c_[X2.ravel()+cx+(tm[0]*s if tr else 0),Y2.ravel()+cy+(tm[1] if tr else 0)]
        o=len(V);pb=front(pxy);pb[:,2]-=sock+.25;V+=pb.tolist();W+=[1.]*(g*g)   # 눈알 판: 얼굴 겉면을 따라 휘게 해서 옆에서도 보인다
        for a in range(g-1):
            for b in range(g-1):BQ.append((o+a*g+b,o+a*g+b+1,o+(a+1)*g+b+1,o+(a+1)*g+b))
    V=np.array(V);W=np.array(W,np.float32)
    def tri(Qs,ref):
        Qs=np.array(Qs);p=V[Qs];n=np.cross(p[:,2]-p[:,0],p[:,3]-p[:,1])
        if (n*ref(p.mean(1))).sum()<0:Qs=Qs[:,::-1]
        return np.r_[Qs[:,[0,1,2]],Qs[:,[0,2,3]]]
    out=lambda c:c-C0;fz=lambda c:np.tile((0,0,1.),(len(c),1))
    T3=[tri(Q,out),tri(RQ,fz),tri(BQ,fz)]
    top=len(V);V=np.vstack([V,C0+hit(C0[None],np.array([[0,1.,0]]))[0]*np.array((0,1.,0))]);W=np.r_[W,.5]   # 정수리 막기
    T3.append(np.array([(top,vid(0,b+1),vid(0,b)) for b in range(N)]))
    T3=np.vstack(T3);fn=np.cross(V[T3[:,1]]-V[T3[:,0]],V[T3[:,2]]-V[T3[:,0]]);Nv=np.zeros_like(V)
    for k in range(3):np.add.at(Nv,T3[:,k],fn)
    Nv/=np.linalg.norm(Nv,axis=1,keepdims=True)+1e-9
    ev,en,et=mesh(ear,(-12,140,-4),(12,148.5,3),.22)   # 귀
    return np.vstack([V,ev]).astype(np.float32),np.vstack([Nv,en]).astype(np.float32),np.vstack([T3,et+len(V)]),np.r_[W,np.full(len(ev),.5,np.float32)],dict(quads=len(Q)+len(RQ)+len(BQ))
if __name__=='__main__':
    v,n,t,w,info=build();print('정점',len(v),'삼각형',len(t),info);np.savez('quadhead_haru.npz',v=v,n=n,t=t,w=w)
