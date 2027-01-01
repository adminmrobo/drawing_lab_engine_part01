"""옆모습 그림(GPT, 2027-01-01)으로 잰 앞뒤 두께에 인형을 맞추는 비율표 → ../shape.js
입력: meas.py가 만든 prof.npy. 줄마다 높이, 그림 앞뒤, 인형 뒤·앞, 맞춘 그림 앞·뒤(cm)"""
import numpy as np,json,sys   # 앞머리 가닥은 가슴에 묻히지 않게 0.8cm 더 앞에 둔다
R=np.load(sys.argv[1],allow_pickle=True).item();Y=np.arange(74,133,2);O={}
def sm(v,k=5):
    w=np.hanning(k+2)[1:-1];return np.convolve(np.pad(v,k//2,'edge'),w/w.sum(),'valid')
for k,r in R.items():
    y=r[:,0];f=sm(r[:,5])/np.maximum(sm(r[:,4]),3);b=sm(r[:,6])/np.minimum(sm(r[:,3]),-3)
    fade=np.clip((y-75)/7,0,1)*np.clip((130-y)/7,0,1);fade=fade*fade*(3-2*fade)
    f=1+(np.clip(f,.72,1.3)-1)*fade
    b=np.where(y>104,np.clip(b,.9,1.03),b)   # 등 위쪽은 그림의 기댄 자세가 섞여 있어 거의 그대로 둔다
    b=sm(1+(np.clip(b,.8,1.42)-1)*fade)
    j=(y>=82)&(y<=94);hb=float(np.max((b[j]-1)*np.abs(r[j,3])));j=(y>=110)&(y<=120);hf=float(np.max((f[j]-1)*r[j,4]))+.8
    O[k]=[[round(float(np.interp(q,y,v)),3) for q in Y] for v in(f,b)]+[[round(hf,2),round(hb,2)]]
open('../shape.js','w').write('''/* 옆모습 그림으로 잰 앞뒤 두께에 인형을 맞춘다. 높이 74cm부터 2cm마다 [앞 비율], [뒤 비율], 그리고 머리카락을 옮길 거리 [앞, 뒤](cm). 만드는 법: build/mkshape.py
   몸과 옷을 같은 비율로 옮기므로 몸이 옷 밖으로 나오지 않는다. 머리카락은 꺾이지 않게 아래로 갈수록 그대로 옮긴다. 머리·손·발·장식과 팔은 그대로 둔다 */
window.SHAPE=(function(){var T=%s,OFF={head:1,hand:1,fist:1,open:1,foot:1,band:1,ribbon:1,ear:1,drop:1,bow:1,beret:1,glass:1,hood:1,cord:1,pencil:1,sneaker:1,boots:1,loafers:1};
function W1(w,y){return y<8.5?y:y<48.5?8.5+(y-8.5)*(w.knee-8.5)/40:y<84?w.knee+(y-48.5)*(w.hip-w.knee)/35.5:y<131?w.hip+(y-84)*(131-w.hip)/47:y}
return {fit:function(who,wh,k,P,N){var t=T[who]||T[wh.base];if(!t||OFF[k])return;if(k==='hairL'||k==='hairS'){for(var i=0;i<P.length/3;i++){var y=P[3*i+1]/150,z=P[3*i+2]/150,c=function(a,b){var u=Math.max(0,Math.min(1,(a-y)/(a-b)));return u*u*(3-2*u)},g=Math.max(-1,Math.min(1,z/3));P[3*i+2]+=Math.round(150*(g>0?g*t[2][0]*c(128,117):g*t[2][1]*c(118,90)))}return}for(i=0;i<P.length/3;i++){var x=Math.abs(P[3*i]/150),Y=P[3*i+1]/150,Z=P[3*i+2]/150,q=(W1(wh,Y)-74)/2;if(q<=0||q>=t[0].length-1)continue;
 var j=q|0,u=q-j,a=t[Z>0?0:1],s=a[j]*(1-u)+a[j+1]*u,m=1-Math.max(0,Math.min(1,(x-12.5)/4));if(Y<97)m=x>20?0:1;s=1+(s-1)*m;if(s===1)continue;
 P[3*i+2]=Math.round(Z*s*150);var nx=N[4*i],ny=N[4*i+1],nz=N[4*i+2]/s,l=Math.hypot(nx,ny,nz)||1,l0=Math.hypot(N[4*i],N[4*i+1],N[4*i+2]);N[4*i]=Math.round(nx/l*l0);N[4*i+1]=Math.round(ny/l*l0);N[4*i+2]=Math.round(nz/l*l0)}}}})();
'''%json.dumps(O,separators=(',',':')))
