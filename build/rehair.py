"""묶어 둔 인형 파일에서 앞머리만 다발(띠)로 바꾼다: 기존 머리카락 덩어리에서 얼굴 앞쪽을 머리 안으로 밀어 넣고 hair2.front_locks의 다발을 붙인다.
python3 build/rehair.py moa sia   (처음 한 번은 원본을 build/orig_<이름>_hair.npz로 보관해 여러 번 다시 돌릴 수 있게 한다)"""
import numpy as np,os,sys
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE);import rehead,hair2
for who in sys.argv[1:]:
    M=rehead.load(who);f=os.path.join(HERE,'orig_%s_hair.npz'%who)
    if not os.path.exists(f):np.savez_compressed(f,p=M['hairL'][0],nw=M['hairL'][1],t=M['hairL'][2])
    D=np.load(f);p,nw,t=D['p'].astype(float)/150,D['nw'].copy(),D['t'].reshape(-1,3)
    sst=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
    k=sst(2.2,4.2,p[:,2])*sst(153.5,151.,p[:,1])*sst(134.,137.,p[:,1])*sst(8.4,7.2,np.abs(p[:,0]))   # 얼굴 앞의 옛 앞머리는 떼지 않고 머리 안쪽으로 밀어 넣어 가린다(면을 떼면 안쪽 면이 비친다)
    p=hair2.HC+(p-hair2.HC)*(1-.24*k)[:,None];p=(p*150).round().astype(np.int64)
    nw[:,3]=0   # 기존 덩어리에는 다발용 음영이 걸리지 않게 한다
    v,n,ft,w=hair2.build_front(who);o=len(p);p=np.vstack([p,(v*150).round().astype(np.int64)]);nw=np.vstack([nw,np.c_[(n*127).round(),(w*127).round()].astype(np.int64)]);t=np.vstack([t,ft+o])
    M['hairL']=(p,nw,t.reshape(-1));print(who,'머리카락 정점',len(p));rehead.save(who,M)
