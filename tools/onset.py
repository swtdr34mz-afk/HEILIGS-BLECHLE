"""dsp/onset.inc: how each packed note begins: its pitch (cents beside the note) and its strength (dB below full), every 12.5 ms: the pitch for 1.6 s, the strength for .8 s.
The player uses it to bring low and high notes into tune in the same time.   python3 onset.py   (needs only res/notes and dsp/notes.inc)"""
import re,numpy as np,soundfile as sf,os
H=os.path.dirname(os.path.abspath(__file__));src=open(H+'/../dsp/notes.inc').read();out=['/* written by tools/onset.py */','struct Onset { signed char c[128], l[64]; };'];R=48000;S=600
for n in('TPT','TBN','HRN','TUB'):
    x=sf.read(f'{H}/../res/notes/{n.lower()}.ogg')[0];b=src[src.index('N_%s[] = {'%n):];b=b[:b.index('};')];rows=[]
    for k,_,st,ln,end,g in re.findall(r'\{([\d.]+)f,(\d),(\d+),(\d+),([\d.]+)f,([\d.]+)f,\{',b):
        k=float(k);f=440*2**((k-69)/12);y=x[int(st):int(st)+int(ln)];W=int(np.clip(3.2*R/f,900,2600));w=np.hanning(W);t=np.arange(W)/R;y=np.concatenate([np.zeros(W//2),y]);m=min(130,(len(y)-W)//S);P=np.zeros((m,5),complex);Q=np.zeros((m,5),complex);d=48
        for i in range(m):
            for h in range(5): e=np.exp(-2j*np.pi*f*(h+1)*t)*w;P[i,h]=(y[i*S:i*S+W]*e).sum();q=y[i*S+d:i*S+d+W];Q[i,h]=(q*e[:len(q)]).sum()
        h=np.arange(1,6);df=np.angle(Q*np.conj(P)*np.exp(-2j*np.pi*f*h*d/R))/(2*np.pi*d/R);a=abs(P)**2;c=1200*np.log2(np.clip(1+df/h/f,.8,1.25));c=(c*a).sum(1)/(a.sum(1)+1e-15);l=10*np.log10(a.sum(1)+1e-15);l-=np.median(l[24:64]);ok=(l>-22)&(abs(c)<140);i=np.where(ok)[0];c=np.interp(np.arange(m),i,c[i]);c=np.convolve(np.pad(c,1,'edge'),[.25,.5,.25],'valid');c=np.pad(c,(0,128),'edge')[:128];u=np.clip((np.arange(128)-112)/15,0,1);c=c*(1-u)+np.median(c[96:])*u;l=np.pad(l,(0,64),'edge')[:64]
        rows.append('{{%s},{%s}}'%(','.join(str(int(round(v))) for v in np.clip(c,-120,120)),','.join(str(int(round(v))) for v in np.clip(l,-60,20))))
    out.append('static const Onset O_%s[] = {'%n+',\n'.join(rows)+'};')
open(H+'/../dsp/onset.inc','w').write('\n'.join(out)+'\n')
