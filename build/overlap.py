"""인형 그림과 만든 그림의 윤곽 겹침(겹친 넓이 ÷ 둘을 합친 넓이)을 잰다. 크기와 위치는 가장 잘 겹치게 맞춘다.
python3 overlap.py <인형 그림> <만든 그림> [<만든 그림>…]"""
import sys,numpy as np
from PIL import Image
from scipy import ndimage as nd
def mask(f):
    m=Image.open(f);m=Image.alpha_composite(Image.new('RGBA',m.size,'white'),m.convert('RGBA')).convert('RGB').resize((256,384),3)
    a=np.asarray(m,float);k=(a.min(2)<236)|(a.max(2)-a.min(2)>14)          # 흰 배경이 아닌 곳. 옅은 바닥 그림자는 뺀다
    k=nd.binary_closing(np.pad(k,4),iterations=2);k=nd.binary_fill_holes(k)[4:-4,4:-4];l,n=nd.label(k);return k if n<1 else np.isin(l,[i+1 for i,s in enumerate(nd.sum(k,l,range(1,n+1))) if s>60])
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
    A=mask(sys.argv[1])
    for g in sys.argv[2:]:print(g.split('/')[-1],round(best(A,mask(g)),3))
