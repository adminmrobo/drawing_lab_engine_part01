"""평소 하루 시트(앞·뒤)와 인형 윤곽 겹쳐 보기"""
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as N
Z=np.load('haru.npz');o=Image.open('/home/claude/ext_ab/img_maker_lab/refs/base/haru_shorts_sheet.png').convert('RGB');A=np.array(o).astype(int);K=5.73
out=Image.new('RGB',(1000,1000),'white');sil=Image.new('RGBA',(1000,1000),(0,0,0,0))
for i,(cx,sg) in enumerate(((364.5,1),(1169.5,-1))):
    m=Image.new('L',(500,1000));d=ImageDraw.Draw(m)
    for k in('body','head','hand','foot','tee','shorts'):
        v=Z[k+'_v'];p=np.stack([250+sg*v[:,0]*K,970-v[:,1]*K],1)
        for t in Z[k+'_t']:d.polygon([tuple(p[j]) for j in t],fill=255,outline=255)
    x0=int(cx-250);out.paste(o.crop((x0,0,x0+500,1000)),(i*500,0));q=Image.new('RGBA',(500,1000),(217,79,114,255));sil.paste(q,(i*500,0),m)
    a=A[:,x0:x0+500];ink=a.sum(2)<735;ink[970:982]=0;l,n=N.label(~N.binary_closing(ink,iterations=1));e=set(np.unique(np.r_[l[0],l[:,0],l[:,-1]]))-{0};s=~np.isin(l,list(e));M=np.array(m)>0;r=slice(565,955);print('앞뒤'[i],'다리 겹침',round((s[r]&M[r]).sum()/(s[r]|M[r]).sum()*100,1))
out.save('sheet.webp',quality=88);sil.save('doll_sil.webp',lossless=True);b=out.convert('RGBA');t=sil.copy();t.putalpha(t.split()[3].point(lambda v:v*.5));b.alpha_composite(t);b.convert('RGB').save('/tmp/over.png')
