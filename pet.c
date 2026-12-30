// Pingu Desktop, x64 Win32. All imported calls use integer or pointer arguments.
typedef unsigned int U;
typedef unsigned short W;
typedef long long H;
typedef unsigned long long Time;
typedef struct {int x,y;} Point;
typedef struct {int l,t,r,b;} Rect;
typedef struct {U size;Rect monitor,work;U flags;} Monitor;
typedef struct {U style;H proc;int cls,win;H instance,icon,cursor,bg;W *menu,*name;} Class;
typedef struct {U size;int w,h;W planes,bits;U rest[6];} Bitmap;
typedef H (*Method)();
#include "api.h"
#include "frames.h"
enum {Width=400,Height=350,CX=200,CY=173,Study=1,Work,Fit,Follow};
static H hwnd,dc,font,small,screen;
static U *pixels;
static Point center,down,base;
static int menu,drag,pressed,mode,clicks,action,peek,flip,moving,notice,hover;
static Time now,began,deadline,clickDue,actionAt,curiousUntil,noticeEnd,topAt;
static Point pointer;
static int ab(int a){return a<0?-a:a;}
static int clamp(int i,int a,int b){return i<a?a:i>b?b:i;}
static int norm(int x,int y){int a=ab(x),b=ab(y);return a>b?a+b/2:b+a/2;}
static Point cursor(void){Point p;GetCursorPos(&p);return p;}
static void constrain(Point p){
 Monitor m={0};m.size=sizeof m;
 H mon=MonitorFromPoint(*(H*)&p,2);
 if(GetMonitorInfoW(mon,&m)){
  Rect r=m.work;int mx=menu?CX:122,my=menu?CY:122;
  center.x=clamp(center.x,r.l+mx,r.r-mx);center.y=clamp(center.y,r.t+my,r.b-(menu?177:154));
 }
}
static void place(void){SetWindowPos(hwnd,(H)-1,center.x-CX,center.y-CY,0,0,0x11);}
static void bubble(int n,int ms){notice=n;noticeEnd=now+ms;}
static void choose(int n){
 menu=0;clicks=action=peek=moving=0;notice=0;curiousUntil=now;began=now;
 if(n==6){PostQuitMessage(0);return;}
 mode=n<=4?n:0;
 if(!mode){bubble(4,1600);return;}
 deadline=now+(mode==Study?25:mode==Work?50:5)*60000ULL;
}
static const int bx[]={0,126,274,66,334,129,271},by[]={0,37,37,154,154,306,306};
static int button(int x,int y){
 for(int i=1;i<=6;i++)if(ab(x-bx[i])<=58&&ab(y-by[i])<=20)return i;
 return 0;
}
static void pill(int x,int y,int w,int h,U color){
 int r=h/2;
 for(int j=-r;j<r;j++)for(int i=-w/2;i<w/2;i++){
  int dx=ab(i)-w/2+r,dy=ab(j);
  if(dx<0||dx*dx+dy*dy<r*r)pixels[(y+j)*Width+x+i]=color;
 }
}
static void label(int x,int y,const char *s,U rgb,int tiny){
 W text[64];int n=0;while(s[n]&&n<63){text[n]=s[n];n++;}
 SelectObject(dc,tiny?small:font);SetTextColor(dc,rgb);
 Point size={0};GetTextExtentPoint32W(dc,text,n,&size);
 int l=x-size.x/2,t=y-size.y/2;
 TextOutW(dc,l,t,text,n);
 // GDI clears alpha where it writes text. Restore the opaque pill interior.
 for(int j=t;j<t+size.y;j++)for(int i=l;i<l+size.x;i++)pixels[j*Width+i]|=0xff000000;
}
static Time lastTouch,bedAt,alarmDue,ringAt,nextCall,called,stepAt;
static int nap,ringing,editMinute,velocityX,velocityY,dirty,stopButton;
static Point home;
static Time localMinute(void){
 W clock[8]={0};Time ft=0;
 GetLocalTime(clock);
 SystemTimeToFileTime(clock,&ft);
 return ft/600000000ULL;
}
static void digits(char *s,int minutes){
 s[0]='0'+minutes/600;s[1]='0'+minutes/60%10;
 s[3]='0'+minutes%60/10;s[4]='0'+minutes%10;
}
static void dismiss(void){
 if(ringing){PlaySoundW((H)0,(H)0,0);center=home;place();}
 nap=ringing=menu=moving=action=peek=notice=clicks=0;
 curiousUntil=lastTouch=now;dirty=1;
}
static Time previewUntil;
static int soundFailed;
static void playNoot(void){
 // Preview and alarm must use exactly the same embedded buffer and output path.
 soundFailed=!(int)PlaySoundW(sprites+NOOT_OFFSET,(H)0,0x0007);
 dirty=1;
}
static void alarmButton(int x,int y){
 if(ab(x-CX)<=78&&ab(y-309)<=17){
  playNoot();previewUntil=now+1300;return;
 }
 if(ab(y-264)<22){
  if(ab(x-98)<45){
   Time t=localMinute();
   alarmDue=t-t%1440+editMinute;
   if(alarmDue<=t)alarmDue+=1440;
  }else if(ab(x-200)<45)alarmDue=0;
  menu=0;
 }else if(ab(x-200)<106&&(ab(y-132)<18||ab(y-218)<18)){
  int delta=(x<CX?60:1)*(y<175?1:-1);
  editMinute=(editMinute+1440+delta)%1440;
 }
 dirty=1;
}
static void alarmPanel(void){
 char time[]="00:00",current[]="PC 00:00";
 digits(time,editMinute);digits(current+3,localMinute()%1440);
 pill(200,171,342,216,0xff1c3149);
 int active=now<previewUntil;
 pill(CX,309,156,34,active&&soundFailed?0xffffb6aa:0xff9fe5d0);
 label(CX,309,active?(soundFailed?"Audio error":"NOOT! NOOT!"):"Test sound",0x422a18,1);
 label(150,94,alarmDue?"Alarm ON":"Alarm",0xffffff,0);
 label(254,94,current,0xffe5b2,1);
 for(int i=0;i<2;i++){
  int x=148+104*i;
  pill(x,132,84,32,0xffdceafa);pill(x,218,84,32,0xffdceafa);
  label(x,132,i?"+ 1 min":"+ 1 hr",0x422a18,1);
  label(x,218,i?"- 1 min":"- 1 hr",0x422a18,1);
 }
 label(200,175,time,0xffffff,0);
 for(int i=0;i<3;i++){
  int x=98+102*i;
  pill(x,264,90,36,i?0xfff8fbff:0xff9fe5d0);
  label(x,264,i==0?"Set":i==1?"Off":"Cancel",0x422a18,1);
 }
}
static void sleepPanel(void){
 pill(CX,178,298,166,0xff1c3149);
 label(CX,128,"Sleep",0xffffff,0);
 pill(132,177,122,40,0xffcfe7ff);
 pill(268,177,122,40,0xffddd4ff);
 label(132,177,"Doze",0x422a18,0);
 label(268,177,"Go to bed",0x422a18,0);
 pill(CX,228,108,34,0xfff8fbff);
 label(CX,228,"Back",0x422a18,1);
}
static void sleepButton(int x,int y){
 if(ab(y-228)<=17&&ab(x-CX)<=54){menu=1;return;}
 if(ab(y-177)>20||(ab(x-132)>61&&ab(x-268)>61))return;
 // A manual preview leaves the underlying timer and alarm intact.
 dismiss();
 nap=x<CX?1:2;
 bedAt=now;
}
static void snores(void){
 for(int k=0;k<3;k++){
  int size=10+k*5,x=228+k*22,y=97-17*k-(int)(now/94%14)+(nap==2?12:0);
  for(int i=0;i<size;i++)for(int j=0;j<size;j++)
   if(j<3||j>=size-3||ab(i+j-size+1)<3)pixels[(y+j)*Width+x+i]=0xff379cff;
 }
}
static void runAlarm(void){
 if(!ringing){
  home=center;ringAt=now;ringing=1;nextCall=0;stepAt=now;
  velocityX=26;velocityY=13;
  menu=nap=peek=clicks=action=notice=0;
 }
 if(GetAsyncKeyState(27)&32768){dismiss();return;}
 if(now>=nextCall){
  playNoot();
  called=now;nextCall=now+2000;
 }
 if(now<stepAt)return;
 stepAt=now+36;
 Monitor m={0};m.size=sizeof m;
 if(!GetMonitorInfoW(MonitorFromPoint(*(H*)&home,2),&m))return;
 Rect r=m.work;
 center.x+=velocityX;center.y+=velocityY;
 if(center.x<=r.l+122||center.x>=r.r-122)velocityX=-velocityX;
 if(center.y<=r.t+105||center.y>=r.b-156)velocityY=-velocityY;
 center.x=clamp(center.x,r.l+122,r.r-122);center.y=clamp(center.y,r.t+105,r.b-156);
 flip=velocityX<0;moving=1;
}

static int sprite(void){
 if(ringing){
  Time dt=now-called;
  return ((dt<310||(dt>=480&&dt<810))?HONK0:DASH0)+(now-ringAt)/57%8;
 }
 if(nap==1)return DOZE;
 if(nap==2){
  Time t=now-bedAt;
  int i=t<630?t/90:t<3330?7+(t-630)/450:t<3930?13+(t-3330)/150:16;
  return BED00+i;
 }
 int frame=(int)(now/95%8);Time elapsed=now-actionAt;
 if(action&&elapsed>=1800)action=0;
 if(action&&!moving){
  int i=(int)(elapsed/85%10);i=i<5?i:9-i;
  if(action==2)i=clamp((int)(elapsed<900?elapsed:1800-elapsed)/95,0,4);
  return (action==1?WAVE1:action==2?KISS1:BOTH1)+i;
 }
 if(moving)return WALK0+frame;
 if(notice==1&&now<noticeEnd)return SLEEP;
 if(mode==Fit){int k=(now-began)/115%14;return FIT0+(k<8?k:14-k);}
 if(mode==Study)return STUDY0+(now-began)/100%8;
 if(mode==Work)return WORK0+(now-began)/75%8;
 if(peek)return RESTING;
 return now%4030<150?BLINK:IDLE;
}
// Raw keyboard make events only. Never translate, retain or transmit text.
typedef struct {W page,usage;U flags;H window;} Device;
typedef struct {U type,size;H device,param;W scan,flags,reserved,key;U message,extra;} Input;
static void typing(H handle){
 Input event={0};U size=sizeof event;
 if((U)GetRawInputData(handle,0x10000003,&event,&size,24)!=sizeof event ||
    event.type!=1 || (event.flags&1) || event.message!=0x100)return;
 int k=event.key;
 if(!((k>=48&&k<=57)||(k>=65&&k<=90)||(k>=96&&k<=111)||
      (k>=186&&k<=192)||(k>=219&&k<=223)||k==226||k==32||k==231))return;
 if(menu||nap||ringing||pressed||(GetAsyncKeyState(17)&32768)||(GetAsyncKeyState(18)&32768)||
    (GetAsyncKeyState(91)&32768)||(GetAsyncKeyState(92)&32768))return;
 Time t=GetTickCount64();
 if(notice!=1||t>=noticeEnd)curiousUntil=t+1350;
}
static void layer(int f,int mirror,int dx,int dy){
 const U *data=(const U*)(sprites+offsets[f]);
 for(int j=0;j<256;j++){
  int a=*data++,len=*data++;
  for(int i=a;i<a+len;i++){
   U *dst=pixels+(CY-128+j+dy)*Width+CX-128+dx+(mirror?255-i:i);
   U src=*data++,inv=255-(src>>24);
   if(!inv){*dst=src;continue;}
   if(inv==255)continue;
   U bg=*dst,out=0;
   for(int shift=0;shift<32;shift+=8)out|=(((bg>>shift)&255)*inv/255)<<shift;
   *dst=src+out;
  }
 }
}
// Head and body clocks are independent. Quantize direction from the face.
static int face(int *left){
 int dx=pointer.x-center.x,dy=pointer.y-(center.y-61);
 int distance=norm(dx,dy);if(distance<24)distance=24;
 int yaw=moving?(flip?-4:4):0,pitch=(mode==Study||mode==Work)?2:0;
 int horizontal=(ab(dx)*4+distance/2)/distance;
 int vertical=(ab(dy)*3+distance/2)/distance;
 yaw=(yaw*(5-peek)+(dx<0?-horizontal:horizontal)*peek)/5;
 pitch=(pitch*(5-peek)+(dy<0?-vertical:vertical)*peek)/5;
 *left=yaw<0;
 return FACE00+ab(yaw)*7+pitch+3;
}
static void paint(void){
 
 int f=sprite();int bob=(int)(now/370%8);bob=(bob<4?bob:7-bob);
 int left=0,headFrame=face(&left);
 if(mode>=Study&&mode<=Fit)bob=0;
 static int savedHead=-1,savedLeft;
 static int savedF=-1,savedBob,savedMenu,savedHover,savedFlip,savedMode,savedNotice;
 static Time savedSecond;
 int shown=now<noticeEnd?notice:0,mirror=moving&&flip;
 Time second=mode&&now<deadline?(deadline-now+999)/1000:0;
 if(!dirty&&!nap&&!ringing&&menu!=2&&!moving&&savedHead==headFrame&&savedLeft==left&&savedF==f&&savedBob==bob&&savedMenu==menu&&savedHover==hover&&savedMode==mode&&savedNotice==shown&&savedSecond==second&&savedFlip==mirror)return;
 dirty=0;savedHead=headFrame;savedLeft=left;
 savedF=f;savedBob=bob;savedMenu=menu;savedHover=hover;savedMode=mode;savedNotice=shown;savedSecond=second;savedFlip=mirror;
 for(int i=0;i<Width*Height;i++)pixels[i]=0;
 layer(f,mirror,0,-bob);
 if(!ringing&&!nap&&(moving||(!action&&(f==RESTING||(mode>=Study&&mode<=Fit))))){
  int offset=0;
  if(moving){
   static const int sway[8]={0,2,3,2,0,-2,-3,-2};
   offset=(11+sway[f-WALK0])*(flip?-1:1);
  }
  layer(headFrame,left,offset,-bob);
 }
 if(ringing){
  pill(CX,302,212,34,0xff203247);label(CX,302,soundFailed?"Audio error   [Esc]":"NOOT! NOOT!   [Esc]",0xffffff,1);
 }else if(nap){
  if(nap==1||now-bedAt>=3930)snores();
 }else if(menu==3)sleepPanel();
 else if(menu==2)alarmPanel();
 else if(menu){
  char alarmLabel[]="Alarm 00:00";
  if(alarmDue)digits(alarmLabel+6,alarmDue%1440);else alarmLabel[5]=0;
  pill(126,246,136,36,alarmDue?0xff9fe5d0:0xffffd293);
  label(126,246,alarmLabel,0x422a18,1);
  pill(274,246,136,36,0xffddd4ff);
  label(274,246,"Sleep",0x422a18,1);
  for(int i=1;i<=6;i++){
   int x=bx[i],y=by[i];U color=i==hover?0xffffc171:i==mode?0xff9fe5d0:0xfff8fbff;
   pill(x,y+2,118,42,0xff203247);pill(x,y,116,40,color);
   pill(x-43,y,9,8,i==1?0xff538cec:i==2?0xff8d78dd:i==3?0xffee8053:i==4?0xff24a189:i==5?0xffe4af46:0xffd55d72);
   label(x+5,y,i==1?"Study":i==2?"Work":i==3?"Fitness":i==4?"Follow":i==5?"Stop":"Quit",0x422a18,0);
  }
 }else if(mode){
  char clock[]="00:00";int left=now<deadline?(int)((deadline-now+999)/1000):0;
  clock[0]+=left/600;clock[1]+=left/60%10;clock[3]+=left%60/10;clock[4]+=left%10;
  pill(CX,302,162,34,0xff203247);
  label(CX-30,302,mode==Study?"Study":mode==Work?"Work":mode==Fit?"Fitness":"Follow",0xffffff,1);
  label(CX+38,302,clock,0x91d6ff,1);
 }else if(now<noticeEnd){
  pill(CX,302,224,36,0xff203247);
  label(CX,302,notice==1?"I'm tired! Time to rest.":notice==2?"Done! Take a break.":notice==4?"Stopped":"Right-click for menu",0xffffff,1);
 }
 Point dest={center.x-CX,center.y-CY},dim={Width,Height},zero={0};U blend=0x01ff0000;
 UpdateLayeredWindow(hwnd,screen,&dest,&dim,dc,&zero,0,&blend,2);
}
static void releasePet(void);
static void movePet(Point p){
 int dx=p.x-down.x,dy=p.y-down.y;
 if(norm(dx,dy)>4)drag=1;
 if(drag){
  clicks=action=0;
  center=(Point){base.x+dx,base.y+dy};
  // Keep the grab point attached even at monitor boundaries.
  place();lastTouch=now;
 }
}
static void tick(void){
 now=GetTickCount64();Point p=cursor();
 if(now>=topAt){place();topAt=now+2500;}
 if(mode&&now>=deadline){bubble(mode==Follow?1:2,5500);mode=0;action=clicks=peek=0;curiousUntil=now;}
 if(pressed){
  movePet(p);
  if(!(GetAsyncKeyState(1)&32768))releasePet();
 }
 if(!pressed&&alarmDue&&localMinute()>=alarmDue){alarmDue=0;runAlarm();paint();return;}
 if(ringing){runAlarm();paint();return;}
 if(nap||(!pressed&&now-lastTouch>=3600000ULL)){
  if(!nap){
   nap=1;menu=notice=action=clicks=moving=peek=mode=0;
   curiousUntil=now;
  }
  if(nap==1&&now-lastTouch>=7200000ULL){nap=2;bedAt=now;}
  paint();return;
 }
 if(clicks&&now>=clickDue){action=clicks;actionAt=now;clicks=0;}
 pointer=p;moving=0;
 hover=button(p.x-center.x+CX,p.y-center.y+CY);
 if(mode==Follow&&!pressed&&!menu&&!action&&!clicks){
  int dx=p.x-center.x,dy=p.y-center.y,d=norm(dx,dy);
  if(d>91){
   Point old=center;
   int v=clamp((d-78)/5,3,15);
   center.x+=dx*v/d;center.y+=dy*v/d;constrain(p);
   moving=center.x!=old.x||center.y!=old.y;
   if(dx!=0)flip=dx<0;
  }
 }
 if(now<curiousUntil&&!menu&&!action)peek=clamp(peek+1,0,5);
 else peek=clamp(peek-1,0,5);
 paint();
}
static void toggle(void){
 lastTouch=now;menu=!menu;peek=clicks=action=0;curiousUntil=now;
 constrain(center);place();paint();
}
static void releasePet(void){
 pressed=0;ReleaseCapture();lastTouch=now;
 if(drag){drag=0;return;}
 if(stopButton){choose(5);paint();return;}
 clicks++;clickDue=now+(clicks>=3?0:320);
 if(clicks==3){action=3;actionAt=now;clicks=0;}
}
static H proc(H w,U msg,H wp,H lp){
 int x=(short)lp,y=(short)(lp>>16);
 switch(msg){
 case 0xff:typing(lp);break;
 case 0x21:return 3; // MA_NOACTIVATE
 case 0x113:tick();return 0;
 case 0x204:
  now=GetTickCount64();
  if(nap||ringing){dismiss();paint();}else toggle();
  return 0;
 case 0x201:
  now=lastTouch=GetTickCount64();
  if(nap||ringing){dismiss();paint();return 0;}
  if(menu==3){sleepButton(x,y);paint();return 0;}
  if(menu==2){alarmButton(x,y);paint();return 0;}
  if(menu){
   if(ab(x-274)<=68&&ab(y-246)<=18)menu=3;
   else if(ab(x-126)<=68&&ab(y-246)<=18){
    menu=2;editMinute=(alarmDue?alarmDue:localMinute()+1)%1440;
   }else{int i=button(x,y);if(i)choose(i);else menu=0;}
   paint();return 0;
  }
  stopButton=mode&&ab(y-302)<=17&&ab(x-CX)<=81;
  down=cursor();base=center;pressed=1;drag=0;
  SetCapture(w);return 0;
 case 0x200:
  if(pressed)movePet(cursor());
  return 0;
 case 0x202:
  if(pressed){now=GetTickCount64();movePet(cursor());releasePet();}
  return 0;
 case 0x215:
  if(pressed&&!(GetAsyncKeyState(1)&32768)){now=GetTickCount64();releasePet();}
  return 0;
 case 2:PostQuitMessage(0);return 0;
 }
 return DefWindowProcW(w,msg,wp,lp);
}
static W path[520],dest[520],desktop[520],programs[520];
static const W title[]=L"Pingu Desktop";
static void fail(const W *str){MessageBoxW(0,str,title,16);ExitProcess(1);}
static U clsid[]={0x21401,0,0xc0,0x46000000},iid[]={0x214f9,0,0xc0,0x46000000},persist[]={0x10b,0,0xc0,0x46000000};
static int shortcut(W* folder,int id){
 if((int)SHGetFolderPathW(0,id,0,0,folder)!=0)return 0;
 lstrcatW(folder,L"\\Pingu Desktop.lnk");
 Method **link=0,**file=0;
 if((int)CoCreateInstance(clsid,0,1,iid,&link)<0)return 0;
 if((int)(*link)[20](link,dest)<0)return 0;
 if((int)(*link)[0](link,persist,&file)<0)return 0;
 int result=(int)(*file)[6](file,folder,1);
 (*file)[2](file);(*link)[2](link);return result>=0;
}
static void install(void){
 if(!GetModuleFileNameW(0,path,519)||(int)SHGetFolderPathW(0,28,0,0,dest))fail(L"Cannot locate the local application folder.");
 lstrcatW(dest,L"\\PinguDesktop");int len=0;while(dest[len])len++;
 lstrcatW(dest,L"\\Pingu.exe");
 if(!(int)lstrcmpiW(path,dest))return;
 if(MessageBoxW(0,L"Install Pingu Desktop 2.2.1 for your account?\n\nUses local keyboard events for typing reactions. No text is saved.\nAdds Desktop and Start menu shortcuts. No administrator rights or automatic startup.\n\nClick to wave. Drag to move. Right-click for the menu.",title,0x41)!=1)ExitProcess(0);
 dest[len]=0;CreateDirectoryW(dest,0);dest[len]='\\';
 if(!CopyFileW(path,dest,0))fail(L"Could not install. Quit any running copy of Pingu and try again.");
 CoInitialize(0);
 int a=shortcut(desktop,16),b=shortcut(programs,2);
 if(!a||!b)MessageBoxW(0,L"A shortcut could not be created. Open %LOCALAPPDATA%\\PinguDesktop\\Pingu.exe to start.",title,48);
 if(ShellExecuteW(0,L"open",dest,(H)0,(H)0,1)<=32)fail(L"Installed. Open Pingu Desktop from the Start menu.");
 ExitProcess(0);
}
static void graphicsError(const W *step,U code){
 W text[160]=L"Cannot create the animation surface.\n",digits[12]={0};
 int i=11;
 do {digits[--i]='0'+code%10;code/=10;}while(code);
 lstrcatW(text,step);lstrcatW(text,L" - Windows error ");lstrcatW(text,digits+i);
 fail(text);
}
static H makeSurface(H device){
 // The fifth argument is a pointer-sized HANDLE on the Windows x64 stack.
 typedef H (*DibFn)(H,const Bitmap*,U,U**,H,U);
 DibFn create=(DibFn)CreateDIBSection;
 Bitmap info={sizeof(Bitmap),Width,-Height,1,32,{0,Width*Height*4}};
 return create(device,&info,0,&pixels,(H)0,0);
}
void start(void){
 SetProcessDPIAware();install();
 H mutex=CreateMutexW(0,0,L"Local\\PinguDesktop.Even.Single");
 if(mutex&&GetLastError()==183){MessageBoxW(0,L"Pingu is already on your desktop.",title,64);ExitProcess(0);}
 Class wc={0};wc.proc=(H)proc;wc.instance=GetModuleHandleW(0);wc.cursor=LoadCursorW(0,32512);wc.name=(W*)title;
 if(!RegisterClassW(&wc))fail(L"Could not register the desktop window.");
 center=(Point){GetSystemMetrics(0)-222,GetSystemMetrics(1)-235};constrain(center);
 hwnd=CreateWindowExW(0x08080088,title,title,0x80000000U,center.x-CX,center.y-CY,Width,Height,(H)0,(H)0,wc.instance,(H)0);
 if(!hwnd)fail(L"Cannot open the transparent desktop window.");
 Device keyboard={1,6,0x100,hwnd};
 if(!RegisterRawInputDevices(&keyboard,1,sizeof keyboard))
  MessageBoxW(hwnd,L"Typing reactions unavailable. Other modes still work.",title,48);
 screen=GetDC(0);
 if(!screen)graphicsError(L"GetDC",GetLastError());
 dc=CreateCompatibleDC(screen);
 if(!dc)graphicsError(L"CreateCompatibleDC",GetLastError());
 H dib=makeSurface(screen);
 if(!dib||!pixels)graphicsError(L"CreateDIBSection",GetLastError());
 if(!SelectObject(dc,dib))graphicsError(L"SelectObject",GetLastError());
 SetBkMode(dc,1);
 font=CreateFontW(-17,0,0,0,600,0,0,0,1,0,0,4,0,L"Segoe UI");
 small=CreateFontW(-15,0,0,0,600,0,0,0,1,0,0,4,0,L"Segoe UI");
 lastTouch=now=GetTickCount64();bubble(3,6200);paint();ShowWindow(hwnd,4);place();
 if(!SetTimer(hwnd,1,40,0))fail(L"Could not start the animation timer.");
 H msg[8];while((int)GetMessageW(msg,0,0,0)>0){TranslateMessage(msg);DispatchMessageW(msg);}
 ExitProcess(0);
}
