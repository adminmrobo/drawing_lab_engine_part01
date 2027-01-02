"""머리카락 2판 — 둥근 관을 녹여 붙이는 대신, 다발마다 왼쪽·오른쪽 경계 사이를 면으로 채운 납작한 띠로 만든다.
받침(두피를 덮는 껍질)과 번은 그대로 두고, 앞머리·옆머리·뒷머리만 띠로 바꾼다. 다른 모델 데이터는 쓰지 않는다.
만드는 법은 공개 가이드(Anime Character AI Guide, toyxyz)의 '두 경계선에서 면 만들기'와 '끝을 뾰족하게' 절차를 참고했다(메시·코드는 쓰지 않음)."""
import numpy as np
from scipy.interpolate import PchipInterpolator as I
HC,HR=np.array((0,149.8,-1.2)),np.array((9.4,10.3,10.7))
def shell(th,y,lift=0.):
    """머리카락 껍질 위의 점. 적도보다 아래는 곧게 내려온다."""
    yy=max(y,HC[1]-.5);t=np.clip((yy-HC[1])/HR[1],-1,1);k=np.sqrt(max(0,1-t*t));q=HC+HR*np.array((np.sin(th)*k,t,np.cos(th)*k));n=(q-HC)/HR**2;n/=np.linalg.norm(n)
    return q+n*lift-np.array((0,max(HC[1]-.5-y,0),0))
def dense(pts,vals,n):
    p=np.array(pts,float);t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];q=np.linspace(0,t[-1],n);return I(t,p)(q),[I(t,np.array(v,float))(q) for v in vals]
def outward(p):
    """띠의 바깥 방향: 머리 위에서는 껍질의 법선, 아래로 갈수록 몸통 축에서 멀어지는 수평 방향"""
    a=(p-HC)/HR**2;a/=np.linalg.norm(a)+1e-9;b=np.array((p[0],0,p[2]+1.5));b/=np.linalg.norm(b)+1e-9;k=np.clip((p[1]-140)/8,0,1);n=a*k+b*(1-k);return n/(np.linalg.norm(n)+1e-9)
def ribbon(C,Wd,arch=.17,thick=.34,ridge=0.,m=6,nfun=outward,roll=None):
    """C 중심선, Wd 폭. 단면은 앞이 살짝 부푼 렌즈 모양, 끝은 한 점으로 모은다."""
    C=np.asarray(C,float);n=len(C);T=np.gradient(C,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9
    V=[];u=np.linspace(-1,1,m)
    for i in range(n):
        N=nfun(C[i]);S=np.cross(T[i],N);S/=np.linalg.norm(S)+1e-9;N=np.cross(S,T[i])
        if roll is not None:
            a=roll[i];S,N=S*np.cos(a)+N*np.sin(a),N*np.cos(a)-S*np.sin(a)
        w=Wd[i]/2;th=min(thick,w*.9);pk=1-((u-ridge)/np.where(u>ridge,1-ridge,1+ridge))**2   # 능선을 한쪽으로 치우칠 수 있다
        for j in range(m):V.append(C[i]+S*w*u[j]+N*(arch*Wd[i]*pk[j]+th*.5*np.sqrt(max(0,1-u[j]**2))))
        for j in range(m-2,0,-1):V.append(C[i]+S*w*u[j]-N*th*.5*np.sqrt(max(0,1-u[j]**2)))
    R=2*m-2;F=[]
    for i in range(n-1):
        for j in range(R):
            a=i*R+j;b=i*R+(j+1)%R;c=a+R;d=b+R;F+=[(a,c,b),(b,c,d)]
    V=np.array(V);a0=len(V);V=np.vstack([V,C[0],C[-1]+T[-1]*max(Wd[-1],.05)])
    for j in range(R):F+=[(a0,j,(j+1)%R),(a0+1,(n-1)*R+(j+1)%R,(n-1)*R+j)]
    F=np.array(F);fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);cen=V[F].mean(1)-np.repeat(C,1,0)[np.clip(F[:,0]//R,0,n-1)]
    if (fn*cen).sum()<0:F=F[:,::-1];fn=-fn
    Nv=np.zeros_like(V)
    for k in range(3):np.add.at(Nv,F[:,k],fn)
    Nv/=np.linalg.norm(Nv,axis=1,keepdims=True)+1e-9
    tt=np.r_[np.repeat(np.linspace(0,1,n),R),0,1]   # 뿌리 0 → 끝 1
    return V.astype(np.float32),Nv.astype(np.float32),F.astype(np.int64),tt
def lock_w(t,w,root=.55,peak=.45,tip=1.5):
    """뿌리에서 넓어졌다가 끝으로 뾰족해지는 폭"""
    a=root+(1-root)*np.sin(np.pi*np.clip(t/peak,0,1)/2);b=np.clip((1-t)/(1-peak),0,1)**(1/tip);return w*np.where(t<peak,a,b)+.04
def haru_locks(long=True):
    """(중심선, 폭, 남색, 단면 설정) 목록"""
    L=[]
    def bang(th0,th1,tip,w,navy,layer,ridge=0.,y0=159.5,n=22,split=True):
        C=[];t=np.linspace(0,1,n)
        for q in t:
            y=y0+(tip-y0)*q**.9;th=th0+(th1-th0)*q**1.35;lift=.12+.2*layer+.55*q*q;C.append(shell(th,y,lift)+np.array((0,0,-.9*max(0,q-.72)/.28)))   # 끝은 얼굴 쪽으로 살짝 든다
        L.append((np.array(C),lock_w(t,w),navy,dict(ridge=ridge,arch=.15)))
        if w>2.8 and split:   # 넓은 다발 위에 가는 다발을 하나 더 얹어 가닥 선을 만든다
            sg=1 if th1>=th0 else -1;bang(th0+.05*sg,th1+.10*sg,tip+1.3,w*.45,navy,layer+1.2,ridge,y0,n,split=False)
    bang(0,0,145.6,5.3,1,3.3,0.,split=False)                          # 가운데 남색: 정수리에서 미간까지 한 덩어리(기준 그림의 나뭇잎 모양)
    for s in(-1,1):
        bang(.05*s,.2*s,147.9,3.0,1,2.9,.3*s,split=False)        # 남색 끝을 세 갈래로
        bang(.03*s,.085*s,148.4,1.0,1,4.6,0.,split=False)          # 남색 속 가는 가닥
        bang(.2*s,.36*s,146.6,2.7,0,2,.3*s)                      # 눈 안쪽 위
        bang(.24*s,.25*s,147.3,1.0,0,2.9,0.,split=False)
        bang(.30*s,.56*s,146.5,2.8,0,1.4,.3*s)                    # 눈 가운데 위
        bang(.36*s,.46*s,146.2,.9,0,2.6,0.,split=False)
        bang(.46*s,.76*s,145.6,2.6,0,1.8,.25*s)                   # 눈 바깥
        bang(.56*s,.67*s,146.3,.9,0,3.,0.,split=False)
        if s<0:bang(-.50,-1.02,141.2,1.7,1,3.1,-.2,split=False)   # 화면 왼쪽 관자놀이로 휘어 내려오는 남색 줄 하나
        bang(.66*s,1.00*s,142.2,2.3,0,1,.2*s)
        bang(.84*s,1.20*s,139.6,2.5,0,1.6,.2*s)                   # 관자놀이
        bang(1.05*s,1.38*s,141.6,2.4,0,0,.1*s,y0=158.6)
        end=106 if long else 128
        L0=long
        for pts,w,nv,rg,tk in(([(8.3*s,151,3.4),(8.9*s,143,4.6),(8.8*s,135,5.4),(8.7*s,126,8.4),(8.3*s,117 if L0 else 129,12.8 if L0 else 7.6),(7.0*s,end,13.6 if L0 else 8.2)],3.0,0,.2*s,.8),
                            ([(8.9*s,150,2.6),(9.6*s,142,3.6),(9.7*s,133,4.9),(9.8*s,end+14,10.6 if L0 else 5.9),(9.2*s,end+3,12.4 if L0 else 7.)],2.3,0,-.2*s,.7),
                            ([(8.0*s,149.5,4.),(8.3*s,142,5.3),(8.1*s,134,6.2),(7.9*s,126,9.0),(7.3*s,118 if L0 else 130,13.1 if L0 else 7.9),(6.2*s,end+4,13.9 if L0 else 8.3)],1.5,1,.1*s,.55),
                            ([(8.9*s,149,3.9),(9.5*s,141,5.0),(9.3*s,133,6.1),(9.2*s,124,9.3),(8.5*s,end+9,13.4 if L0 else 8.)],.7,0,0.,.4),
                            ([(9.2*s,150,1.2),(10.2*s,141,1.8),(10.4*s,131,3.0),(10.6*s,end+7,7.6 if L0 else 4.4)],1.5,0,-.2*s,.5)):
            if not long:   # 짧은 머리: 어깨 위에서 안쪽으로 모이며 끝난다
                h=[p for p in pts if p[1]>=133][:3];x,y,z=h[-1];h+=[(x-.35*s,130.5 if w>1 else 132,z+.9),(x-1.3*s,126.8 if w>2 else 128.5,z+1.5)] if y>131.5 else [];pts=h;w*=.9
            C,_=dense(pts,[],26);t=np.linspace(0,1,26);L.append((C,lock_w(t,w,.7,.35,1.3),nv,dict(ridge=rg,arch=.2,thick=tk)))
    for s in(-1,1):   # 번: 꼭대기에서 머리 쪽으로 감기는 띠 8개
        bc=np.array((11.2*s,157.2,-2.2));A=np.array((.9*s,.2,.45));A/=np.linalg.norm(A);U=np.cross(A,(0,1,.3));U/=np.linalg.norm(U);Vv=np.cross(A,U);q=np.linspace(0,1,20)
        for k in range(9):   # 감긴 가닥: 폭을 번갈아 달리하고 가운데까지 모은다
            a=k*2*np.pi/9+2.1*q*s;ph=.02+2.6*q;r=4.35+.22*(k%3);C=bc+r*(np.outer(np.cos(ph),A)+np.outer(np.sin(ph)*np.cos(a),U)+np.outer(np.sin(ph)*np.sin(a),Vv))
            L.append((C,(3.3-.55*(k%2))*np.sin(np.pi*(.03+.9*q))**.6+.05,0,dict(ridge=.3*s,arch=.2,thick=.5,nfun=(lambda b:(lambda p:(p-b)/(np.linalg.norm(p-b)+1e-9)))(bc))))
        for a0,a1,tl,r in((-.3,2.1,.3,5.8),(.9,3.2,-.5,6.1),(2.8,4.8,.15,5.7),(3.9,6.0,-.4,6.2)):   # 번 둘레로 빠져나온 가는 고리
            g=np.linspace(a0,a1,18);X=np.array((s,0,0.));Y=np.array((0,1,0.));Zz=np.array((0,0,1.));C=bc+r*(np.outer(np.cos(g),X*.96+Zz*tl)+np.outer(np.sin(g),Y))+np.outer(np.sin(np.pi*(g-a0)/(a1-a0)),(0,0,1.1 if tl>0 else -1.1))
            e=np.sin(np.pi*np.linspace(0,1,18));C=bc+(C-bc)*(.72+.28*e[:,None]**.7);L.append((C,.55*e**.4+.05,0,dict(arch=.1,thick=.4,m=4,nfun=(lambda b:(lambda p:(p-b)/(np.linalg.norm(p-b)+1e-9)))(bc))))
    if long:
        rng=np.random.RandomState(4);n=19
        for lay in(0,1):   # 0 안쪽(남색), 1 바깥(분홍)
            for i in range(n if lay else 10):
                u=(i/((n if lay else 10)-1)-.5)*2;w=abs(u);x0=8.2*u;x1=(15.5+3.5*w)*u;e=79+7*w**1.5+rng.uniform(-.7,.7);z0=-9.6*np.sqrt(max(.05,1-(u*.92)**2))-.6;zb=-11.6+3.4*w*w;j=rng.uniform(-1.1,1.1);zb+=.6*(-1)**i;z0+=.35*(-1)**i
                k=1. if lay else .84;dz=0 if lay else 1.5;ee=e if lay else e+rng.uniform(4,7)
                lf=.3+.24*(i%2);top=[tuple(shell(np.pi-1.45*u*q2,yy,lf)) for yy,q2 in((158.6,.55),(154.5,.85),(148.5,1.))] if lay else [(x0*.88*k,149,z0*.9*k)]   # 안쪽 겹은 바깥 겹 밑에서 시작한다
                pts=top+[(x0*1.08*k,141,(z0-.4)*k+dz*.3),(x0*1.15*k+j*.3,130,((z0+zb)/2-.8)*k+dz),((x1*.86+j)*k,115,(zb-.4)*k+dz),((x1+j*.4)*k,100,(zb-.6)*k+dz),((x1*1.02-j)*k,ee+7,(zb-.2)*k+dz),((x1*.97-1.6*u)*k,ee,(zb+.8)*k+dz)]
                C,_=dense(pts,[],34);t=np.linspace(0,1,34);wd=4.6 if lay else 5.4
                nv=1 if (lay and i==n//2) else 0   # asset_parts 2d_back/hair_back.png 기준: 분홍 바탕에 가운데 남색 한 줄
                L.append((C,lock_w(t,wd,.8,.55,1.6),nv,dict(ridge=.35*(-1)**i,arch=.1,thick=.4)))
        for i in range(16):   # 바깥 겹 위에 얹는 가는 가닥
            u=(i/15-.5)*1.9;u+=.06*np.sign(u)*(abs(u)<.2)+rng.uniform(-.03,.03);w=abs(u);z0=-9.6*np.sqrt(max(.05,1-(u*.92)**2))-1.15;zb=-12.3+3.4*w*w;x0=8.5*u;x1=(15.7+3.5*w)*u;e=rng.uniform(84,96);j=rng.uniform(-.8,.8)
            top=[tuple(shell(np.pi-1.45*u*q2,yy,.95)) for yy,q2 in((158.,.55),(154.5,.85),(148.5,1.))]
            C,_=dense(top+[(x0*1.08,141,z0-.5),(x0*1.15+j*.3,130,(z0+zb)/2-1.1),(x1*.86+j,115,zb-.7),(x1+j*.4,100 if e<94 else 103,zb-.8),(x1*1.02-j,e,zb-.2)],[],30);L.append((C,lock_w(np.linspace(0,1,30),1.0,.6,.5,1.5),0,dict(arch=.12,thick=.35,m=4)))
    return L
def front_locks(who):
    """캐릭터2·3의 앞머리 다발(그림에서 읽은 끝 위치)."""
    L=[]
    def bang(th0,th1,tip,w,layer,ridge=0.,y0=159.95,n=24):
        C=[];t=np.linspace(0,1,n)
        for q in t:
            y=y0+(tip-y0)*q**.9;th=th0+(th1-th0)*q**1.35;lift=(.35+.2*layer)*min(1,.1+q/.3)+.55*q*q;C.append(shell(th,y,lift)+np.array((0,0,-.9*max(0,q-.72)/.28)))
        L.append((np.array(C),lock_w(t,w),0,dict(ridge=ridge,arch=.15)))
    if who=='moa':   # 가운데에서 살짝 왼쪽 가르마, 눈 위까지 내려오는 고른 앞머리
        bang(-.06,.02,145.9,3.4,3,.1);bang(.02,.10,147.6,1.2,4)
        for s in(-1,1):
            bang(.12*s,.30*s,146.9,3.2,2,.3*s);bang(.22*s,.24*s,147.8,1.2,3.2);bang(.30*s,.58*s,147.2,3.3,1,.3*s);bang(.42*s,.50*s,146.6,1.1,2.6)
            bang(.52*s,.86*s,146.4,3.0,2,.25*s);bang(.78*s,.96*s,138.4,3.0,1,.2*s);bang(1.0*s,1.2*s,137.,3.,0,.1*s)
    elif who=='teacher':   # 화면 오른쪽 가르마에서 왼쪽으로 크게 쓸어 넘긴 앞머리, 오른쪽은 귀 뒤로 넘김
        bang(.20,-.50,147.6,4.6,3,-.25);bang(.10,-.86,145.2,3.6,2,-.3);bang(.02,-.32,149.,1.3,3.6);bang(-.5,-1.12,141.8,3.0,1,-.2);bang(-1.0,-1.36,141.,2.6,0,-.1,y0=158.6)
        bang(.30,.62,151.,2.4,2,.2);bang(.55,1.0,149.,2.6,1,.2)
    else:            # sia: 오른쪽(화면) 가르마에서 왼쪽으로 쓸어 넘긴 앞머리, 오른쪽 이마가 보인다
        bang(.26,-.18,146.1,4.4,3,-.25);bang(.12,-.50,146.9,3.6,2,-.3);bang(.05,-.30,148.2,1.3,3.6);bang(-.2,-.86,145.4,3.3,1,-.25);bang(-.55,-.72,146.4,1.1,2.4)
        bang(-.8,-1.14,140.5,3.0,1,-.2);bang(-1.05,-1.36,142.,2.6,0,-.1,y0=158.6)
        bang(.34,.52,150.2,2.2,2,.2);bang(.48,.92,144.6,3.0,2,.25);bang(.82,1.14,140.5,3.0,1,.2);bang(1.05,1.36,142.,2.6,0,.1,y0=158.6)
    return L
def back_locks(who):
    """캐릭터2·3·4의 옆머리와 뒷머리 가닥. 기준 그림(겹 나누기 그림·설정 시트)의 길이와 폭에서 읽었다.
    모아: 밝은 갈색 물결 머리, 시아: 허리까지 곧은 검은 머리, 작화선생: 턱선에서 안으로 모이는 단발"""
    L=[];rng=np.random.RandomState(7);P=dict(
        moa=dict(n=17,inner=11,thin=20,x1=17.8,dx=3.4,end=96,rise=7,zb=-12.8,wd=5.4,wave=2.3,zw=1.5),
        sia=dict(n=19,inner=10,thin=18,x1=13.4,dx=1.2,end=90,rise=12,zb=-11.8,wd=4.2,wave=0.,zw=0.),
        teacher=dict(n=19,inner=9,thin=16,x1=11.6,dx=.3,end=134.4,rise=.5,zb=-11.2,wd=4.1,wave=0.,zw=0.))[who]
    def waved(C,ph,side=1.,y0=141.,amp=1.):
        """물결: 아래로 갈수록 커지고 간격은 15cm 안팎"""
        if not P['wave']:return C
        q=np.clip((y0-C[:,1])/30,0,1);a=P['wave']*amp*q**.8;w=(y0-C[:,1])*2*np.pi/15.5+ph
        return C+np.c_[a*np.sin(w)*side,0*a,P['zw']*q*np.cos(w)*.8]
    bob=who=='teacher'
    for kind,n in(('in',P['inner']),('out',P['n']),('thin',P['thin'])):
        for i in range(n):
            u=(i/(n-1)-.5)*2*(.97 if kind=='thin' else 1.);
            if kind=='thin':u=np.clip(u+rng.uniform(-.035,.035),-.98,.98)
            w=abs(u);alt=(-1)**i;k=.86 if kind=='in' else 1.;dz=1.4 if kind=='in' else 0.;out=.55 if kind=='thin' else 0.
            x0=8.5*u;x1=(P['x1']+P['dx']*w)*u;z0=-9.6*np.sqrt(max(.05,1-(u*.92)**2))-.6-out+.3*alt;zb=P['zb']+3.4*w*w+.5*alt-out;j=rng.uniform(-.8,.8)
            e=P['end']+P['rise']*w**1.5+rng.uniform(-.8,.8)*(.45 if bob else 1.)
            if kind=='in':e+=rng.uniform(1.5,2.4) if bob else rng.uniform(4,8)
            if kind=='thin':e+=rng.uniform(.6,2.2) if bob else rng.uniform(3,13)
            lf=.95 if kind=='thin' else .3+.24*(i%2)
            top=[(x0*.88*k,149,z0*.9*k)] if kind=='in' else [tuple(shell(np.pi-1.5*u*q,yy,lf*g)) for yy,q,g in((159.95,.9,0.),(158.3,.9,.7),(154.5,.96,1.),(148.5,1.,1.))] if not bob else [tuple(shell(np.pi-1.55*u*q,yy,lf*g)) for yy,q,g in((159.95,.9,0.),(158.3,.9,.7),(154.5,.96,1.),(149.5,1.,1.))]
            if bob:   # 단발: 볼 높이에서 가장 넓고 끝이 목 쪽으로 말린다
                a=np.pi-1.5*u;R=lambda r,y,zz=0.:(r*np.sin(a)*k,y,(r*1.02*np.cos(a)-1.2)*k+zz);rr=out*.7
                pts=top+[R(11.5+rr,144.5),R(12.3+rr,140.8),R(12.1+rr+.15*alt,138.),R(10.9+rr*.6+.15*j,e+.9),R(9.9+rr*.6+.15*j,e)]
            else:
                pts=top+[(x0*1.1*k,141,(z0-.4)*k+dz*.3),((x0*.75+x1*.38)*k+j*.3,130,((z0+zb)/2-.8)*k+dz),((x1*.9+j)*k,115,(zb-.4)*k+dz),((x1+j*.4)*k,103,(zb-.6)*k+dz),((x1*.96-1.2*u)*k,e,(zb+.5)*k+dz)]
                if e>101:pts.pop(-2)
            m=22 if bob else 40;C,_=dense(pts,[],m);C=waved(C,(u+1)*7.2+(2.4 if kind=='in' else .25 if kind=='thin' else 0.),1. if u>=0 else -1.);t=np.linspace(0,1,m)
            wd={'in':P['wd']*1.15,'out':P['wd'],'thin':.95}[kind]
            L.append((C,lock_w(t,wd,.55,.5,1.5 if kind=='thin' else 3.2 if bob else 1.9),0,dict(ridge=.35*alt if kind!='thin' else 0.,arch=.1,thick=.4 if kind!='thin' else .35,m=4 if kind=='thin' else 6)))
    for s in(-1,1):   # 앞으로 내려오는 옆머리
        if who=='moa':S=[([(8.3*s,151,3.4),(8.9*s,143,4.6),(9.0*s,135,5.6),(9.2*s,126,8.8),(9.6*s,117,12.6),(8.4*s,103,13.6)],3.6,.2,.9,0.),
                         ([(8.9*s,150,2.4),(10.*s,142,3.2),(10.5*s,133,6.),(11.4*s,122,10.4),(11.9*s,112,12.8),(10.8*s,101,13.2)],3.3,-.2,.7,1.6),
                         ([(8.0*s,149.5,4.),(8.2*s,142,5.5),(8.*s,134,6.6),(8.*s,126,9.6),(8.2*s,118,13.3),(7.2*s,109,14.2)],1.7,.1,.5,.7),
                         ([(9.1*s,150,.8),(10.9*s,142,-.6),(13.2*s,133,-4.),(16.6*s,122,-8.8),(18.6*s,111,-9.8),(18.2*s,101,-9.2)],3.6,.2,.7,2.6),
                         ([(9.0*s,150,-.4),(11.4*s,141,-2.6),(14.4*s,131,-6.4),(18.4*s,119,-10.2),(20.6*s,109,-10.8),(20.*s,99,-10.)],3.2,-.2,.6,3.9),
                         ([(9.1*s,149,1.6),(10.8*s,140,4.2),(11.8*s,131,7.4),(13.8*s,119,11.4),(14.2*s,107,12.4)],1.3,0.,.4,5.)]
        elif who=='sia':S=[([(8.0*s,151,4.4),(7.9*s,143,6.6),(8.1*s,135,7.0),(8.4*s,126,9.2),(8.1*s,116,13.0),(7.9*s,106,13.5),(7.2*s,97,12.9)],1.75,.2,.7,0),
                           ([(8.2*s,150,4.),(8.1*s,142,6.1),(8.4*s,134,6.6),(9.1*s,125,9.6),(8.9*s,116,12.6),(8.7*s,104,13.)],1.0,-.2,.6,0),
                           ([(7.8*s,149.5,5.),(7.9*s,142,6.9),(7.9*s,134,7.5),(7.9*s,126,9.4),(7.4*s,117,13.4),(7.2*s,109,13.9)],.7,0.,.4,0)]
        else:S=[([(7.9*s,151,4.6),(8.4*s,146.,5.8),(9.2*s,142.,5.2),(9.4*s,138.6,4.9),(8.4*s,135.4,5.)],3.0,.1,.6,0),
                ([(8.8*s,151,1.6),(10.1*s,145.5,1.6),(11.*s,141,1.8),(10.6*s,137.4,2.2),(9.2*s,134.8,2.8)],2.7,.2,.7,0),
                ([(8.5*s,151,2.6),(9.5*s,145.,3.4),(10.1*s,140.5,3.9),(9.5*s,137.,4.3),(8.2*s,135.,4.6)],2.2,-.2,.6,0),
                ([(8.8*s,150,2.),(10.4*s,144.5,2.5),(10.9*s,140.,2.9),(10.1*s,136.,3.4)],.8,0.,.4,0),
                ([(8.9*s,151,-.6),(11.*s,145.,-.9),(11.9*s,141,-.9),(11.6*s,137.5,-.6),(10.3*s,134.8,-.2)],2.6,.2,.6,0)]
        if bob and s>0:S=[S[4]]   # 화면 오른쪽은 귀 뒤로 넘긴다
        for pts,w,rg,tk,ph in S:
            a=np.arctan2(pts[0][0],pts[0][2]+1.2);pts=[tuple(shell(a*q,y,lf)) for y,q,lf in((159.9,.8,0.),(158.,.85,.35),(154.6,.94,.45),(150.6,1.,.45))]+pts[1:]
            C,_=dense(pts,[],40 if not bob else 28);C=waved(C,ph,s,139.,.95);t=np.linspace(0,1,len(C));f={'teacher':.9,'moa':.55,'sia':.1}[who]
            def nf(p,f=f):
                n=outward(p);k=np.clip((149-p[1])/4,0,1)*(np.clip((p[1]-126)/8,0,1) if not bob else 1)*(p[2]>-.5);n=n+np.array((0,0,f*k));return n/np.linalg.norm(n)
            L.append((C,lock_w(t,w,.25 if who=='sia' else .5,.7 if who=='sia' else .45,1.4 if not bob else 2.2),0,dict(ridge=rg*s,arch=.2,thick=tk,nfun=nf)))
        for a0,a1,ye in((1.28,1.52,146.),(1.45,1.68,144.5),(1.12,1.36,147.)):   # 앞머리와 뒷머리 사이 옆면을 덮는 다발
            yy=np.linspace(159.9,ye,20);q=(159.9-yy)/(159.9-ye);C=np.array([shell((a0*.8+(a1-a0*.8)*v)*s,y,.25*min(1,v/.2)+.12) for y,v in zip(yy,q)]);L.append((C,lock_w(q,3.1,.5,.5,1.5),0,dict(ridge=.2*s,arch=.12,thick=.4)))
    return L
def scalp(P,N,I,y0=141.):
    """옛 덩어리에서 두피를 덮는 부분만 남기고, 껍질 바깥으로 튀어나온 곳을 껍질에 붙인다."""
    V=P/150.;up=V[:,1]>y0;J=I[up[I].all(1)];d=V-HC;r=np.sqrt(((d/HR)**2).sum(1));k=np.where(r>1.0,1.0/r,1.);V2=HC+d*k[:,None]
    u=np.unique(J);m=np.full(len(P),-1);m[u]=np.arange(len(u));n=N[u].copy();o=(V2-HC)/HR**2;o/=np.linalg.norm(o,axis=1,keepdims=True)
    c=(r>1.)[u]&((n[:,:3]*o[u]).sum(1)>0);n[c,:3]=(o[u][c]*127).round()
    return (V2[u]*150).round().astype(np.int16),n,m[J]
def build_front(who):
    V=[];N=[];F=[];W=[];o=0
    for C,Wd,nv,kw in front_locks(who)+back_locks(who):
        v,n,f,t=ribbon(C,Wd,**kw);V.append(v);N.append(n);F.append(f+o);W.append((.04+.41*t).astype(np.float32));o+=len(v)
    return np.vstack(V),np.vstack(N),np.vstack(F),np.concatenate(W)
def build(long=True):
    V=[];N=[];F=[];W=[];o=0
    for C,Wd,nv,kw in haru_locks(long):
        v,n,f,t=ribbon(C,Wd,**kw);V.append(v);N.append(n);F.append(f+o);W.append((.5*nv+.04+.41*t).astype(np.float32));o+=len(v)   # 색(0 분홍, .5 남색)과 뿌리에서 끝까지의 위치를 한 값에 담는다
    return np.vstack(V),np.vstack(N),np.vstack(F),np.concatenate(W)
if __name__=='__main__':
    v,n,f,w=build();print(len(v),len(f))
