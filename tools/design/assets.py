"""Turns the renders into the plugin's pictures.   python3 assets.py RENDERDIR ../../res/gui"""
import sys, random, json
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as nd
src,out=sys.argv[1:3]; K=2; X0,Y0,WW,HH=50,44,1400,576
def jpg(im,n,q=90): im.save(f'{out}/{n}.jpg',quality=q,subsampling=0)
panel=Image.open(f'{src}/panel.png').convert('RGB'); assert panel.size==(1500*K,960*K)
# traces of use on the deck only, never over a part: dust and a few hair-thin scratches
random.seed(11); wear=Image.new('L',panel.size,0); d=ImageDraw.Draw(wear); PX=lambda i:50+1400/12*(i+.5)
free=lambda x,y: not any(abs(x-PX(i))<62 and 748<y<908 for i in range(12)) and abs(y-734)>12
n=0
while n<150:
    x,y=random.uniform(52,1448),random.uniform(710,936)
    if not free(x,y): continue
    r=random.choice((.5,.5,.6,.8,1.1)); d.ellipse((x*K-r,y*K-r,x*K+r,y*K+r),fill=random.randint(40,120)); n+=1
n=0
while n<8:
    x,y=random.uniform(70,1400),random.uniform(912,934); L=random.uniform(12,46); a=random.uniform(-.2,.2)
    if free(x,y) and free(x+L,y): d.line((x*K,y*K,(x+L)*K,(y+a*L)*K),fill=random.randint(24,46),width=1); n+=1
wear=wear.filter(ImageFilter.GaussianBlur(.6)); panel=Image.composite(Image.new('RGB',panel.size,(196,186,172)),panel,wear.point(lambda v:int(v*.75)))
# the window: every state gets the frame's corners and the shadow of the frame
box=(X0*K,Y0*K,(X0+WW)*K,(Y0+HH)*K); frame=panel.crop(box)
m=Image.new('L',(WW*K*2,HH*K*2),0); ImageDraw.Draw(m).rounded_rectangle((2*K*2,2*K*2,(WW-2)*K*2,(HH-2)*K*2),11*K*2,fill=255); m=m.resize((WW*K,HH*K),Image.LANCZOS)
yy=np.arange(HH*K)[:,None]/K; xx=np.arange(WW*K)[None]/K
sh=(1-.60*np.exp(-yy/12))*(1-.50*np.exp(-xx/9))*(1-.35*np.exp(-(WW-xx)/9))*(1-.30*np.exp(-(HH-yy)/8))
rest=None
for f,n in enumerate(('open','half','closed')):
    a=np.asarray(Image.open(f'{src}/winds_{n}.png').convert('RGB')).astype(np.int16)
    if f==0: rest=a
    else:       # what does not move is the same picture in every state: nothing may flicker
        d=np.abs(a-rest).max(2); w=Image.fromarray(((d>16)*255).astype('uint8')).filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(2)); w=np.asarray(w)[...,None]/255.; a=a*w+rest*(1-w)
    jpg(Image.composite(Image.fromarray((a*sh[...,None]).clip(0,255).astype('uint8')),frame,m),f'winds{f}',89)
jpg(panel,'panel',91)
# whose light falls where: the instruments, and the velvet with the dandelion; nine soft masks in three pictures (half size)
ids=np.rint(np.asarray(Image.open(f'{src}/winds_ids.png').convert('L'))/25.5).astype(int); print('ids',np.unique(ids)); lab=np.where(ids==0,9,ids)      # the velvet keeps its own light, with the dandelion
big=nd.maximum_filter(np.where(ids==9,0,ids),3); lab=np.where((lab==9)&(big>0)&(ids!=9),big,lab)
M=[nd.gaussian_filter((lab==i+1).astype(float),.7) for i in range(9)]
for k in range(3): Image.fromarray(np.stack([(x*255).round().astype('uint8') for x in M[3*k:3*k+3]],2)).save(f'{out}/who{k}.png')
# sprites: colour and one alpha; the shadow runs out before the picture's edge
def sprite(im,edge=.22):
    a=np.asarray(im.convert('RGBA')).astype(float); h,w=a.shape[:2]; r=np.hypot(np.arange(w)[None]-w/2+.5,np.arange(h)[:,None]-h/2+.5)/(w/2); fade=np.clip((.99-r)/edge,0,1); al=a[...,3]
    al=np.where(al>=235,al,np.clip((al-5)*1.02,0,255)*fade); return Image.fromarray(np.where(al[...,None]>8,a[...,:3],0).astype('uint8')),Image.fromarray(al.astype('uint8'))
F=[sprite(Image.open(f'{src}/knob{k:02d}.png')) for k in range(96)]; w=F[0][0].size[0]
s=Image.new('RGB',(12*w,8*w))
for k,(c,_) in enumerate(F): s.paste(c,(k%12*w,k//12*w))
jpg(s,'knobs',90); F[0][1].save(f'{out}/knobs_alpha.png')
s=Image.new('RGBA',(12*160,160))
for k in range(12): s.paste(Image.open(f'{src}/seed{k:02d}.png'),(k*160,0))
s.save(f'{out}/seeds.png')
# where the keys are (panel units of the window)
K_=json.load(open(f'{src}/keys.json'))['keys']; N=['FLUTE','ALTO','BASS','CALTO','CONTRA','OBOE','COR','BASSOON']
with open(f'{out}/../../src/Keys.h','w') as f:
    f.write('/* made by tools/design/assets.py: where the keys sit in the window, left to right */\n#pragma once\nstruct KeyRow { int n; float x[14]; };\nstatic const KeyRow KEYROW[8] = {\n')
    for n in N: x=[round((k[0]+7)*100,1) for k in K_[n]]; f.write('    { %d, { %s } },\n'%(len(x),', '.join('%.1ff'%v for v in x)))
    f.write('};\n')
