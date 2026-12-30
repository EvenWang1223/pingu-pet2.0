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
int main(){
 CreateDIBSection=mockDib;
 assert(makeSurface(123)==42 && pixels==buf);
 assert(sizeof(Class)==72&&sizeof(Bitmap)==40&&sizeof(Monitor)==40);
 pixels=buf;surface=cairo_image_surface_create_for_data((unsigned char*)buf,0,Width,Height,Width*4);
 ctx=cairo_create(surface);cairo_select_font_face(ctx,"Liberation Sans",0,1);cairo_set_font_size(ctx,16);
 GetTextExtentPoint32W=measure;TextOutW=show;SetTextColor=color;
 GetCursorPos=pos;GetTickCount64=clockmock;GetRawInputData=raw;GetAsyncKeyState=zero;GetMonitorInfoW=area;
 center=mouse=(Point){640,480};tick();
 click(CX,107);assert(menu);snap("out/menu.png");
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
 puts("PASS: keyboard filtering, gaze direction, uninterrupted mode clocks, left walk");
 puts("PASS: menu, 3 timers, click sequences, movement, 300-second timeout, typing, drag");
}
