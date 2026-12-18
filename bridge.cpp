// SPDX-License-Identifier: AGPL-3.0-or-later
#include "app/engine.h"
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstring>
#include <dlfcn.h>
using namespace std;
using namespace ens;
using namespace ens::app;
static const char* names[]={
#include "names.inc"
};
static_assert(size(names)==180);
static void anchor(){}
struct Library{
 ts::RomSet r;
 const char* missing=nullptr;
 Library(){
  Dl_info info{};dladdr((void*)anchor,&info);
  string path=info.dli_fname?info.dli_fname:"";
  path=path.substr(0,path.rfind('/'))+"/../Resources/roms/";
  auto load=[&](vector<uint8_t>& b,const char* f,int n,unsigned crc,const char* hint){
   if(missing)return;
   missing=hint;
   FILE* file=fopen((path+f).c_str(),"rb");
   if(!file)return;
   b.resize(n);
   bool ok=fread(b.data(),1,n,file)==size_t(n)&&fgetc(file)==EOF;fclose(file);
   if(!ok)return;
   unsigned c=~0u;
   for(auto x:b){c^=x;for(int i=0;i<8;i++)c=(c>>1)^((c&1)?0xedb88320u:0);}
   if(~c==crc)missing=nullptr;
  };
  load(r.osHigh,"os/ts12_310h.bin",262144,0x99823433,"Add OS High");
  load(r.osLow,"os/ts12_310l.bin",524288,0x7e64a659,"Add OS Low");
  load(r.u41,"waves/901401_u41.bin",2097152,0xf98f2085,"Add U41");
  load(r.u43,"waves/901301_u43.bin",1048576,0xce864565,"Add U43");
  load(r.u45,"waves/901402_u45.bin",2097152,0x9dfc4dda,"Add U45");
  load(r.u46,"waves/901302_u46.bin",1048576,0xba5a9a95,"Add U46");
 }
};
static const Library& lib(){static Library l;return l;}
struct Voice {
 unique_ptr<Engine> e;
 double rate=48000;
 int shift=0,vel=100,program=-1,delay=0,quiet=0;
 int keys[128]{};
 bool pedal=false;
 float gain=1,pan=0,width=1,hi=0,lo=1,hp[2]{},lp[2]{},aux[2][512]{};
 uint8_t pending[512][3]{};
 int np=0;
 void prepare(double sr){
  if(lib().missing)return;
  rate=sr;
  bool cold=!e;
  string err;
  if(cold)e=Engine::create(lib().r,err,false,false,ts::Model::Ts12);
  if(!e)return;
  e->prepare(rate,512);
  if(cold){
   float l[512],r[512];
   for(int i=0;i<int(rate*5.4);i+=512)e->render(l,r,aux[0],aux[1],512);
  }
 }
 void send(const uint8_t* m){
  if(e)e->midi(0,m,m[0]==208?2:3);
 }
 void event(const uint8_t* m){
  if(delay&&np<512)memcpy(pending[np++],m,3);
  else send(m);
 }
 void stop(){
  for(int i=0;i<128;i++)if(keys[i]){
   uint8_t off[]={128,uint8_t(keys[i]-1),64};send(off);keys[i]=0;
  }
  uint8_t sustain[]={176,64,0};send(sustain);
  np=0;pedal=false;
 }
 void render(float* l,float* r,int n){
  while(n){
   int len=min(n,512);
   if(!e||quiet>rate*2){fill_n(l,n,0.f);fill_n(r,n,0.f);return;}
   if(delay)len=min(delay,len);
   e->render(l,r,aux[0],aux[1],len);
   float peak=0;
   for(int i=0;i<len;i++){
    float a=l[i]+aux[0][i],b=r[i]+aux[1][i];
    peak=max(peak,max(abs(a),abs(b)));
    float x=(a+b)*.5f,y=(a-b)*(.5f*width);
    float v[2]={x+y,x-y};
    for(int k=0;k<2;k++){
     if(hi>0){hp[k]+=hi*(v[k]-hp[k]);v[k]-=hp[k];}
     lp[k]+=lo*(v[k]-lp[k]);
    }
    l[i]=gain*(1-max(0.f,pan))*lp[0];r[i]=gain*(1+min(0.f,pan))*lp[1];
   }
   if(delay){
    delay-=len;
    if(!delay){for(int i=0;i<np;i++)send(pending[i]);np=0;}
   }
   if(peak<.0005f&&!pedal&&!delay&&none_of(begin(keys),end(keys),[](int v){return v!=0;}))quiet+=len;
   else quiet=0;
   l+=len;r+=len;n-=len;
  }
 }
};
extern "C" {
int ts_banks(){return lib().missing?0:3;}
int ts_count(){return ts_banks()*60;}
int ts_start(int b){return clamp(b,0,ts_banks())*60;}
const char* ts_missing(){return lib().missing;}
const char* ts_name(int i){return i>=0&&i<180?names[i]:"";}
const char* ts_bank_name(int b){return b==0?"R2":b==1?"R3":"R4";}
Voice* ts_new(){return new Voice;}
void ts_drop(Voice* s){delete s;}
void ts_newrate(Voice* s,double r){s->prepare(clamp(r,8000.,192000.));}
void ts_choose(Voice* s,int p){
 if(!s->e||s->program==p)return;
 s->quiet=0;
 if(s->program>=0)s->stop();
 s->program=p;
 uint8_t msg[]={176,0,0,32,uint8_t(2+p/60),192,uint8_t(p%60)};
 s->e->midi(0,msg,7);
 s->delay=int(.085*s->rate);
}
void ts_set(Voice* s,int id,int x){
 switch(id){
 case 2:s->gain=powf(10,x/20.f);break;
 case 8:s->shift=x;break;
 case 9:s->vel=x;break;
 case 10:case 11:if(s->e)s->e->post({Event::Kind::PatchSelect,uint8_t(id-10),x!=0,0});break;
 case 12:s->hi=x?1-exp(-6.283185*20*pow(100.,x*.01)/s->rate):0;break;
 case 13:s->lo=x?1-exp(-6.283185*20000*pow(.01,x*.01)/s->rate):1;break;
 case 14:s->pan=x*.01f;break;
 case 15:s->width=x*.01f;break;
 case 16:if(s->e){
  auto& board=s->e->machine().board();
  if(board.dry!=(x==0)){
   board.clearDram();
   board.dry=x==0;
  }
 }break;
 }
}
void ts_midi(Voice* s,const uint8_t* m){
 if(!s->e)return;
 s->quiet=0;
 uint8_t b[]={m[0],uint8_t(m[1]&127),uint8_t(m[2]&127)};
 int& key=s->keys[b[1]];
 if(b[0]==144){
  if(key){uint8_t off[]={128,uint8_t(key-1),64};s->event(off);}
  key=clamp(b[1]+s->shift,0,127)+1;
  b[1]=key-1;b[2]=clamp(b[2]*s->vel/100,1,127);
 }else if(b[0]==128){if(!key)return;b[1]=key-1;key=0;b[2]=64;}
 else if(b[0]==160){b[0]=208;b[1]=b[2];}
 else if(b[0]==176&&b[1]==64)s->pedal=b[2]>=64;
 else if(b[0]==176&&b[1]==123){s->stop();return;}
 s->event(b);
}
void ts_render(Voice* s,float* l,float* r,int n){s->render(l,r,n);}
}
// Zig's glibc cross-link omits crtbeginS's .fini_array hook. Run only
// this DSO's registered C++ destructors before dlclose unmaps their code.
#if defined(__linux__) && defined(__GLIBC__)
extern "C" void* __dso_handle;
extern "C" void __cxa_finalize(void*);
__attribute__((destructor)) static void finalize_soniqts12_module() {
    __cxa_finalize(&__dso_handle);
}
#endif
