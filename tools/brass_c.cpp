#include "../dsp/brass.h"
using namespace hb;
extern "C"{void*mk(){auto*e=new Brass;e->prepare(48000);return e;}void del(void*e){delete(Brass*)e;}
void st(void*e,int i,float x){auto&p=*(Brass*)e;auto&s=p.s;switch(i){case 0:s.inst=(int)x;break;case 1:s.mute=(int)x;break;case 2:s.metal=x;break;case 3:s.tongue=x;break;case 4:s.vib=x;break;case 5:s.vibHz=x;break;case 6:s.life=x;break;case 7:s.air=x;break;case 8:s.slide=x;break;case 9:s.room=x;break;case 10:s.size=x;break;case 11:s.volume=x;break;case 12:s.mono=x>.5f;break;case 13:p.expr=x;break;case 14:p.push=x;break;case 15:p.bendAll=x;break;case 16:s.cleanUp=x;break;case 17:s.sag=x;break;case 18:s.stage=x;break;case 19:s.choir=x>.5f;break;case 20:s.knock=x;break;}}
void on(void*e,int k,float v,int in,float det,float late,float pan,float g){((Brass*)e)->noteOn(k,v,in,1,det,late,pan,g);}void off(void*e,int k,int in){((Brass*)e)->noteOff(k,in);}
void run(void*e,float*L,float*R,int n){((Brass*)e)->render(L,R,n);}
/* the same room for real recordings (only for comparing) */
void roomy(void*e,float*L,float*R,int n){auto&p=*(Brass*)e;p.rev.set(p.sr,p.s.size,.25f,.5f,.30f);float d=std::cos(p.s.room*PI/2),w=std::sin(p.s.room*PI/2);for(int i=0;i<n;++i){float x[2]={L[i],R[i]},y[2],a,b;p.stage.run(x,y);float l=x[0]+p.s.stage*y[0],r=x[1]+p.s.stage*y[1];p.rev.run(l,r,a,b,1);L[i]=l*d+a*w;R[i]=r*d+b*w;}}}
