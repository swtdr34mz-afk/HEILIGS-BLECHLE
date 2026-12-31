"""The first six harmonics of every recording (dB against the whole note), and the even course they have over the keys of the instrument: dsp/harm.inc.
The player moves every recording onto that course, so two neighbouring keys never differ in warmth only because two microphones did.   python3 harm.py"""
import sys,re,numpy as np;sys.path.insert(0,'tools');import colour as C
NH=6;W=3.5
def har(y,k):
    n=len(y);X=abs(np.fft.rfft(y*np.hanning(n)))**2;f=np.fft.rfftfreq(n,1/48000);f0=440*2**((k-69)/12);t=X[f>25].sum();return [10*np.log10(X[(f>(h-.3)*f0)&(f<(h+.3)*f0)].sum()/t+1e-6) for h in range(1,NH+1)]
if __name__=='__main__':
    s=open('dsp/notes.inc').read();N=C.notes();o=['/* written by tools/harm.py */'];
    for i,X in enumerate(('TPT','TBN','HRN','TUB')):
        x,R=N[i];ends=[float(v) for v in re.findall(r'\{[-0-9.]+f,\d,\d+,\d+,([-0-9.]+)f,',re.search(r'N_'+X+r'\[\] = \{(.*?)\}\};',s,re.S).group(1))]
        H=np.array([har(x[a+5760:a+int(min(e,1.5)*48000)],k) for (k,l,a,m),e in zip(R,ends)]);K=np.array([r[0] for r in R]);L=np.array([r[1] for r in R]);lo,hi=(int(re.search(q+'_'+X+r' = (\d+)',s).group(1)) for q in('LO','HI'))
        # first the outliers out (a recording without its fundamental says nothing about the instrument), then even
        S=np.zeros((hi-lo+1,3,NH))
        for l in range(3):
            for h in range(NH):
                q=L==l;v=H[q,h].copy();kk=K[q];med=np.array([np.median(v[abs(kk-k)<=4]) for k in kk]);w0=np.where(abs(v-med)>6,.15,1.)
                for k in range(lo,hi+1): w=w0*np.exp(-.5*((kk-k)/W)**2);S[k-lo,l,h]=(v*w).sum()/w.sum()
        dev=H-np.array([S[np.clip(int(round(k)),lo,hi)-lo,l] for k,l in zip(K,L)]);print(X,'deviation of the recordings from the course, std per harmonic',dev.std(0).round(1),'lowest fundamental',H[:,0].min().round(0),'worst',dev[:,0].min().round(0))
        o.append(f'static const float H_{X}[][{NH}] = {{'+',\n'.join('{'+','.join('%.1ff'%v for v in r) +'}' for r in H)+'};')
        o.append(f'static const float C_{X}[][3][{NH}] = {{'+',\n'.join('{'+','.join('{'+','.join('%.1ff'%v for v in r)+'}' for r in q)+'}' for q in S)+'};')
        for k in range(lo,hi+1,6): print('  ',k,S[k-lo,1].round(0),S[k-lo,2].round(0))
    open('dsp/harm.inc','w').write('\n'.join(o)+'\n')
