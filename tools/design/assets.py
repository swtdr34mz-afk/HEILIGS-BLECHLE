"""Turns the renders into the plugin's pictures.   python3 assets.py RENDERDIR ../../res/gui"""
import sys, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
src,out=sys.argv[1:3]; K=2; X0,Y0,WW,HH=50,44,1400,576
def jpg(im,n,q=90): im.save(f'{out}/{n}.jpg',quality=q,subsampling=0)
panel=Image.open(f'{src}/panel.png').convert('RGB'); assert panel.size==(1500*K,960*K)
# traces of use on the deck only, never over a part: dust and a few hair-thin scratches
random.seed(11); wear=Image.new('L',panel.size,0); d=ImageDraw.Draw(wear); PX=lambda i:50+1400/12*(i+.5)
free=lambda x,y: not any(abs(x-PX(i))<62 and 748<y<908 for i in range(12)) and abs(y-734)>12
n=0
while n<130:
    x,y=random.uniform(52,1448),random.uniform(710,936)
    if not free(x,y): continue
    r=random.choice((.5,.5,.6,.8,1.0)); d.ellipse((x*K-r,y*K-r,x*K+r,y*K+r),fill=random.randint(30,95)); n+=1
n=0
while n<8:
    x,y=random.uniform(70,1400),random.uniform(912,934); L=random.uniform(12,46); a=random.uniform(-.2,.2)
    if free(x,y) and free(x+L,y): d.line((x*K,y*K,(x+L)*K,(y+a*L)*K),fill=random.randint(20,38),width=1); n+=1
wear=wear.filter(ImageFilter.GaussianBlur(.6)); panel=Image.composite(Image.new('RGB',panel.size,(170,172,180)),panel,wear.point(lambda v:int(v*.75)))
box=(X0*K,Y0*K,(X0+WW)*K,(Y0+HH)*K); frame=panel.crop(box)
m=Image.new('L',(WW*K*2,HH*K*2),0); ImageDraw.Draw(m).rounded_rectangle((2*K*2,2*K*2,(WW-2)*K*2,(HH-2)*K*2),11*K*2,fill=255); m=m.resize((WW*K,HH*K),Image.LANCZOS)
yy=np.arange(HH*K)[:,None]/K; xx=np.arange(WW*K)[None]/K; sh=(1-.60*np.exp(-yy/12))*(1-.50*np.exp(-xx/9))*(1-.35*np.exp(-(WW-xx)/9))*(1-.30*np.exp(-(HH-yy)/8))
a=np.asarray(Image.open(f'{src}/night.png').convert('RGB')).astype(float); jpg(Image.composite(Image.fromarray((a*sh[...,None]).clip(0,255).astype('uint8')),frame,m),'night',90); jpg(panel,'panel',91)
def sprite(im,edge=.22):
    a=np.asarray(im.convert('RGBA')).astype(float); h,w=a.shape[:2]; r=np.hypot(np.arange(w)[None]-w/2+.5,np.arange(h)[:,None]-h/2+.5)/(w/2); fade=np.clip((.99-r)/edge,0,1); al=a[...,3]
    al=np.where(al>=235,al,np.clip((al-5)*1.02,0,255)*fade); return Image.fromarray(np.where(al[...,None]>8,a[...,:3],0).astype('uint8')),Image.fromarray(al.astype('uint8'))
F=[sprite(Image.open(f'{src}/knob{k:02d}.png')) for k in range(96)]; w=F[0][0].size[0]; s=Image.new('RGB',(12*w,8*w))
for k,(c,_) in enumerate(F): s.paste(c,(k%12*w,k//12*w))
jpg(s,'knobs',90); F[0][1].save(f'{out}/knobs_alpha.png')
# the mixer: the same frame around it, the faders' caps in one strip
a=np.asarray(Image.open(f'{src}/mixer.png').convert('RGB')).astype(float); jpg(Image.composite(Image.fromarray((a*sh[...,None]).clip(0,255).astype('uint8')),frame,m),'mixer',90)
s=Image.new('RGBA',(4*260,260))
for k in range(4): c,al=sprite(Image.open(f'{src}/cap{k}.png')); c=c.convert('RGBA'); c.putalpha(al); s.paste(c,(k*260,0))
s.save(f'{out}/caps.png')
