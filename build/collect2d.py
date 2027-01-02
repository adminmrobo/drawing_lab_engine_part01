"""총집편의 2D 그림: 각 편(ahnboat.xyz rack03 캐릭터 디자인)의 실제 그림과 그 위에 겹칠 구조도를 만든다.
python3 build/collect2d.py <편 저장소들을 받아 둔 폴더>
구조 좌표는 각 편 build/structure_data.py의 것을 쓴다. 없는 편은 18편·프롬프트 0의 관절점과, 그림을 보고 직접 짚은 아래 값(가로 600 눈금)을 쓴다.
결과: collect2d/*.webp(그림), *.svg(구조도), data.json. 모두 그림과 같은 크기라 그대로 겹친다."""
import sys,os,re,json,io,html,importlib,subprocess
from PIL import Image
X=sys.argv[1];O='collect2d';A='adminmrobo-structure_first_drawing_lab';LG=['ko','en','zh','ja','uz','ru','vi']
def show(r,f):return subprocess.run(['git','-C',f'{X}/{r}','show','HEAD:'+f],capture_output=True,check=True).stdout
def mods(r):
    os.makedirs(f'{X}/sd/{r}',exist_ok=True)
    for f in('structure_data','structure_page'):open(f'{X}/sd/{r}/{f}.py','wb').write(show(r,f'build/{f}.py'));sys.modules.pop(f,None)
    sys.path.insert(0,f'{X}/sd/{r}');importlib.invalidate_caches();m=importlib.import_module('structure_data'),importlib.import_module('structure_page');sys.path.pop(0);return m
PICK={'structure_first_drawing_lab_01':'cross skirt crouch light','drawing_lab_01':'joy bow pout rim','drawing_lab_02':'part pony braid jump','drawing_lab_03':'gap profile glass tilt','drawing_lab_04':'anger turn hold block','drawing_lab_05':'depth run stairs look','drawing_lab_06':'shy smirk sleepy beam','drawing_lab_08':'anger sad wow yuck','drawing_lab_09':'base bob villain lop','drawing_lab_10':'front yaw up age','drawing_lab_11':'shield garden cloak flow','drawing_lab_12':'stand raise climb seat','drawing_lab_13':'shy sour sleep smug','drawing_lab_14':'reach sit walk stretch','drawing_lab_15':'yaw low reach top','drawing_lab_16':'floor rim knit gloss','drawing_lab_17':'shock trouble loathe timid','drawing_lab_19':'kick punch throw staff'}
W4=['haru','moa','sia','teacher'];D={}
def halo(s):   # 어두운 그림에서도 보이도록 선 아래에 흰 선을 한 겹 깐다
    b=re.sub(r'stroke="#[0-9a-fA-F]+"','stroke="#fff"',s);b=re.sub(r'stroke-width="([\d.]+)"',lambda m:f'stroke-width="{float(m[1])+4:g}"',b);b=re.sub(r'fill="#[0-9a-fA-F]+"','fill="none"',b);b=re.sub(r' (marker-end|fill-opacity|stroke-dasharray)="[^"]*"','',b)
    return f'<g opacity=".8">{b}</g>{s}'
def put(ep,k,raw,svg,vb,unit,name,link,local=False,pre=None):
    x,y,w,h=vb;m=pre or Image.open(io.BytesIO(raw)).convert('RGB');z=m.width/unit;L=(round(x*z),round(y*z),round((x+w)*z),round((y+h)*z));c=Image.new('RGB',(L[2]-L[0],L[3]-L[1]),'white');c.paste(m,(-L[0],-L[1]))
    t=900 if w>h else 600;c=c.resize((t,round(t*h/w)),Image.LANCZOS) if c.width!=t else c;f=f"{ep.replace('adminmrobo-','')}_{k}"
    c.save(f'{O}/{f}.webp',quality=80,method=6);defs=''.join(re.findall(r'<defs>.*?</defs>',svg,re.S));svg=re.sub(r'<defs>.*?</defs>','',svg,flags=re.S)
    open(f'{O}/{f}.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x:g} {y:g} {w:g} {h:g}" width="{c.width}" height="{c.height}">{defs}{halo(svg)}</svg>')
    D.setdefault(ep,[]).append(dict(f=f,w=c.width,h=c.height,name=name,link=link,local=local))
def names(r,i):
    o=[]
    for l in LG:
        t=show(r,'structure.html' if l=='ko' else f'structure.{l}.html').decode();o.append(html.unescape(re.search(rf'id="{i}"><div class="wrap"><h2>\d+\. ([^<]*)',t)[1]))
    return o
os.makedirs(O,exist_ok=True)
for r,p in PICK.items():
    d,g=mods(r);I={i['id']:i for i in d.ITEMS}
    for k in p.split():
        i=I[k];put(r,k,show(r,f"assets/img/{i['img']}.webp"),g.DEFS+g.draw(i['s']),[float(v) for v in i.get('vb',g.VB).split()],g.IW,names(r,k),[r,'structure.html#'+k],r=='drawing_lab_16')   # 16편의 이 그림들은 로컬 모델로 만든 것
S=show(A,'structure.html').decode()   # 첫 편은 완성 페이지의 '겹쳐 보기'에서 꺼낸다
for k in 'box jump bench wind'.split():
    q=S[S.index(f'st-it" id="{k}"'):];m=re.search(r'<svg viewBox="([^"]*)"[^>]*>(?:<rect[^>]*>)?<image href="([^"]*)"[^>]*opacity="\.5"/>(.*?)</svg>',q,re.S);put(A,k,show(A,m[2]),m[3],[float(v) for v in m[1].split()],600,names(A,k),[A,'structure.html#'+k])
import structure_page as P
def pose(ep,k,raw,J,head,who,link,unit=600,h=900,local=False,pre=None,w=600):put(ep,k,raw,P.body(J,head,None),[0,0,w,h],unit,who,link,local,pre)
NK=['nose',0,0,0,0,'Ls','Rs','Le','Re','Lw','Rw','Lh','Rh','Lk','Rk','La','Ra']
def coco(p,z,mn=.4):
    Q=[(a[0]*z,a[1]*z,a[2] if len(a)>2 else 1) for a in p];J={n:Q[i][:2] for i,n in enumerate(NK) if n and Q[i][2]>=mn};J['neck']=tuple((Q[5][j]+Q[6][j])/2 for j in(0,1));t=(((Q[5][0]+Q[6][0]-Q[11][0]-Q[12][0])/2)**2+((Q[5][1]+Q[6][1]-Q[11][1]-Q[12][1])/2)**2)**.5;return J,(round((Q[3][0]+Q[4][0])/2),round((Q[3][1]+Q[4][1])/2-t*.1),round(t*.26),round(t*.31))
C=json.loads(show('drawing_lab_18','assets/cast/cast.json'))
for c,w in(('c01','haru'),('c04','moa'),('c09','sia'),('c11','teacher')):J,h=coco(C[c]['keypoints_2d'],600/1024);pose('drawing_lab_18',c,show('drawing_lab_18',f'assets/cast/{c}_{w}.webp'),J,h,w,['drawing_lab_18','cast.html'])
Z='drawing_lab_prompt_design_00';Q=json.loads(show(Z,'data/v6/poses_out.json'))
for w in W4:J,h=coco(Q['pd_002_'+w]['people'][0],600/832);pose(Z,w,show(Z,f'results/v6/img/pd_002_{w}.webp'),J,h,w,[Z,''],h=877,local=True)
def j(s):return {a.split(':')[0]:tuple(float(v) for v in a.split(':')[1].split(',')) for a in s.split()}
L='fruitfly-lab-pose-female-member'
for w,h,s in(('haru',(300,103,58,64),'nose:300,130 neck:300,185 Rs:245,208 Ls:355,208 Re:212,310 Le:387,310 Rw:190,432 Lw:405,432 Rh:268,430 Lh:335,430 Rk:275,600 Lk:325,590 Ra:288,755 La:318,718'),
 ('moa',(297,95,62,68),'nose:297,130 neck:298,182 Rs:240,207 Ls:355,207 Re:208,320 Le:390,320 Rw:180,442 Lw:417,442 Rh:265,420 Lh:332,420 Rk:268,608 Lk:327,605 Ra:284,775 La:318,735'),
 ('sia',(302,92,54,66),'nose:302,125 neck:302,172 Rs:250,196 Ls:357,196 Re:215,300 Le:387,300 Rw:195,412 Lw:400,412 Rh:272,405 Lh:335,405 Rk:278,590 Lk:325,590 Ra:287,735 La:300,778'),
 ('teacher',(300,88,54,64),'nose:302,110 neck:298,168 Rs:235,196 Ls:370,196 Re:222,325 Le:388,325 Rw:218,438 Lw:388,438 Rh:262,388 Lh:340,388 Rk:278,590 Lk:330,590 Ra:290,772 La:322,730')):
    pose(L,w,show(L,f'images/{w}/P02_walk__C1_eye__A.webp'),j(s),h,w,[L,''],h=877,local=True)
S7='drawing_lab_07'
def crop(f,b):
    m=Image.open(io.BytesIO(show(S7,f'assets/img/{f}.webp'))).convert('RGB');c=Image.new('RGB',(b[2]-b[0],b[3]-b[1]),'white');c.paste(m,(-b[0],-b[1]));return c
for f,b,w,h,s in(('m5_1b',(440,40,1024,916),'haru',(282,145,108,116),'nose:268,212 neck:290,290 Rs:185,325 Ls:395,325 Re:125,520 Le:392,545 Rw:100,610 Lw:365,750'),
 ('g5_knight',(98,0,882,1176),'moa',(280,203,88,98),'nose:282,248 neck:300,320 Rs:210,345 Ls:385,345 Re:112,292 Le:405,415 Rw:32,222 Lw:428,480 Rh:225,560 Lh:345,560'),
 ('g3_sofa',(0,100,675,1112),'sia',(275,108,90,108),'nose:290,172 neck:290,230 Rs:175,275 Ls:400,275 Re:165,495 Le:425,445 Rw:345,485 Lw:365,522 Rh:220,620 Lh:330,620 Rk:400,572 Ra:535,885 Lk:355,665 La:350,885'),
 ('g3_stand',(-160,0,640,1200),'sia',None,'nose:297,195 neck:305,250 Rs:215,290 Ls:405,285 Re:165,460 Le:505,455 Rw:265,330 Lw:400,560 Rh:240,570 Lh:365,570 Rk:258,880 Lk:345,880 Ra:275,1290 La:335,1260')):
    J=j(s);
    if f=='g3_stand':J={k:((x+200)*.6,y*.6) for k,(x,y) in J.items()};h=(294,84,49,59)
    pose(S7,f,None,J,h,w,[S7,''],pre=crop(f,b))
E='fruitfly-lab-expressions'
for w,a in(('haru',(45,340,312,110,240,(232,275),(342,402),190,272,303,3)),('moa',(65,385,308,106,275,(215,270),(336,396),228,310,342,-9)),('sia',(25,350,320,98,241,(232,285),(345,402),195,280,310,-7)),('teacher',(15,337,308,93,208,(235,278),(328,382),178,262,287,-2))):
    put(E,w,open(f'faces/{w}/E10.webp','rb').read(),P.face(*a),[0,0,600,600],600,w,[E,''])
json.dump(D,open(O+'/data.json','w'),ensure_ascii=False,indent=0);print(len(D),sum(map(len,D.values())),sum(os.path.getsize(f'{O}/{f}') for f in os.listdir(O))//1024,'KB')
