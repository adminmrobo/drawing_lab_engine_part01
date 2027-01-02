"""총집편: 각 편의 원리를 일곱 캐릭터 인형으로 보여 주는 그림과, 그 화면을 여는 주소를 만든다"""
from playwright.sync_api import sync_playwright
from PIL import Image
import io,base64,json,os,html,re,sys
A='adminmrobo-structure_first_drawing_lab';W=['haru','moa','sia','teacher','x1','x2','x3']
# 주소, 표시, 제목, 배우는 것, 인형으로 볼 것, 상태(자세, 옆, 위아래, 거리, 범위, 보기 방식, 표정, 세기)
G=[('구조와 옷',[
 (A,'기초','구조 먼저','그림을 구조, 빛, 주름 순서로 나누어 잡습니다.','몸을 덩어리로 나눈 구조 보기',('stand',30,0,3,'full',1)),
 ('structure_first_drawing_lab_01','1편','옷장 편','천이 어디에 걸리고 얼마나 남는지로 주름을 설명합니다.','옷이 몸에 닿는 곳(붉은색)과 뜨는 곳',('wave',20,0,3,'full',3)),
 ('drawing_lab_11','11편','캐릭터 디자인 편','주문서, 실루엣, 색, 2면도 순서로 캐릭터를 설계합니다.','윤곽만 남겨도 누구인지 알아볼 수 있는지',('wave',0,0,3,'full',2)),
 ('drawing_lab_14','14편','몸 부품 편','손, 발, 팔다리를 부품으로 나누어 만듭니다.','앉은 몸을 부품별로 나눈 모습',('crouch',35,5,3,'full',1))]),
('얼굴과 표정',[
 ('drawing_lab_03','3편','얼굴 편','원과 기준선에서 정면과 옆얼굴을 세웁니다.','비스듬한 얼굴과 눈높이',('stand',45,0,1.2,'face',0,'E13')),
 ('drawing_lab_04','4편','디테일 편','눈은 육각형, 머리카락은 덩어리에서 시작합니다.','가까이서 본 눈과 앞머리',('stand',10,0,1.2,'face',0,'E19')),
 ('drawing_lab_10','10편','얼굴 기본편','눈과 손의 관점과 숫자의 관점으로 얼굴을 풉니다.','내려다본 얼굴에서 턱과 이마의 비율',('stand',-35,28,1.2,'face',0,'E13')),
 ('drawing_lab_06','6편','표정 편','눈썹, 눈, 입, 기호를 섞어 표정을 만듭니다.','생각하는 표정의 눈썹 높이 차이',('stand',0,0,1.2,'face',0,'E09')),
 ('drawing_lab_13','13편','장면·풍부한 표정 편','연애, 음식, 휴식 같은 장면에 맞는 표정과 섞인 감정을 그립니다.','볼을 붉히며 당황한 얼굴',('stand',0,0,1.2,'face',0,'E15')),
 ('drawing_lab_08','8편','감정 세기 편','기본 감정 여섯을 약, 중, 강으로 그립니다.','분노를 130%로 키운 얼굴',('stand',0,0,1.2,'face',0,'E03',130)),
 ('drawing_lab_17','17편','감정 지도 편','여섯 계열 26가지 표정을 지도 위에 놓습니다.','두려움의 눈과 입',('stand',0,0,1.2,'face',0,'E05')),
 ('drawing_lab_02','2편','머리카락 편','머리 모양의 뼈대, 다발, 윤기, 움직임을 봅니다.','달릴 때 늦게 따라오는 머리',('dash',30,0,3,'full',0)),
 ('drawing_lab_09','9편','헤어 캐스팅 편','머리 모양을 다섯 축의 좌표로 적어 배역을 정합니다.','뒤에서 본 머리의 길이와 윤곽',('stand',155,0,1.4,'bust',0))]),
('자세와 움직임',[
 ('drawing_lab_01','그리기 1편','기분 편','얼굴이 안 보여도 몸에서 먼저 기분이 읽힙니다.','풀이 죽은 몸',('sad',25,0,3,'full',0)),
 ('drawing_lab_12','12편','인체 교실','얼굴, 비율, 손, 몸짓을 작화선생에게 배웁니다.','앞에서 본 몸의 비율',('stand',0,0,3,'full',1)),
 ('drawing_lab_18','18편','포즈와 구도','포즈로 몸을, 카메라와 구도로 화면을 배웁니다.','한 다리로 버티는 옆차기의 무게중심',('kick',15,0,3,'full',0)),
 ('drawing_lab_19','19편','격투·전투 편','거리와 힘의 길이 맞아야 때리는 그림이 됩니다.','바닥에서 주먹까지 이어지는 올려치기',('uppercut',60,-5,2.6,'full',0)),
 ('fruitfly-lab-pose-female-member','라이브러리','포즈 라이브러리','자세마다 그림과 문장을 골라 복사합니다.','걷는 자세',('walk',35,0,3,'full',0))]),
('카메라와 그림 AI',[
 ('drawing_lab_05','5편','콘티 편','이야기를 여덟 컷으로 나누고 컷을 잇습니다.','돌아보는 허리 위 컷',('lookback',150,0,2,'waist',0)),
 ('drawing_lab_15','15편','카메라 앵글 편','인물은 그대로 두고 카메라 세 숫자만 바꿉니다.','가까이에서 올려다본 모습',('triangle',20,-28,1.4,'full',0)),
 ('drawing_lab_07','7편','비지도학습 편','비지도학습의 원리로 캐릭터를 만듭니다.','기본 얼굴에서 기쁨 쪽으로 절반만 옮긴 표정',('stand',0,0,1.2,'face',0,'E01',50)),
 ('drawing_lab_16','16편','실사에 가까운 애니 특강','셀 애니와 실사풍 애니의 빛, 윤곽, 질감을 비교합니다.','화풍만 바꿔 그려 볼 밑그림(인형은 셀 애니풍만 보여 줍니다)',('leanwall',25,0,3,'full',0)),
 ('drawing_lab_prompt_design_00','프롬프트 0','프롬프트 설계 연구실','그림 한 장을 일곱 갈래로 읽고 문장으로 조립합니다.','인물, 옷, 자세, 표정, 카메라를 나누어 적을 장면',('hammer',30,5,3,'full',0)),
 ('fruitfly-lab-expressions','라이브러리','표정 라이브러리','캐릭터의 표정 24가지를 모았습니다.','윙크',('stand',0,0,1.2,'face',0,'E10'))])]
def shoot():
    os.makedirs('collect',exist_ok=True);H={};T=[]
    with sync_playwright() as p:
        b=p.chromium.launch(args=["--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"]);g=b.new_page(viewport={'width':1280,'height':900});g.on('pageerror',lambda e:print('ERR',e));g.goto('http://localhost:8150/index.html');g.wait_for_timeout(1800);NM=g.evaluate("Object.keys(CASTS).map(k=>[k,CASTS[k].n])")
        for w in ([x for x in W if x in sys.argv] or W):   # 이름을 주면 그 인물만 다시 찍는다
            if w!='haru':g.evaluate("w=>VIEW.setWho(w)",w);g.wait_for_timeout(3500)
            for _,L in G:
                for a in L:
                    s=a[5];s=s+(None,100)[len(s)-6:] if len(s)<8 else s
                    r=g.evaluate("""async([p,y,pt,d,sh,m,ex,pw])=>{const V=VIEW,q=s=>document.querySelector(s);V.own=false;document.querySelectorAll('#preset button')[m===3&&V.who[0]==='x'?2:0].click();q('#poses [data-v='+p+']').click();q('#cmp [data-v=solo]').click();
                     if(ex){const x=FACES[V.who].filter(f=>f.id===ex)[0];V.own=true;V.ex=ex;V.pw=pw;V.face=V.mixf(x.v,pw/100)}else{V.own=false;V.ex=null;V.pw=100}V.sc=null;V.linked=false;V.fr=null;V.ar=0;V.one=true;V.mode=m;V.tab=ex?'face':m===3?'wear':'pose';V.cam={yaw:y,pitch:pt,dist:d,roll:0,shot:sh};SHOW();const h=V.hash();V.floor=false;V.size=sh==='full'?[480,720]:[600,600];redraw();await V.ready();redraw();const u=document.getElementById('gl').toDataURL();V.size=null;V.floor=true;return [h,u]}""",list(s))
                    im=Image.open(io.BytesIO(base64.b64decode(r[1].split(',')[1]))).convert('RGB').resize((200,300) if s[4]=='full' else (240,240),Image.LANCZOS);f=f"collect/{a[0].replace('adminmrobo-','')}_{w}.webp";im.save(f,quality=78,method=6);H[a[0],w]=(r[0],f,im.size)
    D=dict(json.load(open('collect/data.json'))) if os.path.exists('collect/data.json') else {};D.update({v[1]:v for v in H.values()});json.dump([[k,v] for k,v in D.items()],open('collect/data.json','w'))
E_=html.escape
# 2D 화면에서 새로 쓰는 말. 차례: 한국어, en, zh, ja, uz, ru, vi
V2=[x.split('|') for x in """그림 강의 %d편을 2D 그림과 3D 인형으로|%d drawing lessons in 2D pictures and 3D dolls|用 2D 图和 3D 人偶看 %d 篇绘画课程|絵の講義%d編を2Dの絵と3Dの人形で|%d ta rasm darsi: 2D rasmlar va 3D qoʻgʻirchoqlar|%d уроков рисования: 2D-рисунки и 3D-куклы|%d bài học vẽ qua tranh 2D và búp bê 3D
보기 방식|View|查看方式|表示方法|Koʻrinish|Вид|Cách xem
2D 그림|2D pictures|2D 图|2Dの絵|2D rasmlar|2D-рисунки|Tranh 2D
3D 인형|3D dolls|3D 人偶|3Dの人形|3D qoʻgʻirchoqlar|3D-куклы|Búp bê 3D
구조도 겹쳐 보기|Show structure lines|叠加结构图|構造図を重ねる|Tuzilma chiziqlarini koʻrsatish|Показать линии структуры|Chồng sơ đồ cấu trúc
「구조 먼저 그리기 연구실」 강의와 자료 %d편을 한자리에 모았습니다. 편마다 그 편의 실제 그림에 구조도를 겹친 2D 그림과, 같은 원리를 보여 주는 3D 인형이 있습니다.|This page gathers %d lessons and resources from the Structure-First Drawing Lab. Each one has 2D pictures from that lesson with structure lines drawn on top, and 3D dolls that show the same principle.|这里汇集了“先结构后绘画研究室”的 %d 篇课程和资料。每篇都有叠加了结构图的 2D 实际画作，以及展示同一原理的 3D 人偶。|「構造から描く研究室」の講義と資料%d編を一か所に集めました。各編に、その編の実際の絵へ構造図を重ねた2Dの絵と、同じ原理を見せる3Dの人形があります。|Bu sahifada “Avval tuzilma” rasm laboratoriyasining %d ta darsi va materiali jamlangan. Har birida shu darsning ustiga tuzilma chiziqlari chizilgan 2D rasmlari va oʻsha tamoyilni koʻrsatuvchi 3D qoʻgʻirchoqlar bor.|Здесь собраны %d уроков и материалов лаборатории «Сначала структура». В каждом есть 2D-рисунки из самого урока с наложенными линиями структуры и 3D-куклы, показывающие тот же принцип.|Trang này tập hợp %d bài học và tài liệu của Phòng vẽ “Cấu trúc trước”. Mỗi bài có tranh 2D của chính bài đó với sơ đồ cấu trúc chồng lên, và búp bê 3D thể hiện cùng nguyên lý.
완성된 그림에 구조선을 겹쳐 보면, 그림을 그릴 때 무엇부터 잡았는지가 보입니다.|With structure lines on a finished picture, you can see what was set up first.|在完成的画上叠加结构线，就能看出作画时先定下了什么。|完成した絵に構造線を重ねると、何から決めて描いたのかが見えます。|Tayyor rasm ustiga tuzilma chiziqlari qoʻyilsa, chizishda avval nima belgilangani koʻrinadi.|Если наложить линии структуры на готовый рисунок, видно, с чего его начинали строить.|Khi chồng đường cấu trúc lên tranh hoàn chỉnh, bạn sẽ thấy người vẽ đã dựng phần nào trước.
2D 그림을 누르면 크게 열리고, 구조도를 끄고 켤 수 있습니다. 3D 인형을 누르면 그 장면이 열려 자세와 카메라를 바꿔 볼 수 있습니다.|Click a 2D picture to enlarge it and turn the structure lines on or off. Click a 3D doll to open that scene and change the pose and camera.|点击 2D 图可放大，并可开关结构图。点击 3D 人偶会打开该场景，可以改变姿势和镜头。|2Dの絵を押すと大きく開き、構造図を表示したり消したりできます。3Dの人形を押すとその場面が開き、ポーズとカメラを変えられます。|2D rasmni bossangiz, kattalashadi va tuzilma chiziqlarini yoqib-oʻchirish mumkin. 3D qoʻgʻirchoqni bossangiz, oʻsha sahna ochiladi, holat va kamerani oʻzgartirish mumkin.|Нажмите на 2D-рисунок, чтобы увеличить его и включить или выключить линии структуры. Нажмите на 3D-куклу, чтобы открыть сцену и изменить позу и камеру.|Nhấn vào tranh 2D để phóng to và bật tắt sơ đồ cấu trúc. Nhấn vào búp bê 3D để mở cảnh đó và đổi tư thế, góc máy.
크게 보기|Enlarge|放大查看|大きく見る|Kattalashtirish|Увеличить|Phóng to
이 그림이 나온 곳|Where this picture comes from|此图出处|この絵の出どころ|Bu rasm manbasi|Откуда этот рисунок|Nguồn của tranh này
닫기|Close|关闭|閉じる|Yopish|Закрыть|Đóng
이전|Previous|上一张|前へ|Oldingi|Назад|Trước
다음|Next|下一张|次へ|Keyingi|Далее|Tiếp
로컬 생성|Made locally|本地生成|ローカル生成|Lokal yaratilgan|Создано локально|Tạo trên máy riêng
2D 그림은 각 편에 실린 그림이고, 구조선은 그림을 보고 짚거나 관절 위치를 재서 그렸습니다. ‘로컬 생성’은 Qwen-Image로 직접 만든 그림입니다.|The 2D pictures come from each lesson. The structure lines were placed by eye or from measured joint positions. “Made locally” marks pictures generated on our own computer with Qwen-Image.|2D 图均取自各篇课程，结构线是看图标出或按测得的关节位置绘制的。“本地生成”表示用 Qwen-Image 在自己的电脑上生成的图。|2Dの絵は各編に載っている絵で、構造線は絵を見て取るか、関節の位置を測って描きました。「ローカル生成」はQwen-Imageで自分のパソコンで作った絵です。|2D rasmlar har bir darsdan olingan, tuzilma chiziqlari rasmga qarab yoki oʻlchangan boʻgʻim nuqtalari boʻyicha chizilgan. “Lokal yaratilgan” — oʻz kompyuterimizda Qwen-Image bilan yaratilgan rasm.|2D-рисунки взяты из самих уроков, линии структуры проведены на глаз или по измеренным положениям суставов. «Создано локально» — рисунки, сделанные на своём компьютере с помощью Qwen-Image.|Tranh 2D lấy từ từng bài học, đường cấu trúc được đặt bằng mắt hoặc theo vị trí khớp đã đo. “Tạo trên máy riêng” là tranh tạo bằng Qwen-Image trên máy của chúng tôi.""".split('\n')]
LL=['ko','en','zh','ja','uz','ru','vi'];assert all(len(x)==7 for x in V2);V2={x[0]:dict(zip(LL,x)) for x in V2}
WHAT,WHY,HOW,NOTE=list(V2)[5],list(V2)[6],list(V2)[7],list(V2)[-1]
JS="""(function(){var B=document.body,D=document.getElementById('big'),P=[].slice.call(document.querySelectorAll('.pic')),n=0,I=D.querySelectorAll('img');
function view(v,save){B.classList.toggle('is3',v==='3d');document.querySelectorAll('.bar [data-v]').forEach(function(b){b.setAttribute('aria-pressed',b.dataset.v===v)});if(save)history.replaceState(null,'',v==='3d'?'#3d':location.pathname+location.search)}
function open(i){n=(i+P.length)%P.length;var b=P[n],m=b.querySelectorAll('img');I[0].src=m[0].src;I[0].alt=m[0].alt;I[1].src=m[1].src;D.style.setProperty('--r',m[0].getAttribute('width')/m[0].getAttribute('height'));D.querySelector('.cap').innerHTML=b.querySelector('.cap').innerHTML;D.querySelector('.go').href=b.dataset.go;if(!D.open)D.showModal()}
document.querySelectorAll('.bar [data-v]').forEach(function(b){b.onclick=function(){view(b.dataset.v,1)}});P.forEach(function(b,i){b.onclick=function(){open(i)}});
D.querySelectorAll('[data-m]').forEach(function(b){b.onclick=function(){+b.dataset.m?open(n+ +b.dataset.m):D.close()}});D.onclick=function(e){if(e.target===D)D.close()};D.onkeydown=function(e){if(e.key==='ArrowLeft')open(n-1);if(e.key==='ArrowRight')open(n+1)};
var C=document.querySelectorAll('.lines input');C.forEach(function(c){c.checked=true;c.onchange=function(){C.forEach(function(x){x.checked=c.checked});B.classList.toggle('nost',!c.checked)}});
function h(){view(location.hash==='#3d'?'3d':'2d')}window.addEventListener('hashchange',h);h()})()"""
CSS2="""button{font:inherit;color:inherit;cursor:pointer}.bar{position:sticky;top:0;z-index:2;display:flex;flex-wrap:wrap;align-items:center;gap:8px;background:#fff;padding:10px 0;border-bottom:1px solid var(--line)}.bar button,.ctl button{min-height:44px;padding:4px 18px;border:1px solid var(--ac);border-radius:7px;background:#fff;color:var(--ac);font-weight:700;font-size:16px}.bar button[aria-pressed=true]{background:var(--ac);color:#fff}.lines{display:inline-flex;align-items:center;gap:7px;min-height:44px;padding:0 8px;font-size:16px;cursor:pointer}.lines input{width:20px;height:20px;accent-color:var(--ac)}.is3 .bar .lines{display:none}
.pics{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px}.pics.wide{grid-template-columns:repeat(2,minmax(0,1fr))}.pic{display:flex;flex-direction:column;padding:0;border:0;background:none;text-align:left}.fr{position:relative;display:block;overflow:hidden;border:1px solid var(--line);border-radius:8px;background:#fff}.fr img{display:block;width:100%;height:auto;opacity:.72}.fr img.st{position:absolute;inset:0;height:100%;opacity:1}.nost .fr img{opacity:1}.nost .fr img.st{display:none}.fr i{position:absolute;left:6px;bottom:6px;padding:1px 7px;border-radius:5px;background:#fff;color:var(--ink);font:600 12.5px/1.6 inherit;font-style:normal;border:1px solid var(--line)}.pic:hover .fr,.pic:focus-visible .fr{border-color:var(--ac);box-shadow:0 0 0 2px var(--ac)}.pic:focus-visible{outline:0}.pic .cap{margin-top:6px;font-size:14.5px;line-height:1.45;color:var(--sub)}.cap b{color:var(--ink)}
body:not(.is3) .v3,.is3 .pics{display:none}dialog{border:0;border-radius:12px;padding:16px;max-width:96vw;max-height:96vh;color:inherit}dialog::backdrop{background:rgba(20,24,45,.6)}dialog .fr{width:min(90vw,calc((96vh - 190px)*var(--r)));margin:0 auto}dialog .cap{text-align:center;margin:8px 0}.ctl{display:flex;flex-wrap:wrap;justify-content:center;align-items:center;gap:8px}.ctl .go{margin:0}
@media(max-width:560px){.pics{grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}.pics.wide{grid-template-columns:minmax(0,1fr)}.bar button{padding:4px 13px}dialog .fr{width:min(86vw,calc((96vh - 290px)*var(--r)))}}"""
def page(l,NM):
    import i18n
    ko=l=='ko';K=(lambda x:x) if ko else (lambda x:i18n.BK[l][x]);C=(lambda x:x) if ko else (lambda x:i18n.D[l][x]);H=dict(json.load(open('collect/data.json')));P2=json.load(open('collect2d/data.json'));Q=lambda k:V2[k][l].replace('%d',str(sum(len(L) for _,L in G)));x='' if ko else f'.{l}'
    def no(s):
        if ko or s in i18n.BK[l]:return K(s)
        k=re.search(r'\d+',s)[0];return {'그리기 1편':{'en':'Drawing Lab 1','zh':'绘画 研究室1','ja':'描く 1編','uz':'Rasm, 1-laboratoriya','ru':'Рисование, лаб. 1','vi':'Vẽ, Bài 1'},'프롬프트 0':{'en':'Prompt Lab 0','zh':'提示词 0','ja':'プロンプト 0','uz':'Prompt 0','ru':'Промпт 0','vi':'Câu lệnh 0'}}[s][l] if not re.fullmatch(r'\d+편',s) else i18n.ref(s,l)
    o='';n=sum(len(L) for _,L in G)
    for t,L in G:
        o+=f'<section><h2>{K(t)}</h2>\n'
        for a in L:
            u=a[0]+'/' if ko else i18n.url(a[0]+'/',l)
            o+=f'<article class="ep"><div class="t"><p class="no">{no(a[1])}</p><h3>{K(a[2])}</h3><p>{K(a[3])}</p><p class="see v3"><b>{K("인형으로 볼 것")}</b> {K(a[4])}</p><a class="go" href="https://adminmrobo.github.io/{u}">{K("이 편 읽기")}</a></div><div class="pics{" wide" if P2[a[0]][0]["w"]>P2[a[0]][0]["h"] else ""}">'
            for d in P2[a[0]]:
                nm=C(dict(NM)[d['name']]) if isinstance(d['name'],str) else d['name'][LL.index(l)];r,f=d['link'];y=r+'/'+f;y='https://adminmrobo.github.io/'+(y if ko else i18n.url(y,l));t,_,z=nm.partition(' — ')
                o+=f'<button type="button" class="pic" data-go="{E_(y)}" aria-label="{E_(nm)}, {Q("크게 보기")}"><span class="fr"><img src="collect2d/{d["f"]}.webp" width="{d["w"]}" height="{d["h"]}" loading="lazy" alt="{E_(nm)}"><img class="st" src="collect2d/{d["f"]}.svg" width="{d["w"]}" height="{d["h"]}" loading="lazy" alt="">{"<i>"+Q("로컬 생성")+"</i>" if d["local"] else ""}</span><span class="cap"><b>{E_(t)}</b>{" "+E_(z) if z else ""}</span></button>'
            o+='</div><div class="row v3">'
            for w,q in NM:
                h,f,z=H[f"collect/{a[0].replace('adminmrobo-','')}_{w}.webp"];q=C(q);br=q.replace('（','<br>（').replace(' (','(').replace('(','<br>(')
                o+=f'<a href="index{x}.html{h}" title="{E_(K("%s 인형으로 열기").replace("%s",q))}"><img src="{f}" width="{z[0]}" height="{z[1]}" loading="lazy" alt="{E_(K("%s 인형, ").replace("%s",q)+K(a[4]))}"><span>{br}</span></a>'
            o+='</div></article>\n'
        o+='</section>\n'
    N=lambda k:K(k).replace('%d',str(n));T=K('캐릭터 엔진 총집편')
    P=f'''<!doctype html><html lang="{'ko' if ko else i18n.HL.get(l,l)}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{T} — {Q("그림 강의 %d편을 2D 그림과 3D 인형으로")}</title><meta name="description" content="{E_(N("구조 먼저 그리기 연구실 %d편의 원리를 입체 인형 일곱 명으로 보고, 같은 장면을 바로 움직여 봅니다"))}"><meta property="og:title" content="{T}"><meta property="og:description" content="{E_(Q("그림 강의 %d편을 2D 그림과 3D 인형으로"))}"><meta property="og:image" content="https://adminmrobo.github.io/drawing_lab_engine_part01/og.png"><meta name="twitter:card" content="summary_large_image">
<style>
:root{{--ink:#26283e;--sub:#5b6078;--line:#dfe2ec;--ac:#26366f}}*{{box-sizing:border-box}}body{{margin:0;background:#fff;color:var(--ink);font:17px/1.75 "Pretendard","Apple SD Gothic Neo","Noto Sans KR","Malgun Gothic",sans-serif;word-break:keep-all}}main,footer{{max-width:1240px;margin:0 auto;padding:24px 20px}}h1{{font-size:clamp(26px,4vw,38px);line-height:1.3;margin:0}}h2{{font-size:25px;margin:44px 0 6px}}h3{{font-size:20px;margin:0}}p{{margin:4px 0}}a{{color:#2f4b9c}}.by,.no,footer{{color:var(--sub);font-size:15px}}.start{{border:1px solid var(--line);border-radius:8px;padding:12px 18px;margin:16px 0}}.start ul{{margin:0;padding-left:20px}}
.ep{{display:grid;grid-template-columns:290px minmax(0,1fr);gap:22px;padding:20px 0;border-top:1px solid var(--line);align-items:center}}.see{{font-size:15.5px}}.see b{{color:var(--ac)}}.go{{display:inline-flex;align-items:center;min-height:42px;padding:4px 16px;margin-top:8px;border-radius:7px;background:var(--ac);color:#fff;text-decoration:none;font-weight:700;font-size:15px}}
.row{{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:8px}}.row a{{display:flex;flex-direction:column;text-decoration:none;color:var(--sub);font-size:12.5px;line-height:1.35;text-align:center;border:1px solid transparent;border-radius:7px;padding:4px}}.row a:hover,.row a:focus-visible{{border-color:var(--ac);color:var(--ac)}}.row img{{width:100%;height:auto;display:block}}.row span{{margin-top:4px}}
@media(max-width:900px){{.ep{{grid-template-columns:minmax(0,1fr);gap:10px}}}}@media(max-width:560px){{.row{{grid-template-columns:repeat(4,minmax(0,1fr))}}}}
{CSS2}</style></head><body><main id="top"><h1>{T}<br>{Q("그림 강의 %d편을 2D 그림과 3D 인형으로")}</h1><p class="by">{K("글 안상선 ((주)M-Robo 대표)")} · <a href="https://adminmrobo.github.io/who_am_i/who_am_i.html">{K("저자 소개")}</a> · <a href="index{x}.html">{K("캐릭터 엔진 1부로")}</a></p>
<div class="start" id="start"><b>{K("처음 오신 분께")}</b><ul><li><b>{K("무엇을")}</b> {Q(WHAT)}</li><li><b>{K("왜")}</b> {Q(WHY)}</li><li><b>{K("어떻게")}</b> {Q(HOW)}</li></ul></div>
<div class="bar" role="group" aria-label="{Q("보기 방식")}"><button type="button" data-v="2d" aria-pressed="true">{Q("2D 그림")}</button><button type="button" data-v="3d" aria-pressed="false">{Q("3D 인형")}</button><label class="lines"><input type="checkbox" checked> {Q("구조도 겹쳐 보기")}</label></div>
{o}</main><dialog id="big"><div class="fr"><img alt=""><img class="st" alt=""></div><p class="cap"></p><div class="ctl"><button type="button" data-m="-1">{Q("이전")}</button><button type="button" data-m="1">{Q("다음")}</button><label class="lines"><input type="checkbox" checked> {Q("구조도 겹쳐 보기")}</label><a class="go">{Q("이 그림이 나온 곳")}</a><button type="button" data-m="0">{Q("닫기")}</button></div></dialog><footer>{Q(NOTE)}<br>{K("인형 그림은 모두 캐릭터 엔진으로 만들었습니다. 각 편의 원자료와 출처는 그 편의 바닥글에 있습니다. 캐릭터 저작권: 안상선. 캐릭터는 모두 성인입니다.")}</footer>
<script>{JS}</script></body></html>'''
    open(f'collection{x}.html','w').write(i18n.head(P if ko else i18n.face(P,l),l,'collection'));print(l,len(P)//1024,'KB')
if __name__=='__main__':
    if 'shoot' in sys.argv:shoot()
    NM=list(zip(W,['캐릭터1(하루)','캐릭터2(모아)','캐릭터3(시아)','캐릭터4(작화선생)','캐릭터5(X1)','캐릭터6(X2)','캐릭터7(X3)']))
    for l in['ko','en','zh','ja','uz','ru','vi']:page(l,NM)
