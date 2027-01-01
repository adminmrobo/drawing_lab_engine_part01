# 겹 그림 네 장(L1 몸, L2 옷, L3 완성, L4 머리카락)을 맞추고 투명 배경 PNG로 나눈 뒤 다시 쌓아 L3과 견준다
import sys,os,json,numpy as np
from PIL import Image
from scipy import ndimage as nd
SRC,OUT=sys.argv[1],sys.argv[2];H,Wd=1536,1024
L=lambda k:np.array(Image.open(f'{SRC}/{k}.png').convert('RGB')).astype(np.float32)
def bgmask(a,holes=0):
    w=a.min(2)>243;lb,n=nd.label(w);ed=set(np.unique(np.r_[lb[0],lb[-1],lb[:,0],lb[:,-1]]))-{0};m=np.isin(lb,list(ed))
    if holes:
        sz=nd.sum(w,lb,range(1,n+1))
        for i,s in enumerate(sz,1):
            if s>holes:m|=lb==i
    return m
def warp(a,s,dx,dy,cv=255.):
    if a.ndim==3:return np.stack([warp(a[...,i],s,dx,dy,cv) for i in range(3)],2)
    return nd.affine_transform(a,[1/s,1/s],offset=[-dy/s,-dx/s],order=1,cval=cv)
def fit(ma,mb,smax=.02):
    # 실루엣(0/1)을 4분의 1 크기에서 훑고 원래 크기에서 다듬는다
    best=None;A=nd.zoom(ma.astype(np.float32),.25,order=1);Bq=nd.zoom(mb.astype(np.float32),.25,order=1)
    for s in np.arange(1-smax,1+smax+1e-6,.005):
        for dx in range(-6,7):
            for dy in range(-6,7):
                oy=(1-s)*192;ox=(1-s)*128;t=nd.affine_transform(A,[1/s,1/s],offset=[-(dy+oy)/s,-(dx+ox)/s],order=1) if s!=1 else nd.shift(A,(dy,dx),order=0);e=np.abs(t-Bq).sum()
                if best is None or e<best[0]:best=(e,s,(dx+ox)*4,(dy+oy)*4)
    _,s0,x0,y0=best;best=None;ma=ma.astype(np.float32);mb=mb.astype(np.float32)
    for s in(s0-.0025,s0,s0+.0025):
        for dx in np.arange(x0-4,x0+5,2):
            for dy in np.arange(y0-4,y0+5,2):
                e=np.abs(warp(ma,s,dx,dy,0.)-mb).sum()
                if best is None or e<best[0]:best=(e,s,dx,dy)
    return best[1:]
iou=lambda a,b:(a&b).sum()/(a|b).sum()
def rgba(a,fg):
    # 가장자리에서 흰색이 섞인 만큼을 투명도로 되돌린다
    inn=nd.binary_erosion(fg,iterations=2);band=nd.binary_dilation(fg,iterations=1)&~inn
    _,ix=nd.distance_transform_edt(~inn,return_indices=True);near=nd.minimum_filter(a.mean(2),5)
    al=np.where(inn,1.,0.);al[band]=np.clip((255-a.mean(2)[band])/(255-np.minimum(near[band],215)),0,1)
    A=al[...,None];c=np.where(A>.02,(a-255*(1-A))/np.maximum(A,.02),a);return np.dstack([np.clip(c,0,255),al*255]).astype(np.uint8)
def over(base,l):al=l[...,3:]/255.;return base*(1-al)+l[...,:3]*al
def biggest(m,k=1):
    lb,n=nd.label(m)
    if not n:return m
    s=nd.sum(m,lb,range(1,n+1));return np.isin(lb,np.argsort(s)[::-1][:k]+1)
REP={}
for w in sys.argv[3:]:
  for v in('v00','v30'):
    p=f'{v}_{w}';a1,a2,a3,a4=[L(f'{p}_{x}') for x in('L1_body','L2_dress','L3_all','L4_hair')]
    f1,f2,f3=[~bgmask(x,200) for x in(a1,a2,a3)];f4=~bgmask(a4,60)
    low=np.zeros((H,Wd),bool);low[860:]=True   # 다리는 네 장에 모두 보인다
    r={'raw_iou_body_dress_legs':round(iou(f1&low,f2&low),3),'raw_iou_dress_all_legs':round(iou(f2&low,f3&low),3)}
    t2=fit(f2&low,f3&low);t1=fit(f1&low,f3&low)
    a2=warp(a2,*t2);a1=warp(a1,*t1);f2=~bgmask(a2,200);f1=~bgmask(a1,200)
    # 머리카락: L3에서 몸이 없는 쪽(머리 윗부분)의 바깥선으로 맞춘다
    top=np.zeros((H,Wd),bool);ys=np.where(f4.any(1))[0];top[:int(ys[0]+(ys[-1]-ys[0])*(.42 if w!='teacher' else .6))]=True
    # 머리카락은 색을 견주어 맞춘다
    hm=nd.binary_erosion(f4&top,iterations=3);yy0,xx0=np.where(hm);b4=None
    for sc in(.99,.995,1.,1.005,1.01):
        for dx in range(-10,11,2):
            for dy in range(-10,11,2):
                X=np.clip(np.round(sc*(xx0-512)+512+dx).astype(int),0,Wd-1);Y=np.clip(np.round(sc*(yy0-300)+300+dy).astype(int),0,H-1);q=np.minimum(np.abs(a4[yy0[::7],xx0[::7]]-a3[Y[::7],X[::7]]).mean(1),60).mean()
                if b4 is None or q<b4[0]:b4=(q,sc,512*(1-sc)+dx,300*(1-sc)+dy)
    t4=b4[1:];a4=warp(a4,*t4);f4=~bgmask(a4,60)
    for n,t in(('body',t1),('dress',t2),('hair',t4)):r['shift_'+n]=[round(float(t[0]),4),round(float(t[1]-(1-t[0])*0),1),round(float(t[2]),1)]
    mx,mn=a2.max(2),a2.min(2);sat=mx-mn;ht=np.where(f2.any(1))[0]
    y=np.arange(H)[:,None];shorts=f2&(sat<26)&(mx<125)&(y>640)&(y<880);shorts=biggest(nd.binary_opening(shorts,iterations=2));shorts=nd.binary_fill_holes(nd.binary_dilation(shorts,iterations=3))&f2
    tee=f2&(sat<30)&(mx>110)&(y>320)&(y<760)&~shorts;tee=biggest(nd.binary_opening(tee,iterations=2));tee=nd.binary_fill_holes(nd.binary_closing(nd.binary_dilation(tee,iterations=3),iterations=3))&f2&~nd.binary_erosion(shorts,iterations=3)
    # 앞쪽 머리카락: 완성 그림에서 몸 위에 보이는 머리카락만
    d=np.abs(a3-a2).mean(2);dh=np.abs(a3-a4).mean(2);front=f4&f2&(dh<d)&(d>9);front=nd.binary_closing(front,iterations=2);core=nd.binary_opening(front,iterations=4);front=nd.binary_propagation(core,mask=front&nd.binary_dilation(core,iterations=14));lb,n=nd.label(front);sz=nd.sum(front,lb,range(1,n+1)) if n else [];front=np.isin(lb,[i for i,q in enumerate(sz,1) if q>500]);front=nd.binary_dilation(front,iterations=2)&f4
    front|=f4&~nd.binary_erosion(f2,iterations=2)&(np.arange(H)[:,None]<int(ys[0]+ (ht[0]-ys[0])+90))
    P={'1_hair_back':rgba(a4,f4),'2_body':rgba(a1,f1),'3_shorts':rgba(a2,shorts),'4_tee':rgba(a2,tee),'5_hair_front':rgba(a4,f4)}
    P['5_hair_front'][...,3]=(P['5_hair_front'][...,3]*nd.gaussian_filter(front.astype(float),.8)).astype(np.uint8)
    c=np.full((H,Wd,3),255.)
    for k in sorted(P):c=over(c,P[k])
    # 장식: 다시 쌓은 그림과 완성 그림이 다른 곳 가운데 흰색·은색 덩어리
    nm={'moa':'6_ribbon','sia':'6_earrings'}.get(w)
    if nm:
        # 얼굴 옆 귀 둘레에서, 완성 그림에만 있는 회색·흰색 덩어리를 바깥선까지 떼어 낸다
        cx=int(np.where(f2[300])[0].mean());yy,xx=np.mgrid[:H,:Wd];sm=a3.max(2)-a3.min(2);df=np.abs(c-a3).mean(2)
        box=(yy>195)&(yy<335)&(xx>cx+40)&(xx<cx+170) if w=='moa' else (yy>262)&(yy<325)&(np.abs(xx-cx)<75)
        f3w=~bgmask(a3,0);g=box&f3w&(sm<(40 if w=='moa' else 30))&(a3.min(2)>(165 if w=='moa' else 95))&((df>14)|(c.min(2)>240));g=nd.binary_opening(g,iterations=1);g=nd.binary_closing(g,iterations=4);lb,n=nd.label(nd.binary_dilation(g,iterations=3))
        if n:
            z=nd.sum(g,lb,range(1,n+1));g=np.isin(lb,[i for i,q in enumerate(z,1) if q>=(.12 if w=='moa' else .3)*max(z)])&f3w;g=nd.binary_fill_holes(g);q=rgba(a3,g);q[...,3]=np.minimum(q[...,3],nd.gaussian_filter(g.astype(float),.7)*255).astype(np.uint8);P[nm]=q;c=over(c,q)
    for k,q in P.items():os.makedirs(f'{OUT}/{p}',exist_ok=True);Image.fromarray(q).save(f'{OUT}/{p}/{k}.png',optimize=True)
    fg=f3|(c.min(2)<243);e=np.abs(c-a3).mean(2);r['diff_mean']=round(float(e[fg].mean()),2);r['diff_over30_pct']=round(float((e[fg]>30).mean()*100),2);r['iou_rebuilt']=round(float(iou(c.min(2)<243,f3)),3)
    Image.fromarray(c.astype(np.uint8)).save(f'{OUT}/{p}/rebuilt.png');REP[p]=r;print(p,r,flush=True)
json.dump(REP,open(f'{OUT}/report.json','w'),indent=1)
