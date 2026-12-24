#include "../dsp/lips.h"
using namespace hb;
/* P: 13 numbers of Make; keys per ms: ground (MIDI), lip frequency Hz, breath Pa, loss */
static int AIM=0;static float HOLD=0;extern "C" void aim(int n,float h){AIM=n;HOLD=h;}
extern "C" void play(const float*P,int n,const float*ground,const float*lip,const float*breath,const float*loss,float turb,float*out,float*mouth,int seed){lips::Voice v;lips::Make m;std::memcpy(&m,P,sizeof m);v.k=m;v.init(48000);v.r.s=77+seed*991;v.turb=turb;v.aim=AIM;v.hold=HOLD;int c=0;float br=0;for(int i=0;i<n;++i){int j=i/48;if(i%16==0){v.tube(ground[j]+(ground[j+1]-ground[j])*(i%48)/48.f,loss[j]);}float f=lip[j]+(lip[j+1]-lip[j])*(i%48)/48.f;v.wl=TAU*f;float b=breath[j]+(breath[j+1]-breath[j])*(i%48)/48.f;float s=0;for(int o=0;o<lips::OS;++o){br=b;float w=v.bell(v.tick(br));s+=w;}out[i]=s/lips::OS;mouth[i]=v.p;(void)c;}}
