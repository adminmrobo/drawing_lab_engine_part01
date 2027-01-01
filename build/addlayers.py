"""겹 나누기 그림(GPT, 2027-01-01)을 넣는다: 장면 그림 + 투명 배경 겹 + 상반신. python3 addlayers.py <out 폴더> <파츠 폴더> <옆모습 폴더>"""
import sys,json,os
import numpy as np
from PIL import Image
O,P,S=sys.argv[1:4];K=json.load(open('links.json'));CUT={'haru':538,'moa':535,'sia':528,'teacher':525}
RP,U='1부 겹 나누기 그림','drawing_lab_engine_part01/index.html#layers'
W={'front':('눈높이 · 정면','인형을 밑그림으로 주고 GPT가 완성한 그림입니다. 겹쳐 보면 같은 자리에 섭니다.'),'q30':('눈높이 · 비스듬한 앞','인형을 30도 돌린 밑그림으로 그렸습니다. 아래에서 머리카락과 옷을 겹마다 떼어 볼 수 있습니다.'),'side':('눈높이 · 옆','이 그림으로 인형의 앞뒤 두께를 재어 맞췄습니다.')}
FR=json.load(open('layers_fr.json')) if os.path.exists('layers_fr.json') else {}
for w in CUT:
    K['S'][w]=[s for s in K['S'][w] if s['id'][:2]!='L_'];N=[]
    for a,(v,yaw,pose) in {'front':('v00',0,'quiet'),'q30':('v30',-30,'quiet'),'side':('',90,'stand')}.items():
        if v:m=Image.open(f'{O}/{v}_{w}_L3_all.png').convert('RGB')
        else:
            q=Image.open(f'{S}/side_{w}.png').convert('RGB').crop((0,0,CUT[w],1536));m=Image.new('RGB',(1024,1536),'white');m.paste(q,((1024-CUT[w])//2,0));z=np.asarray(m).copy();r=np.where((z.min(2)<200).sum(1)>.9*CUT[w])[0]
            if len(r):z[r.min()-1:]=255   # 바닥선 지우기
            m=Image.fromarray(z)
        m.thumbnail((760,600));m.save(f'../scenes/{w}/L_{a}.webp',quality=80,method=6)
        N.append(dict(id='L_'+a,pose=pose,cam=[yaw,0,2.6,0],rep=RP,url=U,shot=W[a][0],why=W[a][1],eng='g',ar=.6667,fr=FR.get(w+a,[1,0,0]),shot0='full'))
    K['S'][w]=N+K['S'][w]
json.dump(K,open('links.json','w'),ensure_ascii=False);open('../links.js','w').write('window.LINK='+json.dumps(K,ensure_ascii=False,separators=(',',':'))+';')
B=(270,80,754,1420);n=0
for w in('haru','moa','sia','teacher'):
    B=(268,66,756,1417) if w=='haru' else (270,80,754,1420)   # 하루는 정수리의 더듬이 머리까지
    for v in('v00','v30'):
        D=f'{P}/{v}_{w}/'
        for k in sorted(os.listdir(D)):
            if k[0].isdigit():
                m=Image.open(D+k).crop(B);m.thumbnail((400,1108),Image.LANCZOS);f=f'../layers/{w}_{v}_{k[0]}.webp';m.save(f,quality=84,method=6);n+=os.path.getsize(f)
        for k in('bust','bust_chibi'):
            m=Image.open(f'{O}/{v}_{w}_{k}.png').convert('RGB');m.thumbnail((480,480),Image.LANCZOS);f=f'../layers/{w}_{v}_{k}.webp';m.save(f,quality=82,method=6);n+=os.path.getsize(f)
print(n//1024,'KB')
