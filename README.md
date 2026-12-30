# 캐릭터 엔진 1부 · 연구소 식구의 자세와 표정, 카메라, 옷 (시험판)

글: 안상선 ((주)M-Robo 대표)

각자의 전신 시트에서 치수를 재어 세운 입체 인형의 자세, 표정, 카메라, 옷을 바꿔 그 모습을 그림 AI에 건네는 도구입니다. 인물마다 자신의 원래 2D 그림을 같은 카메라로 나란히 또는 겹쳐 보고, 그 자세와 카메라와 동작을 배운 글로 갈 수 있습니다. 지금은 하루, 모아, 시아가 있고, 다음 순서는 작화선생 → X1 · X2 · X3입니다.

| 파일 | 내용 |
|---|---|
| `index.html`, `ui.js`, `viewer.js` | 화면과 조절 단추. 외부 라이브러리 없음 |
| `cast.js` | 인물마다 다른 글과 옷 구성 |
| `haru_doll.js`, `moa_doll.js`, `sia_doll.js` | 인형과 옷 데이터. 인물을 고를 때 불러옴 |
| `poses.js` | 자세 값과 동작 순서. 18편의 자세 코드에 일상 자세를 더함 |
| `rig.js` | 인형의 관절 |
| `links.js`, `scenes/` | 자세 44가지, 원래 그림(하루 58장, 모아 54장, 시아 58장)의 카메라 값과 배운 글 주소 |
| `faces.js`, `faces/` | 표정 24가지의 값과 원래 표정 그림([표정 라이브러리](https://adminmrobo.github.io/fruitfly-lab-expressions/) E01~E24) |
| `build/face.py` | 표정값 원본 |
| `build/cast3d.py`, `build/sia3d.py` | 인물마다 다른 몸 치수, 머리, 장식, 대표 옷 |
| `build/body3d.py` | 몸과 머리카락, 하루 치수 |
| `build/wear3d.py` | 옷장 |
| `build/over_cast.py`, `build/pack.py` | 시트와 윤곽 겹쳐 보기, 데이터 묶기 |
| `build/scenes.py`, `build/fit.py` | 원래 그림을 모으고 인형과 크기를 맞추기 |

만들기: 하루는 `body3d.py` → `wear3d.py` → `pack.py haru`, 모아와 시아는 `cast3d.py moa` → `pack.py moa`처럼 이름을 붙임

원래 그림: [18편 포즈·격투](https://adminmrobo.github.io/drawing_lab_18/)와 19편은 GPT 생성, [포즈 라이브러리](https://adminmrobo.github.io/fruitfly-lab-pose-female-member/)는 로컬 Qwen-Image-2.1 생성입니다. 19편과 포즈 라이브러리 그림의 카메라는 눈으로 맞춘 값입니다.

참고: 카메라를 끌어 LoRA 문장으로 바꾸는 생각은 [qwenmultiangle](https://github.com/amrrs/qwenmultiangle), 값이 같으면 같은 몸이 나온다는 생각은 [anime-body](https://github.com/aigamedev916/anime-body)에서 배웠습니다. 두 곳의 코드, 모델, 그림은 쓰지 않았습니다. LoRA 이름표: [akhaliq](https://huggingface.co/akhaliq/Qwen-Image-2.1-Multiple-Angles-LoRA), [fal](https://huggingface.co/fal/Qwen-Image-Edit-2511-Multiple-Angles-LoRA). 캐릭터 저작권: 주인장(안상선).
