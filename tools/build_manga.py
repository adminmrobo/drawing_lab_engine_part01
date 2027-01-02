# 첫 화면(7개 언어)에 만화 소개를 넣는다: 하루·시아·모아의 고민 → 박사·주판봇·초파리가 만든 인형 → 쓰는 법 → 펼쳐보기(만든 과정, 초파리 설명).
#   python3 tools/build_manga.py        넣기(몇 번 돌려도 같다)
#   python3 tools/build_manga.py off    빼기. build/i18n.py를 돌리기 전에 쓴다(build/all.sh가 부른다)
# 글은 아래 TXT에서만 고친다. assets/manga: 인물 = 표정 라이브러리, 인형 = 이 페이지에서 찍은 것, res_*·text* = results/의 GPT 결과.
import os, re, sys
import manga_kit as K
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TXT = {
# 고민
"a1": ["원하는 자세가 한 번에 나오지를 않아요. 오른쪽을 보고 앉은 모아를 세 번 부탁했는데, 세 번 다 왼쪽을 봐요!", "I never get the pose I want on the first try. I asked three times for Moa sitting and facing right. All three face left!", "想要的姿势总是一次画不出来。我三次要“朝右坐着的 Moa”，三次都朝左！", "思いどおりのポーズが一度で出ないんです。右を向いて座るモアを3回頼んだのに、3回とも左向き！", "Xohlagan holatim birinchi urinishda chiqmayapti. Oʻngga qarab oʻtirgan Moani uch marta soʻradim, uchalasi ham chapga qaradi!", "Нужная поза никак не выходит с первого раза. Трижды просила Моа, сидящую лицом вправо, и трижды она смотрит влево!", "Mãi không ra đúng tư thế ngay lần đầu. Tôi xin ba lần cảnh Moa ngồi nhìn sang phải, cả ba lần đều quay sang trái!"],
"a2": ["그래서 프롬프트를 배워 봤어요. 그런데 카메라 각도, 동작, 인물 모습까지… 너무 복잡해요.", "So I studied prompts. But camera angle, action, how the person looks… it is too much.", "于是我学了提示词。可是镜头角度、动作、人物外貌……太复杂了。", "それでプロンプトを習ってみました。でもカメラの角度、動き、人物の見た目まで…複雑すぎます。", "Shuning uchun prompt yozishni oʻrgandim. Lekin kamera burchagi, harakat, qahramon koʻrinishi… juda murakkab.", "Тогда я взялась изучать промпты. Но ракурс камеры, действие, внешность… слишком сложно.", "Thế là tôi học viết prompt. Nhưng góc máy, động tác, ngoại hình nhân vật… phức tạp quá."],
"a2l": ["3/4 각도? 옆얼굴?|하이 앵글? 몇 도?|전신? 무릎 위?|손은 어디에?|시선은? 입꼬리는?", "Three-quarter view? Profile?|High angle? How many degrees?|Full body? Above the knees?|Where do the hands go?|Gaze? Corners of the mouth?", "四分之三侧？正侧面？|俯拍？多少度？|全身？膝盖以上？|手放哪里？|视线？嘴角？", "斜め？ 真横？|ハイアングル？ 何度？|全身？ ひざ上？|手はどこに？|視線は？ 口角は？", "Yarim yon? Toʻliq yon?|Yuqoridan? Necha daraja?|Toʻliq boʻymi? Tizzadan yuqorimi?|Qoʻllar qayerda?|Nigoh-chi? Lab burchagi-chi?", "Три четверти? Профиль?|Верхний ракурс? Сколько градусов?|В полный рост? Выше колен?|Куда деть руки?|Взгляд? Уголки губ?", "Góc 3/4? Nhìn ngang?|Góc cao? Bao nhiêu độ?|Toàn thân? Từ gối trở lên?|Tay đặt đâu?|Ánh mắt? Khóe miệng?"],
"a3": ["동작, 표정, 구도, 앵글을 눈으로 보면서 쉽게 정하고, 그걸 프롬프트로 바꿔 주면 정말 편할 텐데!", "If only I could set the pose, expression, framing and angle by eye, and have them turned into a prompt!", "要是能边看边轻松定好动作、表情、构图和角度，再自动变成提示词，该多方便！", "動き、表情、構図、アングルを目で見ながら決めて、それをプロンプトにしてくれたら楽なのに！", "Harakat, yuz ifodasi, kompozitsiya va burchakni koʻz bilan koʻrib tanlasam-u, u promptga aylansa, qanday qulay boʻlardi!", "Вот бы подобрать позу, выражение лица, кадр и ракурс на глаз, а потом получить готовый промпт!", "Giá mà vừa nhìn vừa chọn được động tác, biểu cảm, bố cục, góc máy, rồi tự đổi thành prompt thì tiện biết mấy!"],
"a3l": ["눈으로 정하기|프롬프트", "Set by eye|Prompt", "看着定|提示词", "目で決める|プロンプト", "Koʻrib tanlash|Prompt", "На глаз|Промпт", "Nhìn và chọn|Prompt"],
"b1": ["그래서 우리가 만들었지! 입체 인형으로 정하고 프롬프트로 받아 가는 캐릭터 엔진!", "So we built it! Character Engine: pose a 3D doll, take away a prompt!", "所以我们做出来了！用立体人偶来定，用提示词带走的“角色引擎”！", "そこで作ったのさ！ 立体の人形で決めて、プロンプトで持ち帰るキャラクターエンジン！", "Shuning uchun biz yasadik! Hajmli qoʻgʻirchoqda tanlaysiz, prompt qilib olib ketasiz: Qahramon dvigateli!", "Вот мы и сделали! «Движок персонажей»: ставите объёмную куклу и забираете промпт!", "Thế nên chúng ta đã làm ra! Character Engine: tạo dáng bằng búp bê 3D, mang về một prompt!"],
"b1s": ["입체 인형 일곱 명", "Seven 3D dolls", "七个立体人偶", "立体の人形は7人", "Yettita hajmli qoʻgʻirchoq", "Семь объёмных кукол", "Bảy búp bê 3D"],
# 쓰는 순서
"s1": ["인물 고르기", "Pick a character", "选人物", "人物を選ぶ", "Qahramonni tanlash", "Выбрать героя", "Chọn nhân vật"],
"s2": ["자세 잡기", "Set the pose", "定姿势", "ポーズを決める", "Holatni tanlash", "Задать позу", "Tạo dáng"],
"s3": ["카메라 놓기", "Place the camera", "放镜头", "カメラを置く", "Kamerani qoʻyish", "Поставить камеру", "Đặt máy quay"],
"s4": ["표정과 옷", "Face and clothes", "表情和衣服", "表情と服", "Yuz va kiyim", "Лицо и одежда", "Biểu cảm, trang phục"],
"s5": ["그림과 문장 받기", "Get image and text", "拿图和文字", "絵と文を受け取る", "Rasm va matnni olish", "Забрать картинку и текст", "Lấy ảnh và câu"],
"c1": ["모아를 고르고 자세를 누르세요. 자세는 45가지! 이름을 몰라도 눈으로 고르면 됩니다.", "Pick Moa and press a pose. There are 45! No need to know their names, just look and choose.", "选 Moa，再点姿势。一共 45 种！不知道名称也没关系，看着选就行。", "モアを選んでポーズを押してください。45種類！ 名前を知らなくても、目で選べます。", "Moani tanlab, holatni bosing. 45 xil bor! Nomini bilmasangiz ham, koʻrib tanlaysiz.", "Выберите Моа и нажмите позу. Их 45! Названия знать не нужно, выбирайте глазами.", "Chọn Moa rồi bấm tư thế. Có 45 kiểu! Không cần biết tên, cứ nhìn mà chọn."],
"c2": ["카메라는 인형을 끌어서 돌리면 돼요! 옆으로, 위로, 아래로!", "For the camera, just drag the doll! Sideways, up, down!", "镜头只要拖动人偶就行！往旁边、往上、往下！", "カメラは人形をドラッグして回すだけ！ 横へ、上へ、下へ！", "Kamera uchun qoʻgʻirchoqni sudrab aylantiring! Yonga, yuqoriga, pastga!", "Камера? Просто тяните куклу мышью! Вбок, вверх, вниз!", "Muốn đổi góc máy, chỉ cần kéo búp bê! Sang bên, lên, xuống!"],
"c2l": ["정면|옆 60° · 위 20°|옆 60° · 아래 20°", "Front|Side 60° · above 20°|Side 60° · below 20°", "正面|侧 60° · 上 20°|侧 60° · 下 20°", "正面|横60°・上20°|横60°・下20°", "Oldidan|Yon 60° · tepa 20°|Yon 60° · past 20°", "Спереди|Сбоку 60° · сверху 20°|Сбоку 60° · снизу 20°", "Chính diện|Bên 60° · trên 20°|Bên 60° · dưới 20°"],
"c3": ["표정 24가지를 고르고 옷도 갈아입혀요!", "Choose from 24 expressions and change the clothes too!", "24 种表情任你选，衣服也能换！", "表情は24種類から選んで、着替えもできます！", "24 xil yuz ifodasidan tanlang, kiyimini ham almashtiring!", "Выбирайте из 24 выражений лица и переодевайте!", "Chọn trong 24 biểu cảm và thay cả trang phục!"],
"c4": ["그러면 지금 모습이 바로 프롬프트가 돼요. 색깔을 보면 어디를 바꿀지도 알 수 있어요.", "Then the scene becomes a prompt right away. The colours show which part to change.", "然后眼前的样子马上变成提示词。看颜色就知道该改哪里。", "すると今の姿がそのままプロンプトに。色を見れば、どこを変えるかも分かります。", "Shunda hozirgi koʻrinish darhol promptga aylanadi. Ranglar qayerni oʻzgartirishni koʻrsatadi.", "И то, что на экране, сразу становится промптом. По цвету видно, что менять.", "Hình đang thấy lập tức thành prompt. Nhìn màu là biết cần đổi chỗ nào."],
"c4l": ["인물|옷|자세|표정|옆 방향|위아래|담는 범위", "Person|Clothes|Pose|Face|Side|Height|Framing", "人物|衣服|姿势|表情|侧向|高低|范围", "人物|服|ポーズ|表情|横の向き|上下|写す範囲", "Qahramon|Kiyim|Holat|Yuz|Yon|Balandlik|Kadr", "Герой|Одежда|Поза|Лицо|Сбоку|Высота|Кадр", "Nhân vật|Trang phục|Tư thế|Biểu cảm|Hướng bên|Cao thấp|Khung hình"],
"c5": ["인형 그림과 프롬프트를 함께 줬더니, 이번에는 정말 오른쪽을 봐요!", "We gave the doll image along with the prompt, and this time she really faces right!", "把人偶图和提示词一起给它，这次真的朝右了！", "人形の絵とプロンプトを一緒に渡したら、今度は本当に右向き！", "Qoʻgʻirchoq rasmi bilan promptni birga berdik, bu safar rostdan ham oʻngga qaradi!", "Дали картинку с куклой вместе с промптом, и теперь она правда смотрит вправо!", "Đưa ảnh búp bê kèm prompt, lần này Moa nhìn sang phải thật!"],
"c5l": ["인형 그림|글만|인형 + 글", "Doll image|Text only|Doll + text", "人偶图|只有文字|人偶 + 文字", "人形の絵|文だけ|人形＋文", "Qoʻgʻirchoq rasmi|Faqat matn|Qoʻgʻirchoq + matn", "Кукла|Только текст|Кукла + текст", "Ảnh búp bê|Chỉ câu|Búp bê + câu"],
"gpt": ["GPT로 생성", "Made with GPT", "由 GPT 生成", "GPTで生成", "GPT bilan yaratilgan", "Создано в GPT", "Tạo bằng GPT"],
"g": ["이제 직접 해 보세요. 바로 아래가 그 인형이에요!", "Now try it yourself. The doll is right below!", "现在自己试试吧。人偶就在下面！", "さあ、やってみてください。すぐ下がその人形です！", "Endi oʻzingiz sinab koʻring. Qoʻgʻirchoq shu yerning ostida!", "Теперь попробуйте сами. Кукла прямо под этим блоком!", "Giờ bạn tự thử nhé. Búp bê ở ngay bên dưới!"],
"g1": ["인물과 자세|얼굴 단추로 인물을, 「자세」에서 자세를 고릅니다", "Character and pose|Use the face buttons, then the Pose tab", "人物和姿势|点头像选人物，在“姿势”里选姿势", "人物とポーズ|顔のボタンで人物を、「ポーズ」で姿勢を選びます", "Qahramon va holat|Yuz tugmasi, keyin holatlar boʻlimi", "Герой и поза|Кнопки с лицами, затем вкладка поз", "Nhân vật và tư thế|Bấm nút khuôn mặt, rồi chọn thẻ tư thế"],
"g2": ["카메라와 표정|인형을 끌어 돌리고 표정과 옷을 고릅니다", "Camera and face|Drag the doll, then choose the face and clothes", "镜头和表情|拖动人偶旋转，再选表情和衣服", "カメラと表情|人形をドラッグして回し、表情と服を選びます", "Kamera va yuz|Qoʻgʻirchoqni aylantiring, yuz va kiyimni tanlang", "Камера и лицо|Поверните куклу, выберите лицо и одежду", "Máy quay và biểu cảm|Kéo xoay búp bê, chọn biểu cảm và trang phục"],
"g3": ["그림과 문장|「인형 그림 저장」과 「문장 복사」로 가져갑니다", "Image and text|Save the doll image and copy the text", "图和文字|保存人偶图，复制文字", "絵と文|人形の絵を保存し、文をコピーします", "Rasm va matn|Qoʻgʻirchoq rasmini saqlang, matnni nusxalang", "Картинка и текст|Сохраните куклу и скопируйте текст", "Ảnh và câu|Lưu ảnh búp bê và sao chép câu"],
# 만든 과정
"f": ["초파리 연구원이 들려주는 만든 과정", "How it was made, told by the Fruit Fly researcher", "果蝇研究员讲制作过程", "ショウジョウバエ研究員が話す、作り方", "Qanday yasalgani: Meva pashshasi tadqiqotchisi hikoyasi", "Как это сделано: рассказывает исследователь-дрозофила", "Quá trình làm ra, do nhà nghiên cứu Ruồi giấm kể"],
"m1": ["먼저 전신 시트의 앞뒤 모습에서 치수를 재어 몸을 세웠어요. 두께는 옆모습 그림으로 쟀고요.", "First I measured the front and back views on a full-body sheet and built the body. Thickness came from a side view.", "我先从全身设定图的正面和背面量尺寸，搭起身体。厚度是用侧面图量的。", "まず全身シートの前と後ろから寸法を測り、体を立てました。厚みは横向きの絵で測りました。", "Avval toʻliq boʻy varagʻining old va orqa koʻrinishidan oʻlchab, tanani yasadim. Qalinlikni yon rasmdan oldim.", "Сначала я снял мерки с листа, где героиня спереди и сзади, и построил тело. Толщину взял с рисунка сбоку.", "Trước tiên tôi đo hình trước và sau trên tờ toàn thân để dựng cơ thể. Độ dày thì đo từ hình nhìn ngang."],
"m2": ["뼈 17개를 넣으니 팔다리가 움직여요! 포즈 강의의 자세에 일상 자세를 더해 45가지가 됐어요.", "With 17 bones inside, the limbs move! Poses from our pose lessons plus everyday ones make 45.", "放进 17 根骨头，手脚就能动了！姿势课里的姿势加上日常姿势，一共 45 种。", "骨を17本入れると手足が動きます！ ポーズ講座の姿勢に日常の姿勢を足して45種類です。", "Ichiga 17 ta suyak qoʻysam, qoʻl-oyogʻi harakatlandi! Holat darslaridagilarga kundaliklarini qoʻshib, 45 ta boʻldi.", "Вставил 17 костей, и руки с ногами задвигались! Позы из наших уроков плюс повседневные, всего 45.", "Đặt 17 chiếc xương vào là tay chân cử động! Tư thế trong bài học cộng tư thế hằng ngày thành 45 kiểu."],
"m3": ["예전에 그린 그림 옆에 세우고 같은 자리에 카메라를 놓아 비교했어요. 일부는 눈으로 맞췄고요.", "I stood it beside our earlier pictures with the camera in the same spot. Some I matched by eye.", "我让它站在以前画的图旁边，把镜头放在同样位置来比较。有一部分是用眼睛对的。", "以前描いた絵の隣に立たせ、カメラを同じ位置に置いて比べました。一部は目で合わせました。", "Avvalgi rasmlar yoniga qoʻyib, kamerani oʻsha joyga oʻrnatib solishtirdim. Bir qismini koʻz bilan moslashtirdim.", "Поставил куклу рядом с прежними рисунками, а камеру на то же место, и сравнил. Часть подбирал на глаз.", "Tôi đặt búp bê cạnh tranh cũ, máy quay ở cùng vị trí rồi so sánh. Một số thì canh bằng mắt."],
"m3l": ["원래 그림|인형", "Original picture|Doll", "原图|人偶", "元の絵|人形", "Asl rasm|Qoʻgʻirchoq", "Исходный рисунок|Кукла", "Tranh gốc|Búp bê"],
"m4": ["표정은 내가 도왔지! 표정 그림 24장을 보고 눈, 눈썹, 입의 값을 하나씩 맞췄어.", "I helped with the faces! We looked at 24 expression pictures and matched the eyes, brows and mouth one by one.", "表情是我帮的忙！看着 24 张表情图，一个个对好眼睛、眉毛和嘴的数值。", "表情は私が手伝った！ 24枚の表情の絵を見て、目、眉、口の値を一つずつ合わせたのさ。", "Yuz ifodalarida men yordam berdim! 24 ta rasmga qarab koʻz, qosh va ogʻiz qiymatlarini birma-bir mosladik.", "С лицами помогал я! Смотрели на 24 рисунка и по одному подбирали глаза, брови и рот.", "Phần biểu cảm có tôi giúp! Nhìn 24 bức biểu cảm rồi chỉnh từng giá trị mắt, lông mày, miệng."],
"m5": ["조절한 값마다 짝이 되는 영어 문장을 정해 두었어요. 값을 바꾸면 문장도 따라 바뀌어요.", "Each setting has an English phrase paired with it. Change the setting and the phrase changes too.", "每个数值都配好了对应的英文句子。数值一变，句子也跟着变。", "調整した値ごとに、対になる英語の文を決めておきました。値を変えると文も変わります。", "Har bir qiymatga mos inglizcha ibora biriktirilgan. Qiymat oʻzgarsa, ibora ham oʻzgaradi.", "К каждому значению привязана английская фраза. Меняется значение, меняется и фраза.", "Mỗi giá trị có sẵn một câu tiếng Anh đi kèm. Đổi giá trị thì câu cũng đổi theo."],
"m5l": ["옆 60°|위 20°|전신", "Side 60°|Above 20°|Full body", "侧 60°|上 20°|全身", "横60°|上20°|全身", "Yon 60°|Tepa 20°|Toʻliq boʻy", "Сбоку 60°|Сверху 20°|В полный рост", "Bên 60°|Trên 20°|Toàn thân"],
"m6": ["정말 도움이 될까요? 네 장면을 스물네 장 그려서 인형과 윤곽이 얼마나 겹치는지 쟀어요.", "Does it really help? We made 24 pictures of four scenes and measured how much their outlines overlap the doll.", "真的有用吗？我们把四个场景画了 24 张，量出轮廓和人偶重合多少。", "本当に役立つ？ 4つの場面を24枚描かせ、輪郭が人形とどれだけ重なるか測りました。", "Rostdan foydasi bormi? Toʻrt sahnani 24 marta chizdirib, konturi qoʻgʻirchoqqa qancha mos kelishini oʻlchadik.", "А правда помогает? Сделали 24 рисунка четырёх сцен и измерили, насколько контур совпадает с куклой.", "Có thật sự giúp ích không? Chúng tôi vẽ 24 bức cho bốn cảnh và đo đường viền trùng với búp bê bao nhiêu."],
"m6n": ["글만 준 열두 장 중 여섯 장은 좌우가 반대. 인형을 함께 준 열두 장은 모두 같은 방향", "Text only: 6 of 12 came out mirrored. With the doll: all 12 faced the right way", "只给文字：12 张里有 6 张左右相反。加上人偶：12 张方向全对", "文だけの12枚中6枚は左右が逆。人形も渡した12枚はすべて同じ向き", "Faqat matn: 12 tadan 6 tasi teskari. Qoʻgʻirchoq bilan: 12 tasi ham toʻgʻri tomonda", "Только текст: 6 из 12 зеркальны. С куклой: все 12 повёрнуты верно", "Chỉ câu: 6 trên 12 bức bị ngược trái phải. Có búp bê: cả 12 bức đúng hướng"],
"m7": ["아직 남은 일도 있어요. 네 장면만 해 본 결과라 다른 자세는 다를 수 있고, 각도만 바꾸는 LoRA 문장은 시험하지 못했어요.", "There is still work to do. We tried only four scenes, so other poses may differ, and the LoRA phrases that change only the angle are untested.", "还有没做完的事。只试了四个场景，别的姿势可能不同；只改角度的 LoRA 句子还没测试。", "まだ残っていることもあります。試したのは4場面だけなので、ほかの姿勢では違うかもしれません。角度だけ変えるLoRAの文は未確認です。", "Hali ish bor. Faqat toʻrt sahna sinaldi, boshqa holatlarda farq qilishi mumkin; faqat burchakni oʻzgartiradigan LoRA iboralari sinalmagan.", "Осталась и работа. Проверили только четыре сцены, в других позах может быть иначе, а фразы LoRA для смены ракурса ещё не испытаны.", "Vẫn còn việc phải làm. Mới thử bốn cảnh nên tư thế khác có thể khác, và các câu LoRA chỉ đổi góc thì chưa thử."],
}
CSS = """<style>
.zstrip{display:block;width:100%;height:auto}.zpn .zpr .n{border:0}.zcrew{flex:1;display:grid;grid-template-columns:minmax(0,7fr) minmax(0,9fr);gap:10px 18px;align-items:end;padding:14px 14px 0 10px}.zcrew .zcr{padding:0;gap:0}.zcrew .zcr img{width:33%}.zcrew .b{padding-bottom:12px;text-align:center}.zcrew .b img{border:1px solid #cfccc6;border-radius:6px;background:#fff}
.zmk{display:flex;align-items:center;gap:8px;font-weight:800;font-size:17px;color:var(--a);flex-wrap:wrap}.zpq{background:#fff;border:1px solid #cfccc6;border-radius:8px;padding:10px 12px;font:13px/1.75 ui-monospace,Consolas,monospace;word-break:normal;overflow-wrap:anywhere}.zkey{display:flex;flex-wrap:wrap;gap:5px;font-size:12.5px;font-weight:700}
.zmap{display:grid;grid-template-columns:auto 1fr;gap:7px 10px;align-items:center;font-size:14px;font-weight:700}.zmap code{font:12.5px/1.5 ui-monospace,Consolas,monospace;font-weight:400;border-radius:4px;padding:3px 7px;overflow-wrap:anywhere;word-break:normal}
.zno{position:relative}.zno::after{content:"✕";position:absolute;right:4px;top:0;color:#e03131;font-weight:900;font-size:20px;line-height:1.2;text-shadow:0 0 3px #fff,0 0 3px #fff}.zyes::after{content:"✓";color:#2f9e44}.zno figcaption{display:none}
.zpn .zfg img{aspect-ratio:auto}.zfg{min-width:0}.zq3{grid-template-columns:repeat(3,minmax(0,1fr))}.zsm img.n{max-width:150px;margin:0 auto}.zw7{max-width:640px;min-width:0}.zfg span{overflow-wrap:anywhere}.znote{flex:1;align-self:center;min-width:0;font-weight:700;font-size:17px;line-height:1.5;padding-right:10px}.znote p{margin:0 0 12px;border-left:4px solid #2f9e44;padding-left:12px}.znote p:first-child{border-color:#e03131}
.zpn.w8{grid-column:span 8}@media(max-width:1000px){.zpn.w8{grid-column:span 12}}
@media(max-width:640px){.zcrew{grid-template-columns:1fr}.zcrew .zcr{order:2;max-width:330px;margin:0 auto}.zcrew .b{padding:0}.zmap{grid-template-columns:minmax(0,1fr);gap:3px}.zmap code{margin-bottom:6px}.znote{position:static;font-size:14px}.zar:has(.znote){flex-wrap:wrap}.zar:has(.znote) .zpr{flex:1 1 50%}.znote{flex:1 0 100%;order:-1;padding:0 6px}.zar>.zc{max-width:38%}}
</style>"""

def page(lang):
    k = K.Kit(TXT, lang, "assets/manga"); t, A = k.t, "assets/manga/"
    L = lambda key: t(key).split("|")
    im = lambda n, c="", a="": k.img(A + n + ".webp", c, a)
    def fig(n, cap="", mark="", raw=""):
        return f'<figure class="zfg {mark}">{im(n) if not raw else k.img(raw)}{f"<span>{cap}</span>" if cap else ""}</figure>'
    pr = lambda body, c="": f'<div class="zpr {c}">{body}</div>'
    gpt = f'<small class="zlq">{t("gpt")}</small>'
    chips = ["k-yaw", "k-pitch", "k-dist", "k-pose", "k-face"]
    a2 = '<div class="zslip">' + "".join(f'<i class="k {c}">{x}</i>' for c, x in zip(chips, L("a2l"))) + "</div>"
    w = L("a3l")
    intro = k.board(
        k.pn(1, "w7", "a1", "haru_E20", pr("".join(fig(f"text{i}", "", "zno") for i in (1, 2, 3)) + gpt, "zq3")),
        k.pn(2, "w5", "a2", "sia_E20", pr(a2)),
        k.pn(3, "w4", "a3", "moa_E14", pr(f'{im("cam2","n")}<div class="zmk"><span>{w[0]}</span><span>→</span><span>{w[1]}</span></div>', "zsm")),
        f'<div class="zpn w8 hero"><span class="zk">4</span><div class="zbb">{t("b1")}</div><div class="zcrew"><div class="zcr">{im("doctor_E08")}{im("jupanbot_e16")}{im("fruitfly_e01")}</div><div class="b"><b class="zmk" style="justify-content:center;margin-bottom:6px">{t("b1s")}</b>{im("cast","zstrip")}</div></div></div>',
    )
    EN = [("k-who", "A woman in her early twenties, waist-long wavy ash-beige hair…"), ("k-wear", "a camel open knit cardigan…"), ("k-pose", "sitting upright with knees together, both hands resting on her thighs…"), ("k-face", "a calm neutral face…"), ("k-yaw", "the camera moved 60 degrees toward her right side;"), ("k-pitch", "20 degrees above eye level;"), ("k-dist", "full-body shot")]
    prompt = '<div class="zpq" lang="en">' + " ".join(f'<span class="k {c}">{x}</span>' for c, x in EN) + '</div><div class="zkey">' + "".join(f'<span class="k {c}">{x}</span>' for (c, _), x in zip(EN, L("c4l"))) + "</div>"
    c5 = L("c5l"); c2 = L("c2l")
    use = k.steps(["s1", "s2", "s3", "s4", "s5"]) + k.board(
        k.pn(5, "w6", "c1", "jupanbot_E07", pr("".join(fig("pose_" + p) for p in ("stand", "wave", "chair", "jumpup")), "zq4")),
        k.pn(6, "w6", "c2", "haru_E01", pr("".join(fig(f"cam{i+1}", c2[i]) for i in range(3)), "zq3")),
        k.pn(7, "w5", "c3", "moa_E12", pr("".join(im("face_" + e) for e in ("E01", "E04", "E22")) + "".join(im(f"wear{i}") for i in (1, 3, 4)), "zq3")),
        k.pn(8, "w7", "c4", "sia_E10", pr(prompt)),
        k.pn(9, "w12", "c5", "haru_E12", pr(fig("res_0", c5[0]) + fig("res_b", c5[1], "zno") + fig("res_a", c5[2], "zno zyes") + gpt, "zq3 zw7") + f'<div class="znote">{"".join(f"<p>{x}</p>" for x in re.split(r"(?<=[.。]) *", t("m6n")) if x)}</div>'),
    )
    m5 = L("m5l"); m3 = L("m3l")
    mp = '<div class="zmap">' + "".join(f'<span>{a}</span><code class="k {c}" lang="en">{e}</code>' for a, c, e in zip(m5, ("k-yaw", "k-pitch", "k-dist"), ("Three-quarter view, the camera moved 60 degrees toward her right side", "high-angle camera looking down at her, 20 degrees above eye level", "full-body shot, her whole body from head to toe inside the image"))) + "</div>"
    bars = k.bars([(c5[2], 87, "#2f9e44"), (c5[1], 53, "#e8590c")], 0, 100).replace("<b>87</b>", "<b>87%</b>").replace("<b>53</b>", "<b>53%</b>")
    made = k.board(
        k.pn(1, "", "m1", "fruitfly_E07", pr(im("sheet"))),
        k.pn(2, "", "m2", "fruitfly_e09", pr(im("rig1") + im("rig0"), "zq2")),
        k.pn(3, "", "m3", "fruitfly_E10", pr(fig("", m3[0], raw="scenes/haru/d02.webp") + fig("rig0", m3[1]) + gpt, "zq2")),
        k.pn(4, "w5", "m4", "jupanbot_E12", pr(fig("", m3[0], raw="faces/haru/E04.webp") + fig("haru_E04_doll", m3[1]), "zq2")),
        k.pn(5, "w7", "m5", "fruitfly_e01", pr(mp)),
        k.pn(6, "w7", "m6", "fruitfly_e13", pr(bars)),
        k.pn(7, "w5", "m7", "fruitfly_e23"),
    )
    return K.CSS + CSS + intro + use, made, k.fold("f"), k.guide("moa_E08", "g", ["g1", "g2", "g3"])

def build(lang, off=False):
    f = os.path.join(ROOT, "index.html" if lang == "ko" else f"index.{lang}.html")
    s0 = open(f, encoding="utf-8").read(); s = K.strip(s0)
    if not off:
        top, made, (a, b), guide = page(lang)
        m = re.search(r'<details class="start" open>.*?</details><script>.*?</script>', s, re.S); assert m, f
        s = s[:m.start()] + K.mg(top) + a + K.mg(made) + m[0] + b + K.mg(guide) + s[m.end():]
    if s != s0: open(f, "w", encoding="utf-8").write(s)
if __name__ == "__main__":
    for l in K.LANGS: build(l, "off" in sys.argv[1:])
