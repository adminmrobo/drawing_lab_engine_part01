"""강의 저장소에 넣을 인형 그림과 자료(build/dolls.json)를 만든다. python3 article.py <18|19>"""
import sys,json,io,base64,os
from playwright.sync_api import sync_playwright
from PIL import Image
W=[('haru','하루'),('moa','모아'),('sia','시아'),('teacher','작화선생'),('x1','X1'),('x2','X2'),('x3','X3')]
# 파일: (자세, 옆 회전, 위아래, 거리, 범위, 보기, 볼 것, 해 볼 것)
D={'18':{
'01_contrapposto.html':('guard',20,0,3,'full',0,'겨눔 자세에서 골반선과 어깨선이 서로 반대로 기운 모습입니다.','보기를 구조로 바꾸면 골반과 가슴 덩어리의 기울기가 더 잘 보입니다.'),
'02_s_curve.html':('sdodge',0,0,3,'full',2,'옆으로 피하는 몸을 검게 칠했습니다. 머리에서 발끝까지 휜 흐름을 따라가 보세요.','옆 회전을 90도로 돌려 보세요. 같은 자세인데도 휜 흐름이 잘 안 보입니다.'),
'03_joints.html':('kick',15,0,3,'full',1,'높은 옆차기를 덩어리로 나눈 모습입니다. 다리만 올라간 것이 아니라 골반도 함께 기울었습니다.','동작에서 옆차기를 골라 다리를 접었다가 펴는 순서를 보세요.'),
'04_overpers.html':('palmcam',30,4,.65,'waist',0,'카메라를 가까이 두고 본 손바닥입니다. 앞으로 내민 손이 뒤로 뻗은 손보다 훨씬 크게 보입니다.','카메라 거리를 3까지 늘려 보세요. 두 손의 크기 차이가 줄어듭니다.'),
'05_silhouette.html':('triangle',0,0,3,'full',2,'검게 칠한 일곱 명입니다. 팔이 몸 밖으로 나와 자세가 읽히고, 머리 모양과 옷으로 누구인지도 구별됩니다.','자세를 팔짱으로 바꾸고 윤곽을 다시 보세요. 팔이 몸에 묻힙니다.'),
'06_balance.html':('low',0,0,3,'full',0,'낮게 버틴 자세입니다. 몸의 중심이 두 발 사이에 놓입니다.','자세를 한 발로 돌기로 바꾸고, 중심이 어느 발 위에 오는지 견주어 보세요.'),
'07_hair_cloth.html':('dash',30,0,3,'full',0,'앞으로 뛰어나가는 몸입니다. 긴 머리는 몸이 가는 반대쪽으로 흐릅니다.','하루를 열고 옷 조작판에서 묶은 머리로 바꾸어, 흐름이 어떻게 달라지는지 보세요.'),
'08_emotion.html':('sad',80,0,3,'full',2,'얼굴을 지우고 옆에서 본 윤곽만 남긴 슬픔입니다. 숙인 고개와 둥근 등이 먼저 읽힙니다.','보기를 옷으로 되돌리고 표정을 기쁨으로 바꿔 보세요. 얼굴과 몸이 다른 말을 합니다.'),
'09_action.html':('mid',45,0,3,'full',0,'주먹을 지르는 도중입니다. 팔꿈치가 아직 조금 굽어 있습니다.','자세를 당기기, 지르는 도중, 다 뻗은 주먹으로 차례로 바꿔 보세요.'),
'10_special.html':('charge',20,0,3,'full',0,'필살기를 쓰기 직전에 힘을 모은 자세입니다.','동작에서 필살기의 세 순간을 골라 직전, 한가운데, 직후를 이어서 보세요.'),
'11_magic.html':('cast',25,0,3,'full',0,'마법을 쏘는 손의 자리입니다. 빛과 효과는 인형에 없으니, 빛이 나올 손의 위치만 보세요.','인형 그림을 저장하고 손끝에 빛을 그려 넣어 보세요.')},
'19':{
'01_distance.html':('guard',60,0,3,'full',2,'몸을 비스듬히 돌린 겨눔입니다. 어깨와 가슴이 옆으로 돌아가 상대에게 보이는 넓이가 줄어듭니다.','옆 회전을 0도로 돌려 정면의 넓이와 견주어 보세요.'),
'02_attack_line.html':('straight',30,0,3,'full',0,'곧게 뻗은 주먹입니다. 바닥을 디딘 뒷발에서 주먹까지 이어지는 길을 눈으로 따라가 보세요.','동작에서 옆차기를 골라 다리가 올라갈 때 윗몸이 어느 쪽으로 기우는지 보세요.'),
'03_moment.html':('wind',45,0,3,'full',0,'주먹을 뒤로 당겨 힘을 모은 순간입니다.','동작에서 정권 지르기를 재생하다가 마음에 드는 순간에 멈춰 보세요.'),
'04_reaction.html':('hit',60,0,3,'full',0,'맞고 무너지는 몸입니다. 혼자 선 인형이라 때린 사람은 없습니다. 어디를 맞았을지 짐작해 보세요.','동작에서 맞고 무너지기를 골라 몸이 접히는 차례를 보세요.'),
'06_weapon.html':('hammer',30,5,3,'full',0,'망치를 휘두르는 자세입니다. 무거운 쪽의 반대로 허리가 움직입니다.','보기를 구조로 바꾸어 골반과 가슴이 향한 방향을 견주어 보세요.'),
'08_background.html':('straight',30,-28,1.4,'full',0,'카메라를 낮추어 올려다본 주먹입니다. 먼지와 바닥의 금은 인형에 없습니다.','위아래를 0도로 되돌려 같은 자세가 얼마나 작아 보이는지 견주어 보세요.')}}
D['18'].update({'part2/'+k:v for k,v in {
'01_camera.html':('triangle',20,-28,1.4,'full',0,'앞에서 배운 삼각형 자세를 낮은 카메라로 올려다본 모습입니다.','위아래를 40도로 올려 내려다보세요. 같은 자세인데 몸이 짧아집니다.'),
'02_shape.html':('ypose',0,0,3,'full',2,'위가 넓은 Y자입니다. 발이 모여 있어 흔들리는 느낌이 납니다.','자세를 삼각형으로 서기로 바꾸어 아래가 넓은 모양과 견주어 보세요.'),
'03_divide.html':('lunge',60,0,3,'full',0,'달려드는 몸은 머리에서 뒷발까지 비스듬한 선 하나로 놓입니다.','인형 그림을 저장해 화면의 대각선에 맞춰 놓고, 몸이 향한 앞쪽을 비워 보세요.'),
'05_depth.html':('crossed',15,0,2,'waist',0,'허리에서 자른 화면입니다. 관절을 피해 잘라 몸이 화면 밖으로 이어져 보입니다.','담는 범위를 온몸, 허리 위, 가슴 위로 바꾸며 잘리는 곳을 보세요.'),
'06_framing.html':('joy',10,0,1.6,'bust',0,'두 팔을 들고 기뻐하는 모습을 가슴 위에서 담았습니다. 동작은 줄고 표정이 남습니다.','담는 범위를 온몸으로 바꾸면 이번에는 동작이 먼저 보입니다.'),
'08_breakdown.html':('wand',25,0,3,'full',0,'한 자세에 인물과 옷만 바꾼 일곱 장입니다. 화풍은 모두 같습니다.','문장의 색을 하나씩 눌러 보세요. 옷, 자세, 표정, 카메라가 어느 말로 적히는지 보입니다.')}.items()})
n=sys.argv[1];R=f'/home/claude/drawing_lab_{n}';os.makedirs(R+'/assets/dolls',exist_ok=True);O={};U='https://adminmrobo.github.io/drawing_lab_engine_part01/'
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"]);g=b.new_page(viewport={'width':1280,'height':900});g.on('pageerror',lambda e:print('ERR',e));g.goto('http://localhost:8150/index.html');g.wait_for_timeout(1800)
    for w,k in W:
        if w!='haru':g.evaluate("w=>VIEW.setWho(w)",w);g.wait_for_timeout(3500)
        for f,(po,y,pt,d,sh,m,see,tr) in D[n].items():
            h,u=g.evaluate("""([p,y,pt,d,sh,m])=>{const V=VIEW,q=s=>document.querySelector(s);{const L=[...document.querySelectorAll('#preset button')];(['dash','lunge'].includes(p)&&V.who[0]!=='x'&&L.find(b=>b.textContent.includes('운동'))||L[0]).click()};q('#poses [data-v='+p+']').click();q('#cmp [data-v=solo]').click();V.own=false;V.ex=null;V.pw=100;V.sc=null;V.linked=false;V.fr=null;V.ar=0;V.one=true;V.mode=m;V.tab='pose';V.cam={yaw:y,pitch:pt,dist:d,roll:0,shot:sh};SHOW();const h=V.hash();V.floor=false;V.size=sh==='full'?[600,800]:[600,600];redraw();const u=document.getElementById('gl').toDataURL();V.size=null;V.floor=true;return [h,u]}""",[po,y,pt,d,sh,m])
            im=Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))).convert('RGB');im=im.resize((270,360) if sh=='full' else (270,270),Image.LANCZOS);s=f"{f.replace('part2/','p2_')[:-5]}_{w}.webp";im.save(f'{R}/assets/dolls/{s}',quality=80,method=6)
            e=O.setdefault(f,{'see':see,'try':tr,'d':[]});e['d'].append({'n':k,'f':s,'u':U+h,'w':im.width,'h':im.height})
json.dump(O,open(f'{R}/build/dolls.json','w'),ensure_ascii=False,indent=1);print(n,len(O),sum(os.path.getsize(f'{R}/assets/dolls/'+x) for x in os.listdir(R+'/assets/dolls'))//1024,'KB')
c=[(f,x) for f in O for x in O[f]['d']];S=Image.new('RGB',(7*150,200*len(O)),'white')
for i,(f,x) in enumerate(c):
    im=Image.open(f"{R}/assets/dolls/{x['f']}");im.thumbnail((150,196));S.paste(im,(i%7*150,i//7*200))
S.save(f'/tmp/a{n}.png')
