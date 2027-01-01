"""하루의 머리 다발만 다시 만들어 넣는다. 받침과 바보털은 옛 인형 것을 그대로 쓴다.
python3 build/rehair.py <옛 방식 haru_doll.js>   (옛 방식 파일: git show 88b7b91:haru_doll.js)"""
import sys,os,numpy as np;sys.path.insert(0,os.path.dirname(__file__))
import repack,hair2
who,meta,G=repack.read(sys.argv[1])
for k,long in(('hairL',True),('hairS',False)):
    P,N,I=G[k];w=N[:,3];r=(w>2)&(w<124);b=~r;m=np.cumsum(b)-1;J=m[I[b[I].all(1)]]
    v,n,f,q=hair2.build(long);p=(v*150).round().astype(np.int16);nn=np.c_[(n*127).round(),(q*127).round()].astype(np.int8)
    G[k]=(np.vstack([P[b],p]),np.vstack([N[b],nn]),np.vstack([J,f+b.sum()]).astype(np.int32));print(k,len(P),'→',len(G[k][0]))
if len(sys.argv)>2:G={k:G[k] for k in('hairL','hairS')}   # 시험용
L=[k for k in G if k in repack.LATE];h={k:g for k,g in G.items() if k not in L}
if len(sys.argv)>2:np.savez('/tmp/h.npz',**{k+s:a for k,g in G.items() for s,a in zip('pni',g)})
else:print(repack.one('haru_doll.js',who,{**meta,'p':L},h)//1024,repack.one('parts/haru_hairS.js',who+'/hairS',{},{'hairS':G['hairS']})//1024,'KB')
