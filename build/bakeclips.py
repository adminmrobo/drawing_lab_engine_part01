import json,struct,numpy as np,base64,glob,sys
f=glob.glob('/tmp/ara/clip/*.glb')[0] if glob.glob('/tmp/ara/clip/*.glb') else '/tmp/ara/ara3d-out/haru.glb'
d=open(f,'rb').read();n=struct.unpack('<I',d[12:16])[0];J=json.loads(d[20:20+n]);B=d[28+n:]
def acc(i):
    a=J['accessors'][i];v=J['bufferViews'][a['bufferView']];c={'SCALAR':1,'VEC3':3,'VEC4':4}[a['type']];assert a['componentType']==5126,a
    return np.frombuffer(B,np.float32,a['count']*c,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,c)
def q2m(q):
    x,y,z,w=q/np.linalg.norm(q);return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
N=J['nodes'];par={c:i for i,x in enumerate(N) for c in x.get('children',[])};ID={x.get('name'):i for i,x in enumerate(N)}
BN=['Hips','Spine2','Head']+[s+b for s in('Left','Right') for b in('Arm','ForeArm','Hand','UpLeg','Leg','Foot')]
def world(ov):
    W={}
    def g(i):
        if i in W:return W[i]
        o=ov.get(i,{});r=q2m(np.array(o.get('rotation',N[i].get('rotation',[0,0,0,1])),float));t=np.array(o.get('translation',N[i].get('translation',[0,0,0])),float)
        if i in par:R,T=g(par[i]);W[i]=(R@r,T+R@t)
        else:W[i]=(r,t)
        return W[i]
    return {b:g(ID[b]) for b in BN}
# 쉬는 자세는 스킨의 역행렬에서 얻는다
sk=J['skins'][0];a=J['accessors'][sk['inverseBindMatrices']];v=J['bufferViews'][a['bufferView']];ib=np.frombuffer(B,np.float32,a['count']*16,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,4,4).transpose(0,2,1)
bind={N[j]['name']:np.linalg.inv(ib[k]) for k,j in enumerate(sk['joints'])}
FPS=15;H=170.;OUT={}
def low(W):
    m=9
    for S,k in(('Left',1),('Right',-1)):
        R,T=W[S+'Foot'];D=R@bind[S+'Foot'][:3,:3].T;ank=bind[S+'Foot'][:3,3]
        for p in([ank[0]+k*.0155,.01,.115],[ank[0]-k*.0035,.005,-.056]):m=min(m,(T+D@(np.array(p)-ank))[1])
    return m
for A in J['animations']:
    ch={}
    for c in A['channels']:
        s=A['samplers'][c['sampler']];ch[(c['target']['node'],c['target']['path'])]=(acc(s['input'])[:,0],acc(s['output']))
    T=max(t[-1] for t,_ in ch.values());n=int(round(T*FPS));F=[];air=[]
    for i in range(n+1):
        t=min(T,i/FPS*1.0 if n==0 else i*T/n);ov={}
        for (nd,p),(ts,o) in ch.items():
            k=min(max(np.searchsorted(ts,t,'right')-1,0),len(ts)-2) if len(ts)>1 else 0
            if len(ts)>1:
                u=np.clip((t-ts[k])/(ts[k+1]-ts[k]),0,1);x,y=o[k],o[k+1]
                if p=='rotation' and x@y<0:y=-y
                v=x+(y-x)*u
            else:v=o[0]
            ov.setdefault(nd,{})[p]=v
        W=world(ov);r=[]
        for b in BN[:3]:
            D=W[b][0]@bind[b][:3,:3].T;r+=[*D[:,1],*D[:,2]]
        for S,k in(('Left',1),('Right',-1)):
            for b in('Arm','ForeArm','Hand','UpLeg','Leg'):
                c=W[S+b][0]@bind[S+b][:3,:3].T;rest=bind[S+b][:3,1];r+=[*(c@rest)]
            D=W[S+'Foot'][0]@bind[S+'Foot'][:3,:3].T;e=np.array([k*.16,0,1.]);r+=[*(D@(e/np.linalg.norm(e)))]
        F.append(r);air.append(low(W)*100)
    F=np.array(F);air=np.array(air);base=np.percentile(air,10);air=np.clip(air-max(base,0)-1.2,0,None)
    OUT[A['name']]=(F,air,T);print(A['name'],F.shape,round(T,2),'air',air.max().round(1),'P.u',F[0][:3].round(2),'uaL',F[0][18:21].round(2),'thL',F[0][27:30].round(2),'ftL',F[0][33:36].round(2))
np.save('/tmp/ara/clips.npy',OUT,allow_pickle=True)
if len(sys.argv)>1:
    for A in J['animations']:
        if A['name'] not in('Wave','Cheer','Bow','Roundhouse kick'):continue
        ch={(c['target']['node'],c['target']['path']):(acc(A['samplers'][c['sampler']]['input'])[:,0],acc(A['samplers'][c['sampler']]['output'])) for c in A['channels']}
        T=max(t[-1] for t,_ in ch.values())
        for t in np.linspace(0,T,6):
            ov={}
            for (nd,p),(ts,o) in ch.items():ov.setdefault(nd,{})[p]=o[min(np.searchsorted(ts,t),len(ts)-1)]
            W=world(ov);F=OUT[A['name']][0][int(round(t/T*(len(OUT[A['name']][0])-1)))]
            print(A['name'],round(t,2),'Rsh',W['RightArm'][1].round(2),'Rel',W['RightForeArm'][1].round(2),'Rwr',W['RightHand'][1].round(2),'Lwr',W['LeftHand'][1].round(2),'hd',W['Head'][1].round(2),'Rft',W['RightFoot'][1].round(2),'| uaR',F[36:39].round(2),'faR',F[39:42].round(2),'K',F[6:9].round(2))
