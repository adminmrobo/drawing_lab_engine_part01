"""머리 다발만 다시 만들어 넣는다. 하루는 받침과 바보털을, 모아·시아·작화선생은 두피를 덮는 부분만 옛 인형 것을 쓴다.
python3 build/rehair.py <옛 방식 <이름>_doll.js>   (옛 방식 파일: git show 88b7b91:<이름>_doll.js)
모아·시아·작화선생은 지금 인형의 다른 부분을 그대로 두고 머리만 바꾼다."""
import sys,os,numpy as np;sys.path.insert(0,os.path.dirname(__file__))
import repack,hair2
who,meta,G=repack.read(sys.argv[1])
for k,long in(('hairL',True),('hairS',False)):
    if k not in G:continue
    P,N,I=G[k];w=N[:,3];r=(w>2)&(w<124);b=~r;m=np.cumsum(b)-1;J=m[I[b[I].all(1)]];P0,N0=P[b],N[b]
    if who=='haru':v,n,f,q=hair2.build(long)
    else:P0,N0,J=hair2.scalp(P0,N0,J);v,n,f,q=hair2.build_front(who)
    p=(v*150).round().astype(np.int16);nn=np.c_[(n*127).round(),(q*127).round()].astype(np.int8)
    G[k]=(np.vstack([P0,p]),np.vstack([N0,nn]),np.vstack([J,f+len(P0)]).astype(np.int32));print(k,len(P),'→',len(G[k][0]))
L=[k for k in G if k in repack.LATE];h={k:g for k,g in G.items() if k not in L}
print(repack.one(who+'_doll.js',who,{**meta,'p':L},h)//1024,repack.one('parts/haru_hairS.js',who+'/hairS',{},{'hairS':G['hairS']})//1024 if who=='haru' else '','KB')
