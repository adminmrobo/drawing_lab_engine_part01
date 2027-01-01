"""겹 그림의 명암만 뽑아 인형에 입힐 그림을 만든다 → tex/<이름>_shade.webp, build/detail.json
쓰는 법: python3 mkdetail.py <겹 그림 폴더> <페이지 주소> [이름…]   (로컬 서버로 페이지를 먼저 연다)
1) 같은 카메라로 선 인형에서 옷 꼭짓점 자리 → 그림 자리로 가는 식(가로세로 네 숫자씩)을 최소제곱으로 구한다.
2) 옷 그림(L2)에서 티셔츠와 반바지를 나눠 저마다 보통 밝기로 나누면 색은 빠지고 주름의 명암만 남는다.
머리카락 그림(L4)도 같은 방법으로 입혀 보았으나, 인형의 가닥과 그림의 가닥이 어긋나 얼룩처럼 보여서 쓰지 않는다(2027-01-02)."""
import sys,json,io,base64,numpy as np
from PIL import Image,ImageFilter
from scipy import ndimage as nd
from playwright.sync_api import sync_playwright
OUT,URL=sys.argv[1:3];WHO=sys.argv[3:] or ['haru','moa','sia','teacher'];F=json.load(open('layers_fr.json'));R={};T=512
try:R=json.load(open('detail.json'))
except Exception:pass
JS="""async([w,id,fr,K])=>{const V=VIEW;if(V.who!==w)await V.setWho(w);V.stop();V.seq=null;const s=LINK.S[w].find(q=>q.id===id);V.pose=s.pose;V.cmp='solo';V.one=true;V.top='tee';V.bot='shorts';V.outer='';V.shoes='foot';V.floor=false;V.size=[1024,1536];V.ar=s.ar;V.sc=s;V.fr=fr;V.cam={yaw:s.cam[0],pitch:0,dist:2.6,roll:0,shot:'full'};redraw();
const X=V.raw,gl=X.gl,M=Array.from(gl.getUniform(X.pr,X.U.M)),B=Array.from(X.rig().M),o={M,B,yaw:s.cam[0]};for(const k of K){const g=X.mesh(k),w=RIG.weights(k,g.P,g.P.length/3);o[k]={P:Array.from(g.P),N:Array.from(g.N),b:Array.from(w[0]),w:Array.from(w[1])}}o.wy=[X.who().knee,X.who().hip];return o}"""
def W1(y,wy):
    k,h=wy;return np.where(y<8.5,y,np.where(y<48.5,8.5+(y-8.5)*(k-8.5)/40,np.where(y<84,k+(y-48.5)*(h-k)/35.5,np.where(y<131,h+(y-84)*(131-h)/47,y))))
def affine(o,k,Mp):
    g=o[k];P=np.array(g['P'],float).reshape(-1,3)/150;b=np.array(g['b']).reshape(-1,4);w=np.array(g['w'],float).reshape(-1,4)/255;B=np.array(o['B']).reshape(-1,3,4)
    arm=(w*((b>=3)&(b<=8))).sum(1);q=P.copy();q[:,1]=np.where(arm<.5,W1(P[:,1],o['wy']),P[:,1]);h=np.c_[q,np.ones(len(q))]
    p=np.einsum('nj,njrc,nc->nr',w,B[b],h);c=np.c_[p,np.ones(len(p))]@Mp;uv=np.c_[(c[:,0]/c[:,3]+1)/2,(1-c[:,1]/c[:,3])/2];ok=arm<.02
    A,_,_,_=np.linalg.lstsq(np.c_[P,np.ones(len(P))][ok],uv[ok],rcond=None);e=np.abs(np.c_[P,np.ones(len(P))][ok]@A-uv[ok])*[1024,1536];return A.T,float(np.percentile(e.max(1),95))
def shade(im,mask,top,hi):
    """명암 = 밝기 / 보통 밝기. 바깥은 1로 채우고 안쪽 값으로 조금 번지게 한다"""
    a=np.asarray(im.convert('RGB'),float)/255;L=a@[.3,.59,.11];o=np.ones(L.shape)
    m=mask;q=np.percentile(L[m],top);o[m]=L[m]/q
    inner=nd.binary_erosion(mask,iterations=3);i=nd.distance_transform_edt(~inner,return_distances=False,return_indices=True);d=nd.distance_transform_edt(~inner)
    o=o[i[0],i[1]];o=1+(o-1)*np.clip(1-(d-2)/9,0,1);return np.clip(o,.4,hi)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);x=b.new_page();x.route(lambda u:'googleapis' in u or 'gstatic' in u,lambda r:r.abort());x.goto(URL);x.wait_for_function('()=>!!(window.VIEW&&VIEW.setWho)');x.wait_for_timeout(2500)
    for w in WHO:
        at=np.ones((T,2*T));A=[]
        for i,(v,id) in enumerate((('v00','front'),('v30','q30'))):
            o=x.evaluate(JS,[w,'L_'+id,F[w+id],['tee']]);M=np.array(o['M']).reshape(4,4)
            D=Image.open(f'{OUT}/{v}_{w}_L2_dress.png').convert('RGB').resize((1024,1536))
            da=np.asarray(D,float)
            sat=da.max(2)-da.min(2);gray=(sat<26)&(da.min(2)<228);yy=np.arange(1536)[:,None]
            lb,n=nd.label(nd.binary_opening(gray&(yy>330)&(yy<860),iterations=3));cm=np.zeros(gray.shape,bool)
            if n:
                sz=nd.sum(np.ones_like(lb),lb,range(1,n+1));
                for j in range(n):
                    if sz[j]>4000:cm|=lb==j+1
            cm=nd.binary_closing(cm,iterations=3);dark=nd.gaussian_filter(da.mean(2),2)<135
            sh=shade(D,nd.binary_opening(cm&~dark,iterations=5),55,1.05);ss=shade(D,nd.binary_opening(cm&dark,iterations=5),50,1.15);cl=np.where(nd.binary_dilation(cm&dark,iterations=2),ss,sh)
            for k,S,mk in (('tee',cl,cm),):
                aff,er=affine(o,k,M);y,xx=np.where(mk);bx=[max(0,xx.min()-20),max(0,y.min()-20),min(1023,xx.max()+20),min(1535,y.max()+20)]
                im=Image.fromarray(np.uint8(np.clip(S/2*255,0,255))).crop(bx).resize((T-8,T-8),3);a=np.full((T,T),127.5);a[4:-4,4:-4]=np.asarray(im);at[:,i*T:(i+1)*T]=a/127.5
                # 꼭짓점 자리(x,y,z,1) → 모은 그림 자리(0~1)
                f=lambda r,sz,lo,hi,off,n:[(r[c]*sz)/(hi-lo)*(T-8)/(n*T) for c in range(3)]+[((r[3]*sz-lo)/(hi-lo)*(T-8)+4)/(n*T)+off]
                A+=[round(float(q),6) for q in f(aff[0],1024,bx[0],bx[2],i/2,2)+f(aff[1],1536,bx[1],bx[3],0,1)];print(w,v,k,'어긋남 px',round(er,1),'각도',o['yaw'],flush=True)
        Image.fromarray(np.uint8(np.clip(at*127.5,0,255))).save(f'../tex/{w}_shade.webp',quality=86,method=6);R[w]=A
json.dump(R,open('detail.json','w'))
