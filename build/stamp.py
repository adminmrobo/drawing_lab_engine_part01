"""올리기 직전에 저장소 첫 폴더에서 돌린다: python3 build/stamp.py
index*.html의 스크립트 주소 끝에 판 번호(?v=)를 붙인다. 파일이 하나라도 바뀌면 번호가 바뀌어,
브라우저에 남은 옛 파일과 새 파일이 섞이지 않는다. i18n.py를 돌리기 전에는 python3 build/stamp.py off"""
import glob,hashlib,re,sys
h=hashlib.md5()
for f in sorted(glob.glob('*.js')+glob.glob('l/*/*.js')+glob.glob('tex/*')+glob.glob('parts/*')):h.update(open(f,'rb').read())
v='' if sys.argv[1:]==['off'] else '?v='+h.hexdigest()[:8]
for f in glob.glob('index*.html'):
    s=open(f).read();open(f,'w').write(re.sub(r'(<script src="[^":?]+\.js)(\?v=\w+)?"',lambda m:m[1]+v+'"',s))
print(v or 'off')
