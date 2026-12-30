"""인형과 옷을 한 파일로 묶는다(앞 값과의 차이로 적고 압축)."""
import numpy as np,base64,json,zlib,os
Z=np.load('haru_all.npz');head={};out=b''
for k in ['body','head','hand','fist','open','foot','hairL','hairS','tee','shorts','hoodie','blouse','skirt','dress','sport','jeans','jogger','labcoat','coat','scarf','sneaker','boots']:
    v,n,t=Z[k+'_v'],Z[k+'_n'],Z[k+'_t'];w=Z['w_'+k] if 'w_'+k in Z else np.zeros(len(v));assert len(v)<65536,k
    p=(v*150).round().astype(np.int64);dp=np.diff(p,axis=0,prepend=0);T=t.astype(np.int64);o=T.reshape(-1);di=np.diff(o,prepend=0)
    b=dp.T.astype('<i2').tobytes()+np.c_[(n*127).round(),(w*127).round()].T.astype('i1').tobytes();b+=b'\0'*(len(b)%2)+di.astype('<i2').tobytes();head[k]=[len(out),len(v),len(o)];out+=b+b'\0'*(-len(b)%4)
z=zlib.compress(out,9);open('haru_doll.js','w').write('window.DOLL='+json.dumps({'h':head,'z':base64.b64encode(z).decode()})+';');print(len(out)//1024,'→',os.path.getsize('haru_doll.js')//1024,'KB')
