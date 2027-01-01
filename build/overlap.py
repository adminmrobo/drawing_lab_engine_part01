"""인형 그림과 만든 그림의 윤곽 겹침(겹친 넓이 ÷ 둘을 합친 넓이)을 잰다. 크기와 위치는 가장 잘 겹치게 맞춘다.
python3 overlap.py [--white] <인형 그림> <만든 그림> [<만든 그림>…]"""
import sys,numpy as np
from PIL import Image
from scipy import ndimage as nd
def mask(f,gap=True):
    """인물과 소품이 있는 곳. 그림 가장자리에서 시작해 옅은 회색을 따라 번지며 배경과 바닥 그림자를 지운다. 선을 만나면 멈추므로 흰 옷은 남는다.
    gap: 팔다리 사이에 갇힌 새하얀 배경도 지운다. 순백색 옷을 입은 인형 그림은 옷까지 지워지므로 끈다(--white)."""
    a=np.asarray(Image.open(f).convert('RGB'),float);L=a.mean(2);g=np.hypot(nd.sobel(nd.gaussian_filter(L,.8),0),nd.sobel(nd.gaussian_filter(L,.8),1))/8
    ok=(a.max(2)-a.min(2)<22)&(L>120)&(g<2.6);ok=nd.binary_erosion(np.pad(ok,6,constant_values=True),iterations=2,border_value=1);l,n=nd.label(ok);P=lambda x:np.pad(x,6,mode='edge')
    k=~nd.binary_dilation(l==l[0,0],iterations=3);k=nd.binary_opening(k,iterations=4);q,m=nd.label(k);z=nd.sum(k,q,range(1,m+1));k=nd.binary_fill_holes(np.isin(q,[i+1 for i,v in enumerate(z) if v>.004*k.sum()]))
    if gap:
        R=range(1,n+1);z=nd.sum(ok,l,R);w=nd.mean(P(L),l,R);t=nd.mean(P(a[...,0]-a[...,2]),l,R)
        for i in R:
            if z[i-1]>2000 and w[i-1]>248 and abs(t[i-1])<3:k&=~nd.binary_dilation(l==i,iterations=3)
    return np.asarray(Image.fromarray(np.uint8(k[6:-6,6:-6])*255).resize((256,384),3))>127
def best(A,B):
    ya,xa=np.where(A);yb,xb=np.where(B);ca=np.array([ya.mean(),xa.mean()]);cb=np.array([yb.mean(),xb.mean()]);s0=np.sqrt(A.sum()/B.sum())
    def f(s,dy,dx):
        T=nd.affine_transform(B.astype(np.float32),[1/s,1/s],cb-(ca+[dy,dx])/s,A.shape,order=1)>.5;return (A&T).sum()/(A|T).sum()
    p=[s0,0,0];v=f(*p)
    for d in((.08,12,12),(.04,6,6),(.02,3,3),(.01,1.5,1.5)):
        go=True
        while go:
            go=False
            for i in range(3):
                for g in(1,-1):
                    q=p[:];q[i]+=g*d[i];w=f(*q)
                    if w>v+1e-5:p,v,go=q,w,True
    return v
if __name__=='__main__':
    v=[x for x in sys.argv[1:] if x!='--white'];A=mask(v[0],'--white' not in sys.argv)
    for g in v[1:]:print(g.split('/')[-1],round(best(A,mask(g)),3))
