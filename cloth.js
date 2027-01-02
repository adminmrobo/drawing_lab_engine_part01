/* 치마 천 계산 — 외부 라이브러리 없음. 단위 cm
   치마를 세로줄과 가로줄로 나눈 격자로 보고, 무게로 처지고 다리와 바닥에 닿으면 밀려나게 한다(위치 기반 계산).
   치마 모양의 점들은 쉬는 자세에서 격자 위의 자리를 정해 두고, 격자가 움직인 만큼 따라간다.
   참고한 방법: 위치 기반 동역학(Müller 외 2007), 긴 치마를 두 다리로 나누지 않고 한 장으로 움직이는 생각(Ara 3D Gen, MIT — 코드는 새로 씀) */
(function(G){
var V=G.POSE3D.v3,add=V.add,sub=V.sub,mul=V.mul,dot=V.dot,nz=V.nz,crs=V.crs,mix=V.mix,TAU=Math.PI*2,NC=56;
var KIND={skirt:{top:95,hem:61},dress:{top:98,hem:61},maid:{top:98,hem:35},maidb:{top:98,hem:22}},PIN=91;
function ss(a,b,x){x=Math.max(0,Math.min(1,(x-a)/(b-a)));return x*x*(3-2*x)}
function W1(w,y){return y<8.5?y:y<48.5?8.5+(y-8.5)*(w.knee-8.5)/40:y<84?w.knee+(y-48.5)*(w.hip-w.knee)/35.5:y<131?w.hip+(y-84)*(131-w.hip)/47:y}
/* 쉬는 자세의 치마에서 격자를 만든다: 줄마다 가운데 자리와 방향마다의 반지름 */
function grid(g,kind,wh){var K=KIND[kind],P=g.P,n=P.length/3,i,j,c,lo=1e9;
 for(i=0;i<n;i++)lo=Math.min(lo,P[3*i+1]/150);var hem=Math.max(lo,0),NR=Math.max(8,Math.round((K.top-hem)/3))+1,dy=(K.top-hem)/(NR-1),cz=new Float32Array(NR),R=new Float32Array(NR*NC),S=new Float32Array(NR*NC),C=new Float32Array(NR*NC);
 var z0=new Float32Array(NR).fill(1e9),z1=new Float32Array(NR).fill(-1e9);
 for(i=0;i<n;i++){var y=P[3*i+1]/150,x=P[3*i]/150,z=P[3*i+2]/150,r=Math.round((K.top-y)/dy);if(r<0||r>=NR||Math.abs(x)>6)continue;z0[r]=Math.min(z0[r],z);z1[r]=Math.max(z1[r],z)}
 for(r=0;r<NR;r++)cz[r]=z1[r]>z0[r]?(z0[r]+z1[r])/2:r?cz[r-1]:0;
 function bin(f){for(i=0;i<n;i++){var y=P[3*i+1]/150,r=Math.round((K.top-y)/dy);if(r<0||r>=NR)continue;var x=P[3*i]/150,z=P[3*i+2]/150-cz[r],a=Math.atan2(x,z)/TAU*NC;c=((Math.round(a)%NC)+NC)%NC;if(r<3&&Math.abs(x)>17)continue;f(r*NC+c,Math.hypot(x,z))}}
 bin(function(k,q){S[k]=Math.max(S[k],q)});bin(function(k,q){if(q>S[k]-2.2){R[k]+=q;C[k]++}});
 for(r=0;r<NR;r++){for(c=0;c<NC;c++)if(C[r*NC+c])R[r*NC+c]/=C[r*NC+c];else R[r*NC+c]=0;for(var t=0;t<NC;t++)for(c=0;c<NC;c++){var k=r*NC+c;if(!R[k]){var a=R[r*NC+(c+1)%NC],b=R[r*NC+(c+NC-1)%NC],u=r?R[k-NC]:0;if(a||b)R[k]=(a+b)/((a?1:0)+(b?1:0));else if(u&&t>2)R[k]=u}}}
 for(t=0;t<2;t++){var R2=R.slice();for(r=0;r<NR;r++)for(c=0;c<NC;c++)R[r*NC+c]=(R2[r*NC+(c+1)%NC]+R2[r*NC+(c+NC-1)%NC]+2*R2[r*NC+c])/4}
 var X=new Float32Array(NR*NC*3);for(r=0;r<NR;r++)for(c=0;c<NC;c++){a=c/NC*TAU;k=r*NC+c;X[3*k]=Math.sin(a)*R[k];X[3*k+1]=W1(wh,K.top-r*dy);X[3*k+2]=cz[r]+Math.cos(a)*R[k]}
 return {K:K,NR:NR,dy:dy,cz:cz,R:R,X:X,hem:hem}}
/* 점마다 격자 위의 자리(세로줄, 가로줄)와 겉으로 나온 정도 */
function bind(g,gr){var n=g.P.length/3,o=new Float32Array(n*4);for(var i=0;i<n;i++){var x=g.P[3*i]/150,y=g.P[3*i+1]/150,z=g.P[3*i+2]/150,f=Math.max(0,Math.min(gr.NR-1.001,(gr.K.top-y)/gr.dy)),r=f|0,t=f-r,cz=gr.cz[r]*(1-t)+gr.cz[r+1]*t,a=Math.atan2(x,z-cz)/TAU*NC;if(a<0)a+=NC;if(a>=NC)a-=NC;var c=a|0,u=a-c,c2=(c+1)%NC,R=(gr.R[r*NC+c]*(1-u)+gr.R[r*NC+c2]*u)*(1-t)+(gr.R[(r+1)*NC+c]*(1-u)+gr.R[(r+1)*NC+c2]*u)*t;o[4*i]=a;o[4*i+1]=f;o[4*i+2]=Math.hypot(x,z-cz)-R;o[4*i+3]=Math.abs(x)>17&&y>84?0:1-ss(90,96.5,y)}return o}
function app(M,i,p){var o=i*12;return [M[o]*p[0]+M[o+1]*p[1]+M[o+2]*p[2]+M[o+3],M[o+4]*p[0]+M[o+5]*p[1]+M[o+6]*p[2]+M[o+7],M[o+8]*p[0]+M[o+9]*p[1]+M[o+10]*p[2]+M[o+11]]}
function rot(M,i,p){var o=i*12;return [M[o]*p[0]+M[o+1]*p[1]+M[o+2]*p[2],M[o+4]*p[0]+M[o+5]*p[1]+M[o+6]*p[2],M[o+8]*p[0]+M[o+9]*p[1]+M[o+10]*p[2]]}
/* 몸: 골반 중심을 0으로 둔 다리 마디와 바닥 */
function bodyOf(A){var J=A.J,M=A.M,o=J.pel,q=function(k){return sub(J[k],o)},B={o:o,floor:-o[1]+.5,u:rot(M,0,[0,1,0]),f:rot(M,0,[0,0,1]),l:rot(M,0,[1,0,0]),cu:rot(M,1,[0,1,0]),hL:q('hL'),hR:q('hR'),kL:q('kL'),kR:q('kR'),aL:q('aL'),aR:q('aR')};return B}
function lerpB(a,b,t){if(t>=1)return b;var o={o:b.o,floor:a.floor+(b.floor-a.floor)*t};['u','f','l','cu'].forEach(function(k){o[k]=nz(add(mix(a[k],b[k],t),[0,1e-5,1e-5]))});['hL','hR'].forEach(function(k){o[k]=mix(a[k],b[k],t)});
 [['L',1],['R',1]].forEach(function(s){var S=s[0],h=o['h'+S],ld=function(x,y){var l=Math.hypot.apply(0,y),d=add(mix(nz(x),nz(y),t),mul(b.f,1e-3));return mul(nz(d),l)};var k=add(h,ld(sub(a['k'+S],a['h'+S]),sub(b['k'+S],b['h'+S])));o['k'+S]=k;o['a'+S]=add(k,ld(sub(a['a'+S],a['k'+S]),sub(b['a'+S],b['k'+S])))});return o}
/* 똑바로 선 다리(계산을 시작하는 자세) */
function rest(b,wh){var d=mul(b.u,-1),o={o:b.o,floor:Math.min(b.floor,-92),u:b.u,f:b.f,l:b.l,cu:b.u,hL:b.hL,hR:b.hR};['L','R'].forEach(function(S){var l1=Math.hypot.apply(0,sub(b['k'+S],b['h'+S])),l2=Math.hypot.apply(0,sub(b['a'+S],b['k'+S]));o['k'+S]=add(o['h'+S],mul(d,l1));o['a'+S]=add(o['k'+S],mul(d,l2))});return o}
/* 다리 마디가 선 자세에서 얼마나 돌았는지: 아래쪽(-u)을 마디 방향으로 보내는 가장 짧은 회전 */
function turn(u,d,n){var a=mul(u,-1),c=dot(a,d);if(c<-.98)return mul(n,-1);var v=crs(a,d),q=crs(v,n);return add(add(n,q),mul(crs(v,q),1/(1+c)))}
function caps(b,gap){return [[b.hL,b.kL,8.6+gap,6.1+gap],[b.hR,b.kR,8.6+gap,6.1+gap],[b.kL,b.aL,5.9+gap,4.2+gap],[b.kR,b.aR,5.9+gap,4.2+gap],[add(b.hL,mul(b.u,4)),add(b.hR,mul(b.u,4)),7.4+gap,7.4+gap]]}
function Sim(g,kind,wh){this.g=grid(g,kind,wh);this.wh=wh;this.kind=kind;var q=this.g,NR=q.NR,n=NR*NC,X=q.X,E=[],self=this;
 function e(a,b,s,m){E.push(a,b,Math.hypot(X[3*a]-X[3*b],X[3*a+1]-X[3*b+1],X[3*a+2]-X[3*b+2]),s,m)}
 for(var r=0;r<NR;r++)for(var c=0;c<NC;c++){var k=r*NC+c,c1=r*NC+(c+1)%NC,c2=r*NC+(c+2)%NC;e(k,c1,.1,.5);if(r+1<NR){e(k,k+NC,1,.9);e(k,(r+1)*NC+(c+1)%NC,.12,.25);e(c1,k+NC,.12,.25)}if(r+2<NR)e(k,k+2*NC,0,.35);e(k,c2,0,.18)}
 var k;this.E=E;this.x=new Float32Array(n*3);this.v=new Float32Array(n*3);this.T=new Float32Array(n*3);this.pin=new Uint8Array(n);for(r=0;r<NR;r++)for(c=0;c<NC;c++)this.pin[r*NC+c]=q.K.top-r*q.dy>=PIN?1:0;this.rn=new Float32Array(n*3);for(k=0;k<n;k++){var aa=(k%NC)/NC*TAU;this.rn[3*k]=Math.sin(aa);this.rn[3*k+2]=Math.cos(aa)}this.hipY=W1(wh,83);this.b=null}
/* 천이 돌아가려는 모양: 골반에 달린 쉬는 모양. 아래로 갈수록 똑바로 늘어진다 */
Sim.prototype.target=function(b){var q=this.g,X=q.X,T=this.T,up=nz(add(mul(b.u,.42),[0,.58,0]));if(b.u[1]<.15)up=nz(add(mul(b.u,.35),[0,.65,0]));var f=sub(b.f,mul(up,dot(b.f,up)));if(Math.hypot.apply(0,f)<.2)f=sub(mul(b.u,-1),mul(up,-dot(b.u,up)));f=nz(f);var l=nz(crs(up,f));
 for(var k=0;k<X.length/3;k++){var x=X[3*k],y=X[3*k+1]-this.hipY,z=X[3*k+2],t=this.pin[k]?0:ss(0,26,8-y),i;for(i=0;i<3;i++){var a=b.l[i]*x+b.u[i]*y+b.f[i]*z,c=l[i]*x+up[i]*y+f[i]*z;T[3*k+i]=a*(1-t)+c*t}}
 /* 허리 위쪽은 가슴과 함께 굽는다 */
 for(k=0;k<X.length/3;k++)if(this.pin[k]){y=X[3*k+1]-this.hipY;var w=ss(91,107,X[3*k+1]);if(w>0)for(i=0;i<3;i++)T[3*k+i]+=(b.cu[i]-b.u[i])*(y-16)*w}};
/* 들어 올린 허벅지 쪽의 천은 허벅지에 얹혀 함께 간다(마찰). 반대쪽 천은 그대로 늘어진다 */
Sim.prototype.ride=function(b){var T=this.T,X=this.g.X,rn=this.rn,n=X.length/3,H=this.H||(this.H=new Float32Array(n)),dr=[nz(sub(b.kL,b.hL)),nz(sub(b.kR,b.hR))],ls=[nz(sub(b.aL,b.kL)),nz(sub(b.aR,b.kR))],hp=[b.hL,b.hR],kn=[b.kL,b.kR],dn=mul(b.u,-1),df=Math.max(-1,Math.min(1,dot(dr[0],dn)-dot(dr[1],dn)))*.5;   /* 한쪽 다리만 들면 가운데 천도 든 다리를 따라간다 */
 for(var k=0;k<n;k++){H[k]=0;if(this.pin[k])continue;var o=3*k,sx=rn[o],nw=[b.l[0]*rn[o]+b.f[0]*rn[o+2],b.l[1]*rn[o]+b.f[1]*rn[o+2],b.l[2]*rn[o]+b.f[2]*rn[o+2]],wl=ss(-.55+df,.55+df,sx),W=0,acc=[0,0,0];
  for(var i=0;i<2;i++){var w=i?1-wl:wl;if(w<=0)continue;var q=Math.max(0,dot(dr[i],nw)*1.25+Math.max(0,dot(dr[i],b.f))*.25);q=Math.min(1,q)*w;if(q<=0)continue;
   /* 쉬는 자리를 허벅지 기준으로 옮긴다. 무릎보다 긴 천은 무릎에서 아래로 꺾인다 */
   var rel=sub([b.l[0]*X[o]+b.u[0]*(X[o+1]-this.hipY)+b.f[0]*X[o+2],b.l[1]*X[o]+b.u[1]*(X[o+1]-this.hipY)+b.f[1]*X[o+2],b.l[2]*X[o]+b.u[2]*(X[o+1]-this.hipY)+b.f[2]*X[o+2]],hp[i]),al=dot(rel,dn),side=sub(rel,mul(dn,al)),L=Math.hypot.apply(0,sub(kn[i],hp[i])),t=turn(b.u,dr[i],side),P,lift=Math.max(0,Math.min(1,1-dot(dr[i],dn)));al+=lift*(Math.max(0,dot(side,dr[i]))+5);q*=ss(-4,6,al);var sl=Math.hypot.apply(0,side);if(sl>10.8){var sk=1-lift*(1-10.8/sl);side=mul(side,sk);t=mul(t,sk)}
   if(al<=L)P=add(add(hp[i],mul(dr[i],al)),t);else{var dz=nz(add(mul(ls[i],.6),[0,-.4,0]));P=add(add(kn[i],mul(dz,al-L)),turn(b.u,nz(add(dr[i],dz)),side))}
   acc=add(acc,mul(P,q));W+=q}
  if(W>0){for(i=0;i<3;i++)T[o+i]=T[o+i]*(1-W)+acc[i];H[k]=W}}};
Sim.prototype.hit=function(p,o,C,D,b){for(var m=0;m<C.length;m++){var A=C[m][0],B=C[m][1],bx=B[0]-A[0],by=B[1]-A[1],bz=B[2]-A[2],px=p[o]-A[0],py=p[o+1]-A[1],pz=p[o+2]-A[2],t=(px*bx+py*by+pz*bz)/(bx*bx+by*by+bz*bz);t=t<0?0:t>1?1:t;var qx=px-bx*t,qy=py-by*t,qz=pz-bz*t,l2=qx*qx+qy*qy+qz*qz,rr=C[m][2]+(C[m][3]-C[m][2])*t;if(l2<rr*rr){var l=Math.sqrt(l2)||1e-4,rn=this.rn,L2=bx*bx+by*by+bz*bz,nn=D[m]?turn(b.u,D[m],[b.l[0]*rn[o]+b.f[0]*rn[o+2],b.l[1]*rn[o]+b.f[1]*rn[o+2],b.l[2]*rn[o]+b.f[2]*rn[o+2]]):[b.l[0]*rn[o]+b.f[0]*rn[o+2],b.l[1]*rn[o]+b.f[1]*rn[o+2],b.l[2]*rn[o]+b.f[2]*rn[o+2]],nx=nn[0],ny=nn[1],nzz=nn[2],na=(nx*bx+ny*by+nzz*bz)/L2;nx-=bx*na;ny-=by*na;nzz-=bz*na;var nl=Math.sqrt(nx*nx+ny*ny+nzz*nzz)||1e-4;
     /* 다리는 늘 천의 안쪽에 있어야 한다: 다리 너머로 넘어간 점은 천의 겉쪽으로 되돌린다 */
     nx/=nl;ny/=nl;nzz/=nl;var qn=qx*nx+qy*ny+qz*nzz;if(qn<0){var h=-qn+Math.sqrt(Math.max(0,qn*qn+rr*rr-l2));h=Math.min(h,1.6);p[o]+=nx*h;p[o+1]+=ny*h;p[o+2]+=nzz*h}
     else{var u=Math.min(rr-l,2.2)/l;p[o]+=qx*u;p[o+1]+=qy*u;p[o+2]+=qz*u}}}};
/* 잔구김을 고르게 한 뒤 다시 몸 밖으로 민다. 보이는 모양에만 쓰고 계산 중인 값은 그대로 둔다 */
Sim.prototype.smooth=function(b){var x=this.x,n=x.length/3,NR=this.g.NR,y=x.slice(),z,C=caps(b,1.9),D=C.map(function(c,i){return i<4?nz(sub(c[1],c[0])):null}),t,k,i;for(t=0;t<3;t++){z=y.slice();for(k=0;k<n;k++){if(this.pin[k])continue;var r=(k/NC)|0,c=k%NC,a=r*NC+(c+1)%NC,e=r*NC+(c+NC-1)%NC,u=k-NC,d=r+1<NR?k+NC:-1;for(i=0;i<3;i++){var h=(z[3*a+i]+z[3*e+i])/2,v=d<0?h:(z[3*u+i]+z[3*d+i])/2;y[3*k+i]=z[3*k+i]*.4+h*.35+v*.25}}for(k=0;k<n;k++)if(!this.pin[k]){this.hit(y,3*k,C,D,b);if(y[3*k+1]<b.floor)y[3*k+1]=b.floor}}this.y=y;this.nor(y)};
Sim.prototype.step=function(b,it,gs,hold){var x=this.x,v=this.v,T=this.T,E=this.E,n=x.length/3,p=this.p||(this.p=new Float32Array(x.length)),i,k,j,C=caps(b,1.7),D=C.map(function(c,i){return i<4?nz(sub(c[1],c[0])):null}),pin=this.pin,fl=b.floor;this.target(b);this.ride(b);
 for(k=0;k<n;k++){if(pin[k]){for(i=0;i<3;i++){p[3*k+i]=T[3*k+i]}continue}for(i=0;i<3;i++)p[3*k+i]=x[3*k+i]+v[3*k+i]*.86;p[3*k+1]-=gs}
 for(j=0;j<it;j++){
  for(var e=0;e<E.length;e+=5){var a=3*E[e],c=3*E[e+1],dx=p[c]-p[a],dy=p[c+1]-p[a+1],dz=p[c+2]-p[a+2],d=Math.sqrt(dx*dx+dy*dy+dz*dz)||1e-6,L=E[e+2],s=d>L?E[e+3]:E[e+4];if(!s)continue;var wa=pin[E[e]]?0:1,wc=pin[E[e+1]]?0:1,w=wa+wc;if(!w)continue;var q=s*(d-L)/d/w;if(wa){p[a]+=dx*q;p[a+1]+=dy*q;p[a+2]+=dz*q}if(wc){p[c]-=dx*q;p[c+1]-=dy*q;p[c+2]-=dz*q}}
  for(k=0;k<n;k++){if(pin[k])continue;var o=3*k;for(i=0;i<3;i++)p[o+i]+=(T[o+i]-p[o+i])*(hold+this.H[k]*.14);
   this.hit(p,o,C,D,b);
   if(p[o+1]<fl){p[o+1]=fl}}}
 for(k=0;k<3*n;k++){v[k]=Math.max(-1.1,Math.min(1.1,p[k]-x[k]));x[k]=p[k]}this.nor()};
/* 정지 자세: 선 자세에서 시작해 다리를 천천히 옮긴 뒤 가라앉힌다. 동작: 바로 앞 순간에서 이어 간다 */
Sim.prototype.solve=function(A,cont){var b=bodyOf(A),i,N;if(cont&&this.b){N=3;for(i=1;i<=N;i++)this.step(lerpB(this.b,b,i/N),6,.16,.012)}else{var a=rest(b,this.wh);this.target(a);this.x.set(this.T);this.v.fill(0);this.nor();N=70;for(i=1;i<=N;i++)this.step(lerpB(a,b,i/N),8,.08,.006);for(i=0;i<36;i++)this.step(b,10,.14,.003)}this.b=b;this.smooth(b)};
Sim.prototype.nor=function(x){x=x||this.x;var NR=this.g.NR,N=this.N||(this.N=new Float32Array(x.length));for(var r=0;r<NR;r++)for(var c=0;c<NC;c++){var k=3*(r*NC+c),a=3*(r*NC+(c+1)%NC),b=3*(r*NC+(c+NC-1)%NC),u=3*(Math.max(0,r-1)*NC+c),d=3*(Math.min(NR-1,r+1)*NC+c),n=crs([x[a]-x[b],x[a+1]-x[b+1],x[a+2]-x[b+2]],[x[u]-x[d],x[u+1]-x[d+1],x[u+2]-x[d+2]]);n=nz(add(n,[0,1e-6,0]));N[k]=n[0];N[k+1]=n[1];N[k+2]=n[2]}};
/* 격자를 따라 모양의 점과 면 방향을 옮긴다. 넷째 값은 천을 따르는 몫 */
Sim.prototype.skin=function(g,ex){var B=g.cb&&g.cbk===this?g.cb:(g.cbk=this,g.cb=bind(g,this.g)),n=B.length/4,o=new Float32Array(n*4),m=new Float32Array(n*3),x=this.y,N=this.N,NR=this.g.NR,O=this.b.o;
 for(var i=0;i<n;i++){var w=B[4*i+3];if(w<=0)continue;var a=B[4*i],f=B[4*i+1],c=a|0,u=a-c,c2=(c+1)%NC,r=f|0,t=f-r,k=[3*(r*NC+c),3*(r*NC+c2),3*((r+1)*NC+c),3*((r+1)*NC+c2)],q=[(1-u)*(1-t),u*(1-t),(1-u)*t,u*t],P=[0,0,0],M=[0,0,0],h=[0,0,0],d=[0,0,0],j,e;
  for(j=0;j<3;j++){P[j]=x[k[0]+j]*q[0]+x[k[1]+j]*q[1]+x[k[2]+j]*q[2]+x[k[3]+j]*q[3];M[j]=N[k[0]+j]*q[0]+N[k[1]+j]*q[1]+N[k[2]+j]*q[2]+N[k[3]+j]*q[3];h[j]=x[k[1]+j]-x[k[0]+j]+x[k[3]+j]-x[k[2]+j];d[j]=x[k[0]+j]-x[k[2]+j]+x[k[1]+j]-x[k[3]+j]}
  M=nz(M);h=nz(sub(h,mul(M,dot(h,M))));d=crs(M,h);e=B[4*i+2]+ex;o[4*i]=P[0]+M[0]*e+O[0];o[4*i+1]=Math.max(.3,P[1]+M[1]*e+O[1]);o[4*i+2]=P[2]+M[2]*e+O[2];o[4*i+3]=w;
  /* 쉬는 면 방향을 세로·가로·겉 세 쪽으로 나눠 새 방향에 다시 얹는다 */
  var an=a/NC*TAU,sn=Math.sin(an),cs=Math.cos(an),nx=g.N[4*i],ny=g.N[4*i+1],nn=g.N[4*i+2],cr=nx*sn+nn*cs,ch=nx*cs-nn*sn;for(j=0;j<3;j++)m[3*i+j]=M[j]*cr+h[j]*ch+d[j]*ny}
 return [o,m]};
var SC={};
/* 짧은 치마는 밑단이 거칠어져 기본으로 끈다. 켜 보려면 CLOTH.short=true */
G.CLOTH={on:true,short:false,use:function(k){return this.on&&(this.short||k==='maid'||k==='maidb')},kinds:KIND,get:function(who,wh,g,kind,A,key,cont){var id=who+kind,s=SC[id];if(!s||s.m!==g){s=SC[id]={m:g,s:new Sim(g,kind,wh),k:'',v:0}}if(s.k!==key){var l=s.seq,ok=false;if(cont&&l&&l.q===cont.q){var dt=Math.abs(cont.t-l.t);if(cont.loop)dt=Math.min(dt,cont.n-dt);ok=dt<=cont.d}s.s.solve(A,ok);s.k=key;s.seq=cont;s.v++}return s}};
})(window);
