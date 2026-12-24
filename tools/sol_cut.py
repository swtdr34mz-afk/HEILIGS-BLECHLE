exec(open('/tmp/smp.py').read())
NN={n:i for i,n in enumerate(['C','C#','D','D#','E','F','F#','G','G#','A','A#','B'])}
def one(p,lo,hi):
    m=re.search(r'-ord-([A-G]#?)(\d)-(pp|mf|ff)-(.*)\.wav',p)
    if not m: return None
    key=NN[m[1]]+12*(int(m[2])+1);x=rd(p);x=x-x.mean();g=np.sqrt(np.convolve(x**2,np.ones(480)/480,'same'));t=np.percentile(g,85);i=max(0,int(np.argmax(g>t*.10))-480);x=x[i:];g=g[i:];w=4096 if key>45 else 8192;f_=440*2**((key-69)/12);P=[]
    for q in np.arange(.2,len(x)/48000-.4,.1):
        a,_=f0(x[int(q*48000):int(q*48000)+w],f_*.9,f_*1.1)
        if a>0: P.append(a)
    if len(P)<4: return None
    f=np.median(P);end=np.where(g>t*.35)[0].max()/48000;c=abs(np.fft.rfft(x[7200:7200+16384]*np.hanning(16384),16384))**2 if len(x)>24000 else None
    if c is None: return None
    fr=np.fft.rfftfreq(16384,1/48000);rms=x[4800:int(min(end,1.)*48000)].std();return dict(k=69+12*np.log2(f/440),x=x/rms,end=end,cen=(c*fr).sum()/c.sum()/f,name=f"sol.{m[3]}.{key}"+('R' if 'R' in m[4] else ''),sd=np.std(12*np.log2(np.array(P)/f)),vib=False,lay=m[3],db=20*np.log10(rms),R='R' in m[4],key=key)
if __name__=='__main__':
    for d,n in(('Trombone','TBN'),('Horn','HRN'),('Bass_Tuba','TUB'),('Trumpet_C','TPT')):
        L=[one(p,0,0) for p in sorted(glob.glob(f'/home/claude/ref/tinysol/Brass/{d}/ordinario/*.wav')) if not p.split('/')[-1].startswith('.')];L=[s for s in L if s];pickle.dump(L,open(f'/tmp/sol_{n}.pkl','wb'));ks=sorted({s['key'] for s in L})
        print(d,len(L),'keys',ks[0],ks[-1],'missing',[k for k in range(ks[0],ks[-1]) if k not in ks],'resampled',sum(s['R'] for s in L),'cents',np.percentile([100*(s['k']-s['key']) for s in L],[5,50,95]).round(),'length',np.percentile([s['end'] for s in L],[5,50,95]).round(1),{l:(sum(s['lay']==l for s in L),int(np.median([s['cen']*440*2**((s['k']-69)/12) for s in L if s['lay']==l])),round(np.median([s['db'] for s in L if s['lay']==l]))) for l in('pp','mf','ff')})
