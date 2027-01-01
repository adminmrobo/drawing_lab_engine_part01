"""인형 파일을 더 작게 다시 묶는다. 모양은 그대로다(꼭짓점 값과 면이 같고 적는 순서만 바뀐다).
python3 build/repack.py haru moa …   (저장소 첫 폴더에서. 옛 방식 파일을 읽어 새 방식으로 덮어쓴다)
면을 이웃끼리 이어지게 늘어놓고, 새 꼭짓점 자리를 옆 면의 평행사변형으로 짐작해 어긋난 값만 적는다. 읽는 쪽은 viewer.js의 unpack2."""
import sys,json,re,zlib,base64,os,numpy as np
from numba import njit
def read(f):
    s=open(f).read();m=re.search(r'DOLLS\.(\w+)=(\{.*\});?\s*$',s,re.S);D=json.loads(m[2]);r=zlib.decompress(base64.b64decode(D['z']));G={}
    if D.get('v')==2:raise SystemExit(f+' 이미 새 방식')
    for k,(o,n,c) in D['h'].items():
        P=np.cumsum(np.frombuffer(r,'<i2',n*3,o).reshape(3,n).astype(np.int64),axis=1).T.astype(np.int16);N=np.frombuffer(r,'i1',n*4,o+n*6).reshape(4,n).T.copy();q=o+n*10;q+=q%2
        I=(np.cumsum(np.frombuffer(r,'<i2',c,q).astype(np.int64))&65535).astype(np.int32).reshape(-1,3);G[k]=(P,N,I)
    return m[1],{k:v for k,v in D.items() if k not in('h','z')},G
@njit(cache=True)
def order(I,nv,E0,adjS,adjT):
    """마지막 면의 변에서 이웃 면으로 이어 가며 면의 순서를 정한다"""
    nt=len(I);used=np.zeros(nt,np.uint8);out=np.empty((nt,3),np.int32);n=0;seed=0
    st=np.empty((nt*3+3,2),np.int32);sp=0
    while n<nt:
        t=-1;a=b=0
        while sp>0 and t<0:
            sp-=1;a,b=st[sp,0],st[sp,1]
            for j in range(adjS[a],adjS[a+1]):
                q=adjT[j]
                if used[q]:continue
                x,y,z=I[q,0],I[q,1],I[q,2]
                if x==a and y==b:t=q;break
                if y==a and z==b:t=q;x,y,z=y,z,x;break
                if z==a and x==b:t=q;x,y,z=z,x,y;break
        if t<0:
            while used[seed]:seed+=1
            t=seed;x,y,z=I[t,0],I[t,1],I[t,2]
        else:
            for c in range(3):
                if I[t,c]!=a and I[t,c]!=b:z=I[t,c]
            x,y=a,b
        used[t]=1;out[n,0]=x;out[n,1]=y;out[n,2]=z;n+=1
        st[sp,0]=z;st[sp,1]=y;sp+=1;st[sp,0]=x;st[sp,1]=z;sp+=1
    return out
F=32
@njit(cache=True)
def enc(O,P,N):
    nt=len(O);nv=len(P);mp=np.full(nv,-1,np.int32);hw=0;FA=np.zeros((F,3),np.int32);fn=0
    C=np.empty(nt,np.uint8);V=np.empty(nt*3,np.uint8);X=np.empty(nt*3,np.uint16);vn=xn=0;lx=0;R=np.empty((nv,7),np.int32);old=np.empty(nv,np.int32)
    for t in range(nt):
        a,b,c=O[t,0],O[t,1],O[t,2];e=-1;r=0
        for i in range(min(F,fn)):
            k=(fn-1-i)%F
            for s in range(3):
                if FA[k,0]==(a,b,c)[s] and FA[k,1]==(a,b,c)[(s+1)%3]:e=i;r=s;break
            if e>=0:break
        v=(a,b,c);a,b,c=v[r],v[(r+1)%3],v[(r+2)%3]
        C[t]=e+1;q=FA[(fn-1-e)%F,2] if e>=0 else -1
        for s in range(0 if e<0 else 2,3):
            w=(a,b,c)[s]
            if mp[w]<0:
                V[vn]=0
                for d in range(7):
                    if e>=0:
                        pr=P[a,d]+P[b,d]-P[q,d] if d<3 else (N[a,d-3]+N[b,d-3])>>1
                    elif s==0:pr=(P[old[hw-1],d] if d<3 else N[old[hw-1],d-3]) if hw>0 else 0
                    else:pr=P[a,d] if d<3 else N[a,d-3]
                    R[hw,d]=(P[w,d] if d<3 else N[w,d-3])-pr
                old[hw]=w;mp[w]=hw;hw+=1
            else:
                g=hw-mp[w]
                if g<255:V[vn]=g
                else:
                    V[vn]=255;j=((mp[w]-lx+32768)&65535)-32768;X[xn]=(j<<1)^(j>>31);lx=mp[w];xn+=1
            vn+=1
        if e<0:
            FA[fn%F,0]=b;FA[fn%F,1]=a;FA[fn%F,2]=c;fn+=1
        FA[fn%F,0]=c;FA[fn%F,1]=b;FA[fn%F,2]=a;fn+=1;FA[fn%F,0]=a;FA[fn%F,1]=c;FA[fn%F,2]=b;fn+=1
    return C,V[:vn],X[:xn],R[:hw],old[:hw]
def pack(G):
    h={};out=b''
    for k,(P,N,I) in G.items():
        nv=len(P);cnt=np.bincount(I.ravel(),minlength=nv);S=np.r_[0,np.cumsum(cnt)].astype(np.int32);T=(np.argsort(I.ravel(),kind='stable')//3).astype(np.int32)
        O=order(I.astype(np.int32),nv,0,S,T);C,V,X,R,old=enc(O,P.astype(np.int32),N.astype(np.int32))
        z=((R<<1)^(R>>31)).astype(np.uint32);pos=z[:,:3];assert pos.max()<65536 and z[:,3:].max()<65536
        b=C.tobytes()+V.tobytes()+(X&255).astype('u1').tobytes()+(X>>8).astype('u1').tobytes()
        for d in range(3):b+=(pos[:,d]&255).astype('u1').tobytes()+(pos[:,d]>>8).astype('u1').tobytes()
        for d in range(3,7):b+=(R[:,d]&255).astype('u1').tobytes()
        h[k]=[len(out),len(R),len(I),len(V),len(X)];out+=b
    return h,out
def deflate(b):
    try:
        import zopfli.zlib as Z;return Z.compress(b,numiterations=8)
    except ImportError:return zlib.compress(b,9)
# 먼저 받는 것: 몸, 얼굴, 손발, 긴 머리, 작은 장식. 나머지 옷은 입을 때 parts/에서 받는다
LATE='hairS tee shorts hoodie blouse skirt dress sport jeans jogger labcoat coat scarf sneaker boots loafers maid maidb cardigan shirt slacks suit dshirt dslacks vest necktie apron trim'.split()
def one(f,name,meta,G):
    h,out=pack(G);z=deflate(out);open(f,'w').write('window.DOLLS=window.DOLLS||{};DOLLS['+json.dumps(name)+']='+json.dumps({**meta,'v':2,'h':h,'z':base64.b64encode(z).decode()},separators=(',',':'))+';');return os.path.getsize(f)
def write(f,who,meta,G):
    L=[k for k in G if k in LATE];os.makedirs('parts',exist_ok=True);a=one(f,who,{**meta,'p':L},{k:g for k,g in G.items() if k not in L})
    return a,{k:one(f'parts/{who}_{k}.js',who+'/'+k,{},{k:G[k]}) for k in L}
if __name__=='__main__':
    for w in sys.argv[1:]:
        f=w+'_doll.js';a=os.path.getsize(f);who,meta,G=read(f);b,p=write(f,who,meta,G);print(w,a//1024,'→ 먼저',b//1024,'KB, 옷까지 모두',(b+sum(p.values()))//1024,'KB',{k:v//1024 for k,v in p.items()})
