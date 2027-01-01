import numpy as np,base64,json
O=np.load('/tmp/ara/clips.npy',allow_pickle=True).item()
def nz(v):v=np.array(v,float);return v/np.linalg.norm(v)
def rx(a):a=np.radians(a);return [0,np.cos(a),np.sin(a),0,-np.sin(a),np.cos(a)]   # 앞으로 a도 숙인 위쪽·앞쪽 방향
def rz(a,b=0):a=np.radians(a);b=np.radians(b);return [-np.sin(a),np.cos(a),0,np.sin(b),0,np.cos(b)]
I0=O['Idle'][0][0]
def own(T,n,f):
    F=[];A=[]
    for i in range(n+1):
        o=dict(P=rx(0),K=rx(0),N=rx(0),air=0.);b=[I0[18+3*j:21+3*j] for j in range(12)];f(i/n,o,b);F.append(np.concatenate([o['P'],o['K'],o['N']]+[nz(x) for x in b]));A.append(o['air'])
    return np.array(F),np.array(A),T
def ramp(u,a,b):x=np.clip((u-a)/(b-a),0,1);return x*x*(3-2*x)
mx=lambda a,b,t:nz(np.array(a)*(1-t)+np.array(b)*t)
def bow(u,o,b):
    e=ramp(u,0,.33)*(1-ramp(u,.6,1));o['P']=rx(26*e);o['K']=rx(46*e);o['N']=rx(54*e)
    for s,k in((0,1),(6,-1)):
        b[s]=mx(b[s],[k*.16,-.93,.33],e);b[s+1]=mx(b[s+1],[-k*.30,-.9,.36],e);b[s+2]=mx(b[s+2],[-k*.34,-.9,.25],e);b[s+3]=mx(b[s+3],[k*.0,-1,-.10],e)
def wave(u,o,b):
    w=np.sin(u*4*np.pi);o['K']=rz(2.5+1.2*w,-3);o['N']=rz(-5,4)
    b[6]=nz([-.80,-.12+.05*w,.30]);b[7]=nz([-.10-.42*w,.97,.20]);b[8]=nz([-.10-.58*w,.95,.16])
def cheer(u,o,b):
    w=.5-.5*np.cos(u*2*np.pi);o['air']=5*max(0,np.sin(u*2*np.pi-.5))**1.2 if np.sin(u*2*np.pi-.5)>0 else 0;d=(1-w)*.30;o['K']=rx(-5+3*w);o['N']=rx(-9+3*w)
    for s,k in((0,1),(6,-1)):
        b[s]=nz([k*.62,.45+.45*w,.18]);b[s+1]=nz([k*(.02+.10*w),1,.10]);b[s+2]=nz([0,1,.05]);b[s+3]=nz([k*.10,-1,d]);b[s+4]=nz([k*.02,-1,-d*1.05])
O['own_bow']=own(2.8,42,bow);O['own_wave']=own(1.6,24,wave);O['own_cheer']=own(.8,12,cheer)
L=['ko','en','zh','ja','uz','ru','vi']
M=[ # key, source, loop, hand, yaw, names..., prompt, page
('model','Model walk (catwalk)',1,'rest',25,['모델 걷기','Catwalk','模特步','モデル歩き','Model yurishi','Походка модели','Bước đi người mẫu'],'walking like a fashion model, one foot crossing in front of the other, arms swinging softly','m'),
('run','Run',1,'fist',40,['달리기','Run','跑步','走る','Yugurish','Бег','Chạy'],'running forward, elbows bent, knees lifting, body leaning slightly forward','m'),
('leap','Jump',0,'rest',30,['제자리 뛰기','Jump on the spot','原地跳','その場ジャンプ','Joyida sakrash','Прыжок на месте','Nhảy tại chỗ'],'jumping straight up on the spot, knees bending and then stretching','m'),
('wave','own_wave',1,'open',15,['손 흔들기','Wave','挥手','手を振る','Qoʻl silkitish','Помахать рукой','Vẫy tay'],'standing and waving one raised hand','g'),
('bow','own_bow',0,'rest',45,['허리 숙여 인사','Bow','鞠躬','お辞儀','Taʼzim','Поклон','Cúi chào'],'bowing politely from the waist','g'),
('cheer','own_cheer',1,'fist',15,['환호하기','Cheer','欢呼','歓声を上げる','Shodlanish','Ликование','Reo mừng'],'cheering with both arms raised','g'),
('clap','Clap',1,'open',25,['손뼉 치기','Clap','鼓掌','拍手','Qarsak chalish','Хлопки','Vỗ tay'],'clapping both hands in front of the chest','g'),
('talk','Talk with gestures',1,'rest',25,['손짓하며 말하기','Talk with gestures','边说边比划','身ぶりで話す','Imo-ishora bilan gapirish','Разговор с жестами','Nói kèm cử chỉ'],'standing and talking, explaining with natural hand gestures','g'),
('dance','Dance (groove)',1,'rest',20,['춤추기','Dance','跳舞','ダンス','Raqs','Танец','Nhảy múa'],'dancing in place, hips and shoulders moving to the beat','g'),
('round','Roundhouse kick',0,'fist',20,['돌려차기','Roundhouse kick','回旋踢','回し蹴り','Aylanma tepish','Круговой удар ногой','Đá vòng cầu'],'throwing a roundhouse kick, the hip turning over and the leg swinging around','f'),
('combo','Punch combo (jab, cross, hook)',0,'fist',25,['연속 지르기','Punch combo','连续出拳','連続パンチ','Ketma-ket zarba','Серия ударов','Đấm liên hoàn'],'throwing a punch combination from a guard stance, the torso twisting with each punch','f'),
('turn','Full turn 360°',0,'rest',10,['한 바퀴 돌기','Full turn','转一圈','一回転','Bir aylanish','Полный оборот','Xoay một vòng'],'turning around on the spot with small steps','m'),
]
C={}
for k,src,lp,h,yaw,nm,pr,pg in M:
    F,air,T=O[src];n=len(F);a=np.concatenate([F,air[:,None]/100],1);a=np.clip(np.round(a*32000/ 1.0),-32767,32767).astype('<i2')
    C[k]=dict(n=n,rec=1 if k in('model','run','leap','turn') else 2 if k in('wave','bow','cheer') else 0,s=round(float(T)/(n-1),5),loop=lp,hand=h,yaw=yaw,name=nm,text=pr,page=pg,d=base64.b64encode(a.tobytes()).decode())
js=r'''/* 사람 동작 기록으로 만든 동작 12가지. 1초에 약 15번씩, 몸통·머리의 방향과 팔다리 마디의 방향만 담았다(뼈 길이는 인형마다 그대로).
   모델 걷기·달리기·제자리 뛰기·한 바퀴 돌기: CMU Graphics Lab Motion Capture Database(mocap.cs.cmu.edu, NSF EIA-0196217)의 기록. 이 자료만 따로 팔 수 없다.
   손 흔들기·인사·환호하기: 이 엔진에서 직접 만든 값. 나머지 다섯 가지: Ara 3D Gen(olatunde85/3d-gen, MIT)이 만든 동작.
   Ara 3D Gen으로 하루 인형에 옮긴 뒤 이 엔진의 값으로 바꿨다. 만드는 법: build/mkclips.py */
(function(G){
var C=__DATA__;
var LG=['ko','en','zh','ja','uz','ru','vi'],li=Math.max(0,LG.indexOf((document.documentElement.lang||'ko').slice(0,2))),V3=G.POSE3D.v3,S0=RIG.solve,B0=RIG.blend,K=G.LINK,N=['uaL','faL','haL','thL','shL','ftL','uaR','faR','haR','thR','shR','ftR'];
var WHY=[['Ara 3D Gen에서 만든 동작','A motion made in Ara 3D Gen','由 Ara 3D Gen 制作的动作','Ara 3D Genで作られた動作','Ara 3D Genʼda yasalgan harakat','Движение, сделанное в Ara 3D Gen','Động tác làm bằng Ara 3D Gen'][li],['사람이 움직인 기록(CMU)으로 만든 동작','A motion made from recordings of real people (CMU)','由真人动作记录（CMU）制作的动作','人の動きの記録（CMU）から作った動作','Odamlar harakati yozuvidan (CMU) yasalgan harakat','Движение по записи движений людей (CMU)','Động tác làm từ bản ghi chuyển động của người thật (CMU)'][li],['이 엔진에서 직접 만든 동작','A motion made for this engine','为本引擎自制的动作','このエンジンのために作った動作','Shu dvijok uchun yasalgan harakat','Движение, сделанное для этого движка','Động tác tự làm cho bộ máy này'][li]],PG={m:'drawing_lab_15/07_motion.html#s1',g:'drawing_lab_18/02_s_curve.html#s1',f:'drawing_lab_18/09_action.html#s1'};
function fr(u,f){u=V3.nz(u);f=V3.nz(V3.sub(f,V3.mul(u,V3.dot(f,u))));return {u:u,f:f,l:V3.crs(u,f)}}
function get(k){var a=k.split(':'),c=C[a[1]],i=+a[2];if(!c.f){var b=atob(c.d),u=new Uint8Array(b.length);for(var j=0;j<b.length;j++)u[j]=b.charCodeAt(j);c.f=new Int16Array(u.buffer);c.o=[];delete c.d}
 if(c.o[i])return c.o[i];var q=55*i,v=function(j){return [c.f[q+j]/32e3,c.f[q+j+1]/32e3,c.f[q+j+2]/32e3]},o={clip:a[1],P:fr(v(0),v(3)),K:fr(v(6),v(9)),N:fr(v(12),v(15)),bones:{},hand:{L:c.hand,R:c.hand},ft:{},wind:[0,0,0],face:'calm',air:c.f[q+54]/320/160};
 N.forEach(function(n,m){o.bones[n]=V3.nz(v(18+3*m))});['L','R'].forEach(function(s){o.ft[s]=Math.abs(o.bones['ft'+s][1])<.5});return c.o[i]=o}
RIG.solve=function(k){return k.slice(0,2)==='c:'?get(k):S0(k)};
RIG.blend=function(a,b,t){if(!a.clip||!b.clip)return B0(a,b,t);var o={clip:a.clip,bones:{},hand:a.hand,ft:t<.5?a.ft:b.ft,wind:a.wind,face:a.face,air:a.air+(b.air-a.air)*t};['P','K','N'].forEach(function(k){o[k]=fr(V3.mix(a[k].u,b[k].u,t),V3.mix(a[k].f,b[k].f,t))});N.forEach(function(k){o.bones[k]=V3.nz(V3.add(V3.mix(a.bones[k],b.bones[k],t),[0,0,1e-5]))});return o};
function put(o,k,v){Object.defineProperty(o,k,{value:v,enumerable:false})}
Object.keys(C).forEach(function(k){var c=C[k],q=[];for(var i=0;i<c.n;i++){var id='c:'+k+':'+i;q.push(id);put(K.P,id,[c.name[li]+' '+(i*c.s).toFixed(1)+' s',c.text,PG[c.page],WHY[c.rec]]);put(POSES,id,{clip:k,e:'calm'})}q.clip=c;K.M.push([c.name[li],q,c.yaw,PG[c.page],WHY[c.rec]])});
/* 이 동작의 한 장면 길이(초)와 이어 도는 동작인지. 예전 동작이면 null */
G.CLIPS={of:function(seq){return seq&&seq.clip||null},names:Object.keys(C)}
})(window);
'''.replace('__DATA__',json.dumps(C,ensure_ascii=False,separators=(',',':')))
open('../clips.js','w').write(js);print(len(js))
