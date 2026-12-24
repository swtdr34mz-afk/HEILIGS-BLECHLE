"""Listening examples, our own music. python3 demos.py [number ...]"""
import sys;from truth import *
R=dict(room=.08,size=.34,stage=.24)
def curve(pts,secs,rate=40):
    t=np.arange(0,secs,1/rate);return t,np.interp(t,[p[0] for p in pts],[p[1] for p in pts])
def solo(notes,inst,b,breath,tail=2.2,start=.25,**k):
    """notes: (beats, key or None, strength, bound to the next one?) ; breath: points (beat, 0..1): the player's own swell"""
    E=[];t=start;rng=np.random.default_rng(len(notes)+inst)
    for n,(d,key,v,bound) in enumerate(notes):
        h=t+(rng.normal()*.007 if n else 0)
        if key is not None: E.append((h,'on',key,v));E.append((t+d*b+(.03 if bound else -.07-.05*d*b*.5),'off',key))
        t+=d*b
    T=t+tail;tt,x=curve([(start+p*b,q) for p,q in breath],T);E+=[(a,'set','expr',c) for a,c in zip(tt,x)]
    q=dict(inst=inst,mono=1,room=0,stage=.0,sag=0,volume=.12,vib=.22,vibHz=5.2,tongue=.5,life=.6);q.update(k);return render(E,T,**q)
def choir(chords,b,breath,parts,start=.3,tail=3.5,wide=1,**k):
    """chords: (beats, keys, strength); parts(key) -> [(inst,pan,gain)...]: every key is a small section, nobody exactly together"""
    E=[];t=start;rng=np.random.default_rng(5)
    for d,keys,v in chords:
        for key in keys:
            for j,(i,pan,g) in enumerate(parts(key)): E.append((t,'on',key,np.clip(v+rng.normal()*.03,.05,1),dict(inst=i,det=(rng.normal()*4.5),late=abs(rng.normal())*.014+(.006*j),pan=float(np.clip(pan*wide,-.95,.95)),g=g)))
            E.append((t+d*b-.05,'off',key))
        t+=d*b
    T=t+tail;tt,x=curve([(start+p*b,q) for p,q in breath],T);E+=[(a,'set','expr',c) for a,c in zip(tt,x)]
    q=dict(mono=0,room=0,stage=0,volume=.06,vib=.12,tongue=.35,life=.6);q.update(k);return render(E,T,**q)
def mix(*xs):
    n=max(len(x) for x,_ in xs);y=np.zeros((n,2),'f4')
    for x,g in xs: y[:len(x)]+=x*g
    return y
def deep(k):
    if k<37: return [(CTB,-.05,1.),(TUB,.12,.8)]
    if k<44: return [(TUB,-.1,.9),(BTB,.25,.75)]
    if k<52: return [(BTB,.45,.7),(EUP,-.35,.8)]
    if k<60: return [(TBN,.55,.6),(HRN,-.5,.8)]
    return [(HRN,-.65,.75),(FLG,.3,.5)]
def d2():
    c=[(4,(26,38,45,53,57),.55),(4,(34,41,50,53,62),.58),(4,(31,43,46,55,58),.6),(4,(33,45,49,52,61),.66),(4,(26,38,50,57,65),.78),(2,(29,41,48,57,64),.8),(2,(28,40,48,55,64),.74),(4,(34,41,50,57,62),.62),(6,(26,38,45,54,57,62),.5)]
    return roomy(choir(c,1.02,[(0,.55),(2,.9),(4,.75),(6,1),(8,.8),(10,1),(13,.8),(17,1),(20,1),(24,.9),(28,.8),(30,.95),(33,.55),(34,.35)],deep,choir=1),room=.32,size=.52,stage=.55)
def d3():
    n=[(1.5,50,.55,1),(.5,53,.55,1),(2,57,.62,1),(1,55,.6,1),(1,53,.55,1),(3,52,.6,0),(1,None,0,0),(1.5,53,.6,1),(.5,57,.6,1),(2,62,.75,1),(1,60,.7,1),(1,57,.65,1),(3.5,58,.72,0),(.5,57,.6,1),(1.5,55,.62,1),(.5,53,.6,1),(1,52,.6,1),(1,49,.65,1),(5,50,.55,0)]
    return roomy(solo(n,TBN,.72,[(0,.9),(3,1),(8,.7),(9,.55),(10,.85),(14,1.1),(18,.9),(20,.8),(24,1),(28,.6),(29.5,.35)],vib=.08,vibHz=4.7,slide=.75),**R)
def d4():
    n=[(2,67,.5,1),(1,72,.6,1),(1,74,.6,1),(3,75,.68,1),(1,74,.6,0),(1.5,72,.6,1),(.5,70,.55,1),(2,67,.55,0),(2,65,.55,1),(1,68,.6,1),(1,72,.65,1),(2,79,.85,1),(1,77,.8,1),(1,75,.75,1),(1.5,74,.72,1),(.5,72,.65,1),(1,71,.65,1),(1,74,.65,1),(5,72,.55,0)]
    return roomy(solo(n,TPT,.70,[(0,.75),(4,1),(8,.8),(12,.7),(16,1),(18,1.12),(22,.9),(24,.8),(28,.5),(29,.35)],vib=.25,vibHz=5.7),**R)
def d5():
    a=[(1,53,.8,0),(.5,53,.7,0),(.5,57,.75,0),(2,60,.9,0),(1,57,.8,0),(1,60,.85,0),(3,65,.97,0),(1,None,0,0),(1.5,64,.6,1),(.5,62,.55,1),(1,60,.55,1),(1,57,.5,1),(2,58,.5,1),(1,55,.45,1),(1,52,.45,1),(4.5,53,.4,0)]
    return roomy(solo(a,HRN,.66,[(0,1),(9,1.05),(10,.9),(12,.95),(16,.8),(20,.55),(22,.4)],vib=0),room=.10,size=.40,stage=.30)
def d6():
    n=[(2,38,.6,1),(1,41,.6,1),(1,43,.62,1),(3,45,.7,0),(1,43,.6,1),(2,41,.6,1),(2,36,.65,1),(4,38,.6,0),(1,34,.7,0),(1,33,.75,0),(2,31,.85,0),(1,29,.85,0),(1,28,.9,0),(6,26,.9,0)]
    a=solo(n[:8],TUB,.7,[(0,.8),(5,1),(8,.8),(12,.9),(16,.5)],vib=.1,tail=.1,air=.6);b=solo(n[8:],CTB,.7,[(0,.9),(6,1),(12,.5)],vib=.05,start=.05,air=.6);return roomy(np.concatenate([a,b]),**R)
def d7():
    n=[(1,58,.45,1),(1,62,.5,1),(3,65,.55,1),(1,63,.5,1),(1,62,.5,1),(1,60,.45,1),(3,62,.5,0),(1,None,0,0),(1,60,.5,1),(1,63,.55,1),(2.5,67,.65,1),(.5,68,.6,1),(1,67,.6,1),(1,65,.55,1),(5,62,.45,0)]
    e=[(2,46,.45,1),(2,50,.45,1),(2,51,.5,1),(2,48,.45,1),(3,46,.5,0),(1,None,0,0),(2,44,.5,1),(2.5,48,.55,1),(1.5,50,.5,1),(1,53,.5,1),(5,46,.42,0)]
    br=[(0,.8),(3,1),(8,.8),(11,.6),(12,.85),(16,1.05),(20,.8),(23,.4)]
    return roomy(mix((solo(n,FLG,.82,br,vib=.2),1),(solo(e,EUP,.82,br,vib=.2),.9)),**R)
def d8():
    # from a whisper to the full blare
    def full(k): return [(CTB,0,1.),(TUB,.1,.8)] if k<37 else [(TUB,-.1,.8),(BTB,.3,.8)] if k<46 else [(TBN,.4,.75),(TBN,.6,.65)] if k<56 else [(HRN,-.4,.9),(HRN,-.65,.8)] if k<64 else [(TPT,-.15,.62),(TPT,-.3,.55)]
    c=[(8,(26,38,45,50,57,62,65,69),.95),(4,(34,41,46,53,58,62,65,70),.95),(2,(29,41,45,53,60,65,69,72),.97),(2,(28,40,48,55,60,64,67,72),.97),(7,(26,38,45,50,57,62,66,69,74),1.)]
    x=choir(c,.62,[(0,.12),(3,.22),(7.6,1),(8,.95),(12,.95),(16,1.02),(17,.45),(22,1.08),(23,1.)],full,stage=.9,wide=1.5,vib=.05,tongue=.5,life=.7)
    s=[(.5,50,.9),(.25,50,.8),(.25,50,.85),(.5,57,.95),(.5,55,.85),(.5,53,.9),(.5,52,.85),(1.0,50,1.)]
    E=[];t=.2
    for r in range(2):
        for d,k,v in s:
            for i,o,pan,g in((TPT,24,-.35,.5),(TPT,19 if k!=50 else 24,-.1,.4),(TBN,12,.35,.6),(BTB,0,.5,.7),(TUB,-12,0,.8)): E+=[(t+abs(np.random.default_rng(int(t*1000)+i).normal())*.006,'on',k+o,v,dict(inst=i,pan=float(np.clip(pan*1.7,-.95,.95)),g=g,det=np.random.default_rng(i*7+o).normal()*5))]+[(t+d*.52-.03,'off',k+o,i)]
            t+=d*.52
    h=render(E,t+.3,mono=0,room=0,stage=.9,volume=.06,vib=0,tongue=.55,life=.7);return roomy(np.concatenate([h,x]),room=.20,size=.48,stage=.34)
def d9():
    n=[(1,70,.6,1),(.5,72,.6,1),(.5,75,.65,1),(2,77,.7,0),(.5,None,0,0),(.5,79,.7,1),(.5,77,.65,1),(.5,75,.6,1),(1,72,.6,1),(2.5,70,.6,0),(.5,None,0,0)]
    br=[(0,.9),(3,1),(9,.7)];z=[solo(n,TPT,.6,br,mute=m,vib=.22,tail=.4) for m in(0,2,1)];n2=[(d,k-19 if k else None,v,b) for d,k,v,b in n];z.append(solo(n2,TBN,.6,br,mute=2,vib=.2));return roomy(np.concatenate(z),**R)
D={2:('2 Tiefer Blechchor',d2),3:('V5 3 Posaune solo',d3),4:('V5 4 Trompete solo',d4),5:('V5 5 Waldhorn',d5),6:('V5 6 Tuba und Kontrabasstuba',d6),7:('V5 7 Fluegelhorn und Euphonium',d7),8:('V5 8 Volle Wucht',d8),9:('V5 9 Daempfer',d9)}
if __name__=='__main__':
    for k in [int(a) for a in sys.argv[1:]] or D: x=D[k][1]();save(x,D[k][0])
