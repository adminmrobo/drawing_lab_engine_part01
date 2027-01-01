import json,numpy as np
from PIL import Image
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
M=json.load(open('mesh.json'));res={}
def marks(a,x0,x1):
    s=a[:,x0:x1].astype(int);mx=s.max(2);mn=s.min(2);sat=mx-mn
    ink=mx<250
    shorts=(sat<22)&(mx>55)&(mx<110);tee=(sat<22)&(mx>150)&(mx<232)
    H=a.shape[0];r=shorts.sum(1);w=(x1-x0)
    body=np.where((s.min(2)<245).sum(1)>0)[0]
    g=(s.min(2)<200).sum(1);line=np.where(g>.9*w)[0];sole=line.min() if len(line) else body.max()
    R=np.where(r>.10*w)[0];R=R[R>H*.35];T=np.where(tee.sum(1)>.06*w)[0];T=T[(T>H*.12)&(T<H*.5)]
    return sole,R.min(),R.max(),T.min()
def W1(M,y):
    k,h=M['knee'],M['hip'];return np.where(y<8.5,y,np.where(y<48.5,8.5+(y-8.5)*(k-8.5)/40,np.where(y<84,k+(y-48.5)*(h-k)/35.5,np.where(y<131,h+(y-84)*(131-h)/47,y))))
fig,ax=plt.subplots(1,4,figsize=(13,9));out={}
for q,k in enumerate(['haru','moa','sia','teacher']):
    m=M[k];V={p:np.array(m[p]).reshape(-1,3) for p in('body','head','tee','shorts','foot') if p in m}
    for p in V:V[p][:,1]=W1(m,V[p][:,1])
    f=np.array(Image.open(f'/tmp/sv/refs/{k}_front.png').convert('RGB'));s=np.array(Image.open(f'out/side_{k}.png').convert('RGB'))
    mid=[l for l in(512,)][0]
    # 두 사람 사이의 빈 세로줄
    col=(s[:1400].min(2)<200).sum(0);z=[x for x in range(380,660) if col[x]==0];cut=z[len(z)//2] if z else 560
    F=marks(f,0,f.shape[1]);A=marks(s,0,cut);B=marks(s,cut,s.shape[1])
    fm=np.array([F[0]-F[1],F[0]-F[2],F[0]-F[3]]);bm=np.array([B[0]-B[1],B[0]-B[2],B[0]-B[3]]);am=np.array([A[0]-A[1],A[0]-A[2],A[0]-A[3]])
    dm=np.array([V['shorts'][:,1].max(),V['shorts'][:,1].min(),V['tee'][:,1].max()])
    cf=(dm@fm)/(fm@fm) if 0 else dm[2]/fm[2]
    cs=dm[2]/bm[2]
    print(k,'cut',cut,'front cm (shorts top,hem,tee top)',(fm*cf).round(1),'side R',(bm*cs).round(1),'side L',(am*cs).round(1),'doll',dm.round(1))
    r=s[:,cut:];rows=[]
    for y in np.arange(4,148,1.):
        py=int(round(B[0]-y/cs))
        if py<0:continue
        i=np.where(r[py].min(1)<200)[0]
        if len(i)<2:continue
        # 얼굴 쪽이 왼쪽. 앞 = -x
        d=[]
        for p in V:
            v=V[p];h=v[abs(v[:,1]-y)<.6]
            if p=='foot' :continue
            if len(h):d.append((h[:,2].min(),h[:,2].max()))
        if not d:continue
        rows.append((y,i[0]*cs,i[-1]*cs,min(a for a,_ in d),max(b for _,b in d)))
    R=np.array(rows);out[k]=R
    # 앞뒤 맞춤: 발목~무릎 가운데를 맞춘다
    l=(R[:,0]>50)&(R[:,0]<75);front=-R[:,1];back=-R[:,2];sh=np.median((R[l,4]+R[l,3])/2-(front[l]+back[l])/2);R=np.c_[R,front+sh,back+sh];out[k]=R
    a=ax[q];a.plot(R[:,5],R[:,0],'r',lw=1,label='picture');a.plot(R[:,6],R[:,0],'r',lw=1);a.plot(R[:,4],R[:,0],'b',lw=1,label='doll');a.plot(R[:,3],R[:,0],'b',lw=1);a.set_aspect('equal');a.set_title(k);a.legend();a.grid(alpha=.3)
    nm=[('ankle',10),('calf',34),('knee',m['knee']),('thigh',66),('shorts',76),('hip max',(78,92)),('waist',(96,106)),('chest max',(108,122)),('shoulder',126),('neck',133)]
    for n,y in nm:
        if isinstance(y,tuple):
            j=(R[:,0]>=y[0])&(R[:,0]<=y[1]);d1=R[j,2]-R[j,1];d2=R[j,4]-R[j,3];g=np.min if n=='waist' else np.max;print('  %-10s pic %.1f doll %.1f'%(n,g(d1),g(d2)))
        else:
            i=np.argmin(abs(R[:,0]-y));print('  %-10s pic %.1f doll %.1f'%(n,R[i,2]-R[i,1],R[i,4]-R[i,3]))
np.save('prof.npy',out,allow_pickle=True);plt.tight_layout();plt.savefig('prof.png',dpi=95)
