// Linux test driver for the real pet logic. OS calls are mocked, including the clock.
#include <stdio.h>
#include <assert.h>
#include <string.h>
#include "pet.c"
static H noop(){return 1;}
#include "mocks.h"
static U buf[Width*Height];
static Point mouse;
static H ms=10000;
static H clockmock(){return ms;}
static H pos(Point* p){*p=mouse;return 1;}
static Input packet;
static H raw(H h,U command,Input *out,U *size,U header){
 assert(header==24&&*size==40&&command==0x10000003);
 *out=packet;return sizeof packet;
}
static void key(int vk){packet=(Input){.type=1,.message=0x100,.key=vk};typing(0);}
static H area(H h,Monitor* m){m->work=(Rect){0,0,1920,1080};return 1;}
static H zero(){return 0;}
static void *ctx,*surface;
extern void* cairo_image_surface_create_for_data(unsigned char*,int,int,int,int);
extern void* cairo_create(void*);
extern void cairo_set_source_rgb(void*,double,double,double),cairo_select_font_face(void*,char*,int,int),cairo_set_font_size(void*,double),cairo_text_extents(void*,char*,double*),cairo_move_to(void*,double,double),cairo_show_text(void*,char*),cairo_surface_flush(void*),cairo_surface_mark_dirty(void*);
extern int cairo_surface_write_to_png(void*,char*);
static H color(H h,U v){cairo_set_source_rgb(ctx,(v&255)/255.,(v>>8&255)/255.,(v>>16&255)/255.);return 1;}
static char str[128];
static H measure(H h,W* w,int n,Point* p){
 for(int i=0;i<n;i++)str[i]=w[i];
 str[n]=0;double e[6];cairo_text_extents(ctx,str,e);p->x=e[4];p->y=18;return 1;
}
static H show(H h,int x,int y,W*w,int n){
 cairo_surface_mark_dirty(surface);cairo_move_to(ctx,x,y+14);cairo_show_text(ctx,str);cairo_surface_flush(surface);return 1;
}
static void snap(char* file){paint();cairo_surface_mark_dirty(surface);assert(!cairo_surface_write_to_png(surface,file));}
static void advance(int n){ms+=n;tick();}
static void click(int x,int y){int p=x+(y<<16);proc(0,0x201,0,p);proc(0,0x202,0,p);}
static H mockDib(H device,const Bitmap* info,U usage,U** dest,H section,U offset){
 assert(device==123 && usage==0 && section==0 && offset==0);
 assert(info->size==40 && info->w==400 && info->h==-350 && info->bits==32 && info->planes==1);
 assert(info->rest[0]==0 && info->rest[1]==560000);
 *dest=buf;return 42;
}
static Time wall=1440*100ULL+1439;
static int plays,stops,failSound;
static H filetime(W *t,Time *out){*out=wall*600000000ULL;return 1;}
static H sound(H data,H module,U flags){
 if(data){assert((void*)data==sprites+NOOT_OFFSET&&!memcmp((char*)data,"RIFF",4)&&flags==7);plays++;return !failSound;}
 else stops++;
 return 1;
}
int main(){
 SystemTimeToFileTime=filetime;PlaySoundW=sound;
 CreateDIBSection=mockDib;
 assert(makeSurface(123)==42 && pixels==buf);
 assert(sizeof(Class)==72&&sizeof(Bitmap)==40&&sizeof(Monitor)==40);
 pixels=buf;surface=cairo_image_surface_create_for_data((unsigned char*)buf,0,Width,Height,Width*4);
 ctx=cairo_create(surface);cairo_select_font_face(ctx,"Liberation Sans",0,1);cairo_set_font_size(ctx,16);
 GetTextExtentPoint32W=measure;TextOutW=show;SetTextColor=color;
 GetCursorPos=pos;GetTickCount64=clockmock;GetRawInputData=raw;GetAsyncKeyState=zero;GetMonitorInfoW=area;
 center=mouse=(Point){640,480};tick();
 proc(0,0x204,0,0);assert(menu);snap("out/menu.png");
 click(bx[1],by[1]);assert(!menu&&mode==Study&&deadline-now==1500000);snap("out/study.png");
 advance(1500000);assert(!mode&&notice==2);
 choose(Work);assert(deadline-now==3000000);choose(Fit);assert(deadline-now==300000);
 choose(5);
 for(int i=1;i<=3;i++){
  for(int j=0;j<i;j++){click(CX,195);advance(100);}
  advance(330);assert(action==i);if(i==3)snap("out/both.png");
  advance(2100);assert(!action);
 }
 choose(Follow);mouse.x+=440;advance(40);assert(moving&&center.x>640);
 for(int j=0;j<90;j++)advance(40);
 assert(!moving&&norm(mouse.x-center.x,mouse.y-center.y)<=91);
 ms=deadline-1;tick();assert(mode==Follow);advance(1);assert(!mode&&notice==1&&sprite()==SLEEP);snap("out/rest.png");
 advance(6000);advance(50);key(65);
 for(int j=0;j<5;j++)advance(40);
 assert(peek==5);snap("out/peek.png");
 advance(1500);for(int j=0;j<5;j++)advance(40);assert(!peek);
 proc(0,0x201,0,195<<16);mouse.x+=45;proc(0,0x200,0,0);proc(0,0x202,0,0);assert(!clicks&&!pressed&&center.x==base.x+45);
 for(int i=0;i<100;i++){mouse.x+=i%3;advance(40);assert(!peek);}
 key(16);key(37);key(1);packet.type=0;packet.key=65;typing(0);advance(40);assert(!peek);
 for(int n=Study;n<=Fit;n++){
  choose(n);Time end=deadline;
  mouse=(Point){center.x+320,center.y-61};key(70);
  for(int j=0;j<5;j++)advance(40);
  int left=0;assert(face(&left)==FACE43&&!left&&peek==5);
  int first=sprite();mouse.x-=640;advance(250);
  assert(face(&left)==FACE43&&left&&first!=sprite());
  assert(deadline==end&&mode==n);
  mouse=(Point){center.x,center.y-600};advance(40);assert(face(&left)==FACE00);
  mouse.y=center.y+500;advance(40);assert(face(&left)==FACE06);
  advance(1800);for(int j=0;j<6;j++)advance(40);assert(!peek);
 }
 choose(Follow);mouse=(Point){center.x-500,center.y};key(65);advance(40);
 assert(flip&&moving&&sprite()>=WALK0&&sprite()<=WALK7);
 for(int n=1;n<=4;n++){
  choose(n);mouse=(Point){center.x+580,center.y-200};
  for(int i=0;i<32;i++){
   if(i==9)key(65);
   advance(80);char path[64];sprintf(path,"out/demo%d-%02d.png",n,i);snap(path);
  }
 }
 choose(5);click(CX,107);advance(330);
 assert(action==1&&sprite()>=WAVE1&&sprite()<=WAVE5);snap("out/smile.png");
 proc(0,0x204,0,0);click(bx[Work],by[Work]);assert(mode==Work);
 advance(3000000);assert(!mode&&!nap);
 key(65);advance(599999);assert(!nap);
 advance(1);assert(nap==1);snap("out/sit.png");
 advance(3599999);assert(nap==1);advance(1);assert(nap==2&&sprite()==BED00);
 for(int i=0;i<42;i++){
  advance(100);char path[64];sprintf(path,"out/bed%02d.png",i);snap(path);
 }
 assert(sprite()==BED16);click(CX,195);assert(!nap&&!action&&!clicks);
 advance(3600000);click(CX,195);assert(!nap);
 proc(0,0x204,0,0);click(126,246);assert(menu==2&&editMinute==0);
 click(148,132);assert(editMinute==60);click(148,218);
 click(252,132);assert(editMinute==1);click(252,218);snap("out/alarm.png");
 click(98,264);assert(!menu&&alarmDue==wall+1);advance(40);assert(!ringing);
 Point before=center;wall++;advance(40);assert(ringing&&plays==1&&center.x!=before.x);
 assert(sprite()>=HONK0&&sprite()<=HONK7);snap("out/run.png");
 advance(360);assert(sprite()>=DASH0&&sprite()<=DASH7);
 for(int j=0;j<70;j++){advance(40);assert(center.x>=122&&center.x<=1798);}
 assert(plays==2);click(CX,120);assert(!ringing&&!alarmDue&&stops==1&&center.x==before.x);
 proc(0,0x204,0,0);click(126,246);click(98,264);assert(alarmDue);
 proc(0,0x204,0,0);click(126,246);click(200,264);assert(!alarmDue);
 proc(0,0x204,0,0);click(126,246);
 int value=editMinute;
 click(200,309);assert(plays==3&&!soundFailed&&menu==2&&!alarmDue&&editMinute==value);
 failSound=1;click(200,309);assert(plays==4&&soundFailed);failSound=0;
 click(200,309);assert(!soundFailed&&plays==5);advance(1400);snap("out/test-sound.png");
 click(302,264);assert(!menu&&!alarmDue);
 puts("PASS: sound preview, error feedback, retry without changing alarm");
 choose(Follow);Time keep=deadline;Point startPos=center;
 proc(0,0x204,0,0);click(274,246);assert(menu==3);snap("out/sleep-menu.png");
 click(200,228);assert(menu==1);click(274,246);click(132,177);
 advance(500);assert(nap==1&&sprite()==DOZE&&!moving&&center.x==startPos.x);
 click(CX,150);assert(!nap&&!clicks&&mode==Follow&&deadline==keep);
 choose(5);
 for(int trial=0;trial<2;trial++){
  proc(0,0x204,0,0);click(274,246);click(268,177);
  assert(nap==2&&sprite()==BED00&&!menu);
  advance(1980);assert(sprite()==BED10);
  advance(2000);assert(sprite()==BED16);click(CX,180);assert(!nap&&sprite()!=BED16);
 }
 puts("PASS: sleep menu, back, doze over Follow, wake, repeated jump and yawn");
 mouse=center;proc(0,0x201,0,110<<16);mouse=(Point){6,7};proc(0,0x202,0,0);
 assert(center.x==6&&center.y==7&&!menu&&!clicks);
 puts("PASS: wave, edge drag, 50+10 min, bed, wake, midnight alarm, sound, dismiss, cancel");
 puts("PASS: keyboard filtering, gaze direction, uninterrupted mode clocks, left walk");
 puts("PASS: menu, 3 timers, click sequences, movement, 300-second timeout, typing, drag");
}
