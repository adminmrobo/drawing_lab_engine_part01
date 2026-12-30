/* 연구소 작화 인형 보기 — 외부 라이브러리 없음 */
(function(){
var cv=document.getElementById('gl'),gl=cv.getContext('webgl',{antialias:true,preserveDrawingBuffer:true});if(!gl){document.getElementById('err').hidden=false;return}
gl.getExtension('OES_standard_derivatives');
var VS=`attribute vec3 p;attribute vec4 n;uniform mat4 M;uniform float ol,part,fit,hout;varying vec3 P,N;varying float w;
void main(){P=p/150.;N=normalize(n.xyz);w=n.w/127.;float nk=length(vec3(P.x/6.6,(P.y-133.3)/6.6,(P.z-1.2)/8.4));vec3 q=P;
 if(part>4.5&&part<14.5||part>17.5)q+=N*fit*smoothstep(1.2,1.7,nk);
 if(part>3.5&&part<4.5&&abs(P.x)<11.){float k=smoothstep(141.,126.,P.y)*hout;q.z+=-k*smoothstep(0.,-6.,P.z)+k*.8*smoothstep(3.,7.,P.z);q.x+=sign(P.x)*k*.2;}
 vec4 c=M*vec4(q,1.);if(ol>0.)c=M*vec4(q+N*ol,1.);gl_Position=c;}`;
var FS=`#extension GL_OES_standard_derivatives : enable
precision highp float;varying vec3 P,N;varying float w;uniform float ol,mode,part,px,fit,cut,shoeTop;uniform vec4 cov;uniform vec3 col;uniform vec3 L,V;
float ln(float d,float s){return 1.-smoothstep(s*.6,s*1.4,abs(d)/max(fwidth(d),1e-4)/px);}
vec3 rgb(float r,float g,float b){return vec3(r,g,b)/255.;}
bool hide(float nk){float y=P.y;
 if(part<.5){if(mode>.5&&mode<1.5)return false;bool arm=w>=.5;if(arm)return y>cov.y;return (y>cov.x&&nk>1.05)||(y<=93.5&&y>cov.w);}
 if(part>4.5&&P.y<cut&&(part<15.5||part>17.5))return true;if(part>15.5&&part<17.5&&P.y>shoeTop)return true;return false;}
void main(){vec3 ink=rgb(38.,40.,62.);float nk=length(vec3(P.x/6.6,(P.y-133.3)/6.6,(P.z-1.2)/8.4));if(hide(nk))discard;
 if(ol>0.){gl_FragColor=vec4(mode>1.5&&mode<2.5?rgb(45.,50.,78.):ink,1.);return;}
 vec3 n=normalize(N),c;float x=P.x,y=P.y,z=P.z,ax=abs(x),li=0.;bool arm=w>.45;vec3 skin=rgb(255.,224.,202.);
 if(mode>1.5&&mode<2.5){gl_FragColor=vec4(rgb(45.,50.,78.),1.);return;}bool cl=mode<.5||mode>2.5;
 float df=dot(n,L)*.5+.5;
 if(part>3.5&&part<4.5){c=w>.5?rgb(58.,76.,150.):rgb(243.,132.,152.);float th=atan(x,z+1.2),zg=abs(fract(th*3.1)-.5)*2.,by=(y-(155.2+.55*zg+.25*sin(th*17.)))*.8;if(ax<8.3&&y>150.)c=mix(c,w>.5?rgb(110.,132.,204.):rgb(255.,192.,200.),.6*(1.-smoothstep(.3,.62,abs(by)))*smoothstep(.1,.45,zg));
  if(y<146.&&z<-3.){float q=x*.62+.35*sin(y*.06);li=max(li,.14*ln(fract(q)-.5,.6)*step(.2,abs(n.z)));}if(mode>.5&&mode<1.5)c=mix(c,vec3(.93),.45);}
 else if(part>4.5){c=col;float hy=cut>0.?cut:0.;bool fr=z>0.;
  if(part<5.5||part>17.5){ /* 티셔츠·블라우스 */
   if(fr&&part<5.5){float a1=y-(107.5+.32*(ax-4.)+.05*(ax-4.)*(ax-4.)),a2=y-(98.+.22*x-.02*x*x),a3=y-(94.6-.16*x-.012*x*x),a4=y-(118.6+.9*(ax-9.));
    li=max(li,.42*ln(a1,.6)*step(3.4,ax)*step(ax,8.6));li=max(li,.42*ln(a2,.6)*step(-1.,x)*step(x,8.));li=max(li,.42*ln(a3,.6)*step(-8.,x)*step(x,1.5));li=max(li,.5*ln(a4,.6)*step(9.,ax)*step(ax,11.4));}
   if(part<5.5)li=max(li,.7*max(ln((nk-1.17)*6.,.7),ln(y-92.7-.012*z*z,.7)*step(ax,14.)));else if(fr&&y<124.){li=max(li,.45*ln(x,.7));if(abs(fract((y-94.)/6.)-.5)<.07&&ax<.45)c=mix(c,vec3(.75),.8);}}
  else if(part<6.5){li=max(li,.6*ln(y-max(73.2,hy+1.4),.7)*step(3.,ax));if(fr)li=max(li,.8*ln(x,.8)*step(76.,y));li=max(li,.45*ln(z-.5-.12*(y-80.),.7)*step(10.,ax));}
  else if(part<7.5){if(y<87.4&&ax<17.5)c*=.94;li=max(li,.7*ln(y-87.4,.8)*step(ax,17.5));if(fr&&ax<17.){float sl=(y-99.)+2.*(ax-5.6);li=max(li,.75*ln(y-99.2,.8)*step(ax,5.6));li=max(li,.75*ln(sl,.8)*step(5.6,ax)*step(ax,8.4));li=max(li,.75*ln(ax-8.4,.8)*step(y,93.4)*step(87.4,y));
     float sx=ax-(2.1+.03*(125.-y));if(abs(sx)<.36&&y>112.&&y<125.5){c=vec3(.98);if(abs(sx)>.24)li=.5;}}}
  else if(part<8.5){if(y<17.4&&hy<13.)c=mix(c,vec3(.93,.95,1.),.5);if(fr)li=max(li,.75*ln(x,.8)*step(79.,y));li=max(li,.4*ln(z-.4,.7)*step(3.,ax)*step(17.5,y));if(fr)li=max(li,.6*ln(length(vec2(ax-13.6,y-93.)/vec2(5.4,8.))-1.,.8));if(hy<13.)li=max(li,.6*ln(y-17.4,.8));else li=max(li,.6*ln(y-hy-1.4,.7));li=max(li,.5*ln(y-90.4,.7));}
  else if(part<9.5){li=max(li,.7*ln(y-93.4,.8));li=max(li,.6*ln(y-hy-1.3,.7));}
  else if(part<10.5){if(y>98.2&&y<101.4){c=mix(c,rgb(236.,128.,150.),.85);if(fr&&ax<1.7){c=vec3(.97);if(ax<1.&&abs(y-99.8)<.8)c=rgb(236.,128.,150.);}}li=max(li,.6*max(ln(y-98.2,.8),ln(y-101.4,.8)));li=max(li,.55*ln(y-hy-1.3,.7));li=max(li,.6*ln((nk-1.13)*6.,.7));}
  else if(part<11.5){li=max(li,.7*ln(y-109.8,.8));}
  else if(part<12.5){li=max(li,.6*ln(y-max(14.6,hy+1.6),.7));li=max(li,.6*ln(y-91.2,.7));if(fr&&abs(ax-.9-.05*(91.-y))<.22&&y>82.&&y<91.)c=vec3(.95);if(fr)li=max(li,.55*ln(ax-11.8-.25*(y-86.),.8)*step(80.,y));}
  else if(part<14.5){float pk=max(abs(ax-12.4)-3.6,abs(y-(part<13.5?77.:82.))-5.2);if(fr&&N.z>.15)li=max(li,.7*ln(pk,.8));if(part>13.5&&fr&&abs(ax-5.6)<.62&&abs(fract((y-74.)/12.)-.5)<.055&&y<112.)c=rgb(226.,190.,120.);if(N.z*z<0.&&ax<14.&&N.y<.7)c*=.86;}
  else if(part<15.5){float gx=abs(fract(x*.34+z*.2)-.5),gy=abs(fract(y*.34)-.5);c=mix(vec3(.97),col,.5*step(.25,gx)+.5*step(.25,gy));}
  else if(part<16.5){if(y<2.15)c=vec3(.98);else if(z>13.2&&y<4.6)c=vec3(.97);li=max(li,.7*ln(y-2.15,.8));li=max(li,.6*ln(z-13.2,.8)*step(y,4.7)*step(2.15,y));if(y>4.4&&z>3.4&&z<12.&&abs(fract(z*.62)-.5)<.17&&abs(ax-10.6)<1.7)c=vec3(1.);}
  else {if(y<2.15)c=rgb(60.,48.,46.);li=max(li,.7*ln(y-2.15,.8));li=max(li,.55*ln(y-(shoeTop<30.?shoeTop:28.),.8));}
  if(N.y<-.75&&(part>8.5&&part<10.5||part>12.5&&part<14.5))c*=.5;
  if(mode>2.5&&(part<15.5||part>17.5)){float g=w*6.+fit;c=mix(rgb(230.,84.,120.),mix(rgb(250.,212.,160.),rgb(200.,224.,244.),smoothstep(1.4,3.6,g)),smoothstep(.75,1.5,g));}
 }
 else if(cl){c=skin;
  if(part<.5&&z>0.){li=max(li,.4*ln(y-49.4-.25*(ax-7.6)*(ax-7.6),.6)*step(abs(ax-7.6),1.3));li=max(li,.35*ln(y-129.4-.10*(ax-1.),.6)*step(1.2,ax)*step(ax,3.8));}
  if(part>.5&&part<1.5&&z>3.){float s=x>0.?1.:-1.;vec2 e=vec2(ax-3.9,y-144.9)/1.09;float q=clamp(1.-e.x*e.x/5.3,0.,1.),up=1.62*pow(q,.55)+.03*e.x,lo=-1.5*pow(q,.7);
   c=mix(c,rgb(255.,188.,176.),.45*smoothstep(1.,.2,length(vec2(e.x-.5,e.y+2.7)/vec2(1.7,.9))));
   if(abs(e.x)<2.3&&e.y<up&&e.y>lo){c=vec3(1.);vec2 k=vec2(e.x+.12,e.y-.08);float b=length(k/vec2(1.36,1.72));if(b<1.){c=mix(rgb(28.,62.,140.),rgb(96.,196.,240.),clamp(.5-k.y*.42,0.,1.));if(b>.86)c=rgb(30.,52.,112.);if(length(k/vec2(.5,.7))<1.)c=rgb(18.,30.,74.);if(length((k-vec2(-.42*s,.68))/vec2(.38,.42))<1.||length((k-vec2(.45*s,-.62))/vec2(.2,.22))<1.)c=vec3(1.);}c*=mix(1.,.86,smoothstep(up-.55,up-.2,e.y));}
   float lt=.20+.13*smoothstep(-1.5,1.8,e.x);if(e.x>-2.1&&e.x<2.55&&abs(e.y-(e.x>2.2?.2+(e.x-2.2)*.55:up)-lt*.3)<lt)c=rgb(44.,34.,56.);
   if(e.x>.2&&e.x<2.&&abs(e.y-lo)<.07)c=rgb(110.,72.,92.);if(abs(e.x)<1.7&&abs(e.y-up-.62)<.055)c=rgb(214.,150.,138.);
   if(abs(e.x-.1)<1.9&&abs(e.y-2.95-.10*e.x+.09*e.x*e.x)<.11)c=rgb(150.,74.,96.);
   if(abs(y-138.9-.17*x*x)<.085&&ax<1.25)c=rgb(178.,86.,90.);if(length((vec2(x,y)-vec2(.12,141.35))/vec2(.2,.3))<1.)c=rgb(226.,160.,142.);}
 }else{ /* 구조: 덩어리마다 한 가지 색 */
  vec3 H=rgb(255.,226.,168.),R=rgb(158.,196.,238.),Wt=rgb(226.,232.,240.),Pv=rgb(244.,170.,158.),U=rgb(188.,220.,190.),F=rgb(222.,238.,206.);
  if(part>.5&&part<1.5){c=y>135.6?H:Wt;li=max(li,ln(y-145.1,.8)*step(135.6,y));}
  else if(part>1.5&&part<2.5)c=H;else if(part>2.5)c=H;
  else if(arm){c=y>101.6?U:F;li=max(li,ln(y-101.6,1.2));li=max(li,ln(y-83.2,1.));li=max(li,ln(w-.45,1.2));}
  else{c=y>129.5?Wt:y>106.?R:y>96.5?Wt:y>76.?Pv:y>48.5?U:F;li=max(li,max(ln(y-129.5,1.),max(ln(y-106.,1.2),ln(y-96.5,1.2))));li=max(li,max(ln(y-76.,1.2),ln(y-48.5,1.2)));li=max(li,ln(w-.45,1.2));
   li=max(li,.45*max(ln(y-116.8,.7),max(ln(y-84.5,.7),max(ln(y-33.,.7),ln(y-62.,.7)))));}
  if(part<1.5&&!arm&&y>76.&&ax<3.&&abs(z)>1.){float q=ln(x,1.5);c=mix(c,rgb(217.,45.,96.),q);}
  if(part<.5&&!arm&&y<76.){float cx=y>48.?mix(7.7,7.6,(y-48.)/28.):mix(9.8,7.7,y/48.);c=mix(c,rgb(217.,45.,96.),ln(ax-cx,1.1)*step(.35,abs(n.z)));}
 }
 if(cl&&part>.5&&z>3.&&(part<1.5||(part>3.5&&part<4.5))){vec2 e=vec2(ax-3.9,y-148.6);if(abs(e.x)<1.75&&abs(e.y+.09*e.x*e.x-.10*e.x)<.15-.05*abs(e.x-.2)/1.8)c=mix(c,rgb(150.,58.,88.),part>1.5?.7:.95);}
 float s=smoothstep(.50,.44,df);vec2 g=gl_FragCoord.xy/px;float h=smoothstep(.25,.75,abs(fract((g.x+g.y*1.15)/5.2)-.5)*2.);
 c=mix(c,c*vec3(.80,.78,.88),s*(.62+.38*h));float s2=smoothstep(.27,.21,df);c=mix(c,c*vec3(.86,.84,.92),s2);
 c+=.03*smoothstep(.80,.92,df);c=mix(c,ink,li*.85);gl_FragColor=vec4(c,1.);}`;
function sh(t,s){var o=gl.createShader(t);gl.shaderSource(o,s);gl.compileShader(o);if(!gl.getShaderParameter(o,gl.COMPILE_STATUS))throw gl.getShaderInfoLog(o);return o}
var pr=gl.createProgram();gl.attachShader(pr,sh(gl.VERTEX_SHADER,VS));gl.attachShader(pr,sh(gl.FRAGMENT_SHADER,FS));gl.bindAttribLocation(pr,0,'p');gl.bindAttribLocation(pr,1,'n');gl.linkProgram(pr);gl.useProgram(pr);
var U={};['M','ol','mode','part','px','L','V','fit','cut','cov','col','hout','shoeTop'].forEach(function(k){U[k]=gl.getUniformLocation(pr,k)});
function buf(t,d){var b=gl.createBuffer();gl.bindBuffer(t,b);gl.bufferData(t,d,gl.STATIC_DRAW);return b}
var G={},PT={body:0,head:1,hand:2,foot:3,hairL:4,hairS:4,tee:5,shorts:6,hoodie:7,jeans:8,skirt:9,dress:10,sport:11,jogger:12,labcoat:13,coat:14,scarf:15,sneaker:16,boots:17,blouse:18};
async function load(){var b=atob(DOLL.z),a=new Uint8Array(b.length);for(var i=0;i<b.length;i++)a[i]=b.charCodeAt(i);var r=await new Response(new Blob([a]).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer();DOLL.z='';
 for(var k in DOLL.h){var h=DOLL.h[k],o=h[0],n=h[1],m=h[2],d=new Int16Array(r,o,n*3),P=new Int16Array(n*3),q=new Int8Array(r,o+n*6,n*4),N=new Int8Array(n*4),x,y,s=0;
  for(x=0;x<3;x++)for(s=0,y=0;y<n;y++){s+=d[x*n+y];P[y*3+x]=s}for(x=0;x<4;x++)for(y=0;y<n;y++)N[y*4+x]=q[x*n+y];
  var e=new Int16Array(r,o+n*10+(n*10)%2,m),I=new Uint16Array(m);for(s=0,y=0;y<m;y++){s=(s+e[y])&65535;I[y]=s}
  G[k]={p:buf(gl.ARRAY_BUFFER,P),n:buf(gl.ARRAY_BUFFER,N),i:buf(gl.ELEMENT_ARRAY_BUFFER,I),c:m}}ready=true;draw()}
var ready=false;
gl.enableVertexAttribArray(0);gl.enableVertexAttribArray(1);gl.enable(gl.DEPTH_TEST);gl.enable(gl.CULL_FACE);
/* 옷마다: 몸을 가릴 높이, 소매 끝, 하의 끝과 길이 범위 */
var TOP={tee:[93.5,117],hoodie:[90,88],blouse:[93.5,110],dress:[98,110],sport:[999,999]},BOT={shorts:[71,79,4],jeans:[11,66,3.5],skirt:[63.8,74,0],jogger:[10,66,3.5],dress:[63.8,74,0]};
var S=window.VIEW={top:'tee',bot:'shorts',outer:'',scarf:false,shoes:'foot',fit:0,len:0,col:{top:'#c8c6d4',bot:'#60616a',outer:'#f7f8fb',scarf:'#3a3b46',shoes:'#b9a3dc'},yaw:0,pitch:0,mode:0,hair:'hairL',one:true,cam:{yaw:0,pitch:0,dist:3,fov:35,roll:0,aim:84}};
function mat(yaw,pitch,asp){var a=yaw*Math.PI/180,b=pitch*Math.PI/180,ca=Math.cos(a),sa=Math.sin(a),cb=Math.cos(b),sb=Math.sin(b),D=620,f=D/92,n=300,r=900;
 /* 행: 오른쪽, 위, 앞(카메라 쪽) */
 var X=[ca,0,sa],Z0=[-sa*cb,sb,ca*cb],Y=[sa*sb,cb,-ca*sb],c=[0,83,0],d=function(v){return -(v[0]*c[0]+v[1]*c[1]+v[2]*c[2])};
 var zf=S.zoom||1;f*=zf;c[1]=S.cy||84;D=620;var A=-(r+n)/(r-n),B=-2*r*n/(r-n),ff=Math.min(f,f*asp*92/36*1.);
 return new Float32Array([ff/asp*X[0],ff*Y[0],-A*-1*Z0[0]*1,-Z0[0], ff/asp*X[1],ff*Y[1],A*Z0[1]*1,-Z0[1], ff/asp*X[2],ff*Y[2],A*Z0[2],-Z0[2], ff/asp*d(X),ff*d(Y),A*(d(Z0)-D)+B,-(d(Z0)-D)].map(function(v,i){return i===2?A*Z0[0]:v}))}
/* 카메라: 15편과 같은 값. 옆 회전(0 정면, 90 인물의 왼쪽), 위아래(+ 내려다봄), 거리 m, 화각, 기울기 */
function camera(c,asp){var y=c.yaw*Math.PI/180,p=Math.max(-60,Math.min(89,c.pitch))*Math.PI/180,D=c.dist*100,b=[Math.sin(y)*Math.cos(p),Math.sin(p),Math.cos(y)*Math.cos(p)],T=[0,c.aim,0],C=[0,1,2].map(function(i){return T[i]+b[i]*D});
 var r=[Math.cos(y),0,-Math.sin(y)],u=[b[1]*r[2]-b[2]*r[1],b[2]*r[0]-b[0]*r[2],b[0]*r[1]-b[1]*r[0]],o=c.roll*Math.PI/180,R=r.map(function(v,i){return v*Math.cos(o)+u[i]*Math.sin(o)}),Up=u.map(function(v,i){return v*Math.cos(o)-r[i]*Math.sin(o)});
 var f=1/Math.tan(c.fov*Math.PI/360),n=8,z=3000,A=(z+n)/(n-z),B=2*z*n/(n-z),d=function(v){return -(v[0]*C[0]+v[1]*C[1]+v[2]*C[2])},m=[];if(asp<.56)f*=asp/.56;
 for(var i=0;i<3;i++)m.push(f/asp*R[i],f*Up[i],A*b[i],-b[i]);m.push(f/asp*d(R),f*d(Up),A*d(b)+B,-d(b));return new Float32Array(m)}
function hex(h){return [1,3,5].map(function(i){return parseInt(h.substr(i,2),16)/255})}
function draw(){if(!ready)return;var q=Math.min(3,Math.max(2,devicePixelRatio||1)),W=cv.clientWidth*q|0,H=cv.clientHeight*q|0;if(cv.width!==W||cv.height!==H){cv.width=W;cv.height=H}
 gl.viewport(0,0,W,H);gl.clearColor(1,1,1,1);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);var add=S.one?[0]:[0,90,180],w=W/add.length;
 add.forEach(function(a,i){gl.viewport(i*w,0,w,H);var y=S.yaw+a,r=y*Math.PI/180,l=[-.42,.55,.72],m=S.one?camera(S.cam,w/H):mat(y,S.pitch,w/H);if(S.one)r=-S.cam.yaw*Math.PI/180;S.ol=S.one?Math.max(.045,Math.min(.42,.17*S.cam.dist*Math.tan(S.cam.fov*Math.PI/360)*200/184)):.17;gl.uniformMatrix4fv(U.M,false,m);
  gl.uniform3f(U.L,...(function(v){var n=Math.hypot(v[0],v[1],v[2]);return v.map(function(t){return t/n})})([l[0]*Math.cos(r)-l[2]*Math.sin(r),l[1],l[0]*Math.sin(r)+l[2]*Math.cos(r)]));gl.uniform1f(U.px,q);gl.uniform1f(U.mode,S.mode);
  var bare=S.mode===1,dr=S.top==='dress',bk=dr?'dress':S.bot,bt=BOT[bk],cut=bt[0]+(bt[1]-bt[0])*S.len,sk=bk==='skirt'||dr,tp=TOP[S.top],L=[['body'],['head'],['hand'],[S.shoes==='foot'||bare?'foot':S.shoes,'shoes'],[S.hair]];
  if(!bare){if(sk)L.push(['shorts','bot',.62,72.5]);if(!dr)L.push([S.bot,'bot',1,cut]);L.push([S.top,dr?'top':'top',1,dr?cut:0]);if(S.outer)L.push([S.outer,'outer']);if(S.scarf)L.push(['scarf','scarf'])}
  gl.uniform4f(U.cov,bare?999:tp[0],bare?999:Math.min(tp[1],S.outer?90:999),0,bare?999:sk?76.5:cut+bt[2]);gl.uniform1f(U.hout,bare||S.mode===9?0:(S.outer?4.6:S.top==='hoodie'?3.6:0)+S.fit*.8+(S.scarf?1.6:0));
  gl.uniform1f(U.shoeTop,!sk&&(S.bot==='jeans'||S.bot==='jogger')&&S.len<.25?16:99);
  L.forEach(function(it){var k=it[0],g=G[k];var under=it[2]===.62;var c=hex(S.col[it[1]]||'#ffffff');if(under)c=c.map(function(q){return q*.62});gl.uniform3f(U.col,c[0],c[1],c[2]);gl.uniform1f(U.cut,it[3]||0);gl.uniform1f(U.fit,under?0:(it[1]==='outer'?S.fit*1.1+.0:it[1]==='top'&&S.bot&&S.top!=='blouse'&&S.top!=='sport'?S.fit*1.05:S.fit*(S.top==='blouse'&&it[1]==='top'?.8:S.top==='sport'&&it[1]==='top'?.15:1)));gl.bindBuffer(gl.ARRAY_BUFFER,g.p);gl.vertexAttribPointer(0,3,gl.SHORT,false,0,0);gl.bindBuffer(gl.ARRAY_BUFFER,g.n);gl.vertexAttribPointer(1,4,gl.BYTE,false,0,0);gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,g.i);gl.uniform1f(U.part,PT[k]);
   gl.uniform1f(U.ol,0);gl.cullFace(gl.BACK);gl.drawElements(gl.TRIANGLES,g.c,gl.UNSIGNED_SHORT,0);gl.uniform1f(U.ol,S.ol);gl.cullFace(gl.FRONT);gl.drawElements(gl.TRIANGLES,g.c,gl.UNSIGNED_SHORT,0);});});}
window.redraw=draw;addEventListener('resize',draw);load();
})();
