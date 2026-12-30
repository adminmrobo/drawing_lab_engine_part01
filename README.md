# 캐릭터 엔진 1부 · 하루의 옷과 카메라 (시험판)

글: 안상선 ((주)M-Robo 대표)

평소 하루의 전신 시트에서 치수를 재어 세운 입체 인형에 옷을 갈아입히고, 카메라를 옮겨 그 모습을 그림 AI에 건네는 도구입니다. 만드는 순서는 하루 → 모아 → 시아 → 작화선생 → X1 · X2 · X3입니다.

| 파일 | 내용 |
|---|---|
| `index.html`, `ui.js`, `viewer.js` | 화면과 조절 단추. 외부 라이브러리 없음 |
| `haru_doll.js` | 하루 인형과 옷 데이터 |
| `build/body3d.py` | 몸과 머리카락, 하루 치수 |
| `build/wear3d.py` | 옷장 |
| `build/over.py`, `build/pack.py` | 시트와 윤곽 겹쳐 보기, 데이터 묶기 |

만들기: `body3d.py` → `wear3d.py` → `pack.py`

참고: 카메라를 끌어 LoRA 문장으로 바꾸는 생각은 [qwenmultiangle](https://github.com/amrrs/qwenmultiangle), 값이 같으면 같은 몸이 나온다는 생각은 [anime-body](https://github.com/aigamedev916/anime-body)에서 배웠습니다. 두 곳의 코드, 모델, 그림은 쓰지 않았습니다. LoRA 이름표: [akhaliq](https://huggingface.co/akhaliq/Qwen-Image-2.1-Multiple-Angles-LoRA), [fal](https://huggingface.co/fal/Qwen-Image-Edit-2511-Multiple-Angles-LoRA). 캐릭터 저작권: 주인장(안상선).
