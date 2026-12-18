from pathlib import Path
from params import *
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from math import sin,cos,radians
import random,subprocess
from functools import lru_cache
S=3
D=Path('panel/SoniqTS12');D.mkdir(exist_ok=True,parents=True)
screens=Path('screens');screens.mkdir(exist_ok=True)
ink='#312341'
silver='#c5c6c8'
def xy(*v):return tuple(round(i*S) for i in v)
def rect(d,x,y,w,h,c,r=0):d.rounded_rectangle(xy(x,y,x+w,y+h),round(S*r),fill=c)
def line(d,x,y,u,v,c,w=1):d.line(xy(x,y,u,v),fill=c,width=round(S*w))
def disk(d,x,y,r,c):d.ellipse(xy(x-r,y-r,x+r,y+r),fill=c)
def grey(n):return (n,n,n+2)
@lru_cache(None)
def font(n):return ImageFont.truetype('artwork/BarlowCondensed-Bold.ttf',int(n*S))
def text(d,x,y,t,n=15,c=ink,w=110,anchor='mm'):
 while font(n).getlength(t)>w*S:n-=.25
 d.text(xy(x,y),t,font=font(n),anchor=anchor,fill=c)
black='#09090b';cream='#e6e5e3';accent='#062827';dark='#78ffdf'
def grad(d,x,y,w,h,top,bottom,r=0):
 rect(d,x,y,w,h,bottom,r)
 for i in range(int(h)):
  c=tuple(round(a+(b-a)*i/max(1,h-1)) for a,b in zip(top,bottom))
  z=max(0,r-min(i,h-i-1))*.46
  line(d,x+z,y+i+.4,x+w-z,y+i+.4,c,1.1)

def led(d,x,y,on,r=3):
 disk(d,x,y,r+1.6,'#060608')
 if on:
  for a,c in [(1.22,'#972c1c'),(1,'#ff4534'),(.65,'#ff7552')]:disk(d,x,y,r*a,c)
  disk(d,x-.6,y-.7,.38*r,'#fff3bb')
 else:
  disk(d,x,y,r,'#522526');disk(d,x-.5,y-.8,r*.4,'#81443d')

def key(d,x,y,w,h,label='',active=False,style='black',size=14):
 top,low,fg={'black':((73,75,81),(31,32,37),'#f4f3ea'),'grey':((132,137,148),(70,74,85),'#fff'),'gold':((251,216,119),(181,134,48),'#302411'),'blue':((119,179,218),(59,107,148),'#081c2c'),'red':((215,103,87),(142,43,32),'#fff7dd')}[style]
 rect(d,x-w/2-2,y-h/2-2,w+4,h+7,'#525357',3)
 rect(d,x-w/2-2,y-h/2-3,w+4,h+7,'#08090c',3)
 rect(d,x-w/2,y-h/2+2,w,h,'#17171a',2)
 y+=1 if active else -1
 grad(d,x-w/2,y-h/2,w,h,top,low,3)
 line(d,x-w/2+2,y-h/2,x+w/2-2,y-h/2,'#bfc4c6' if style!='gold' else '#fff4bd',.8)
 if label:text(d,x,y-.5,label,size,fg,w-5)
def rubber(d,x,y,w,h):
 rect(d,x-w/2-2,y-h/2-1,w+4,h+6,'#050506',3)
 grad(d,x-w/2,y-h/2,w,h,(92,93,97),(23,24,27),2)
 line(d,x-w/2+1,y-h/2,x+w/2-1,y-h/2,'#b7babc',.8)
def tri(d,x,y,dx,dy):
 d.polygon([xy(x+dx,y+dy),xy(x-dx-dy,y-dy+dx),xy(x-dx+dy,y-dy-dx)],fill='#ebece9')
def lcd(d,x,y,w,h):
 rect(d,x-5,y-5,w+10,h+11,'#626267',4)
 rect(d,x-5,y-6,w+10,h+11,'#070709',4)
 grad(d,x,y,w,h,*glass)
 for i in range(3):line(d,x,y+i,x+w,y+i,shadow[i],1)
def paint():
 im=Image.new('RGB',xy(480,237),black);d=ImageDraw.Draw(im)
 grad(d,0,0,480,237,*body)
 line(d,0,1,480,1,'#63646a',.6)
 for x in (9,471):
  disk(d,x,15,3.8,'#0c0d0f');disk(d,x,15,2.8,'#4b4d51');line(d,x-1.6,16.3,x+1.6,13.7,'#16171a',1)
 return im,d
body=((38,39,45),(25,26,32))
glass=((2,9,10),(7,22,22))
shadow=['#030707','#04080a','#051014']
dark='#74ffe2';accent='#062726';cream='#e5e6e9'
titles=['PERFORMANCE','SOUND SHAPING']
values=['R2','BABY-GRAND','-4 dB','Off','+0','0','0','Off']
def kind(j):
 if j==0:return 'bank'
 if j==1:return 'program'
 if j in (4,5):return 'wheel'
 if len(rows[j][4])==2:return 'toggle'
 return 'dial'
def control(d,t,k):
 if t=='wheel':
  rect(d,30,7,50,109,'#55575d',8);rect(d,30,6,50,109,'#040506',8)
  for i in range(99):
   z=(i-49)/49;v=int(29+32*(1-z*z))
   if (i+round(70*k/63))%5==0:v+=15
   line(d,37,11+i,73,11+i,grey(v),1.2)
  line(d,38,19,38,99,'#84868b');line(d,72,19,72,99,'#1b1b1e')
  y=96-71*k/63
  rubber(d,55,y,37,15);rect(d,39,y-1,32,2,'#b3b8ba')
  for i in range(5):line(d,84,25+i*18,91,25+i*18,'#8e9294')
 elif t=='bank':
  for i in range(3):
   y=24+36*i;on=i==round(k*2/63)
   led(d,17,y,on,3.3);key(d,63,y,64,21,'R'+str(i+2),on)
 elif t=='program':
  n=round(k*59/63)
  for j in range(6):
   x=19+j%3*36;y=31+43*(j//3)
   led(d,x,y-18,n%6==j,2.7);key(d,x,y,27,19,str(j+1),n%6==j,size=13)
  for i in range(10):led(d,10+i*10,107,i==n//6,2.25)
 elif t=='toggle':
  led(d,55,34,k>31,4);key(d,55,63,74,26,'ON' if k>31 else 'OFF',k>31)
  for x in (24,27,30):line(d,x,87,x+51,87,'#64666b',.7)
 else:
  rect(d,34,4,42,113,'#101114',2);rect(d,51,7,8,105,'#030304',1)
  for i in range(9):line(d,81,18+10*i,89 if i%4==0 else 85,18+10*i,'#aaacb1')
  y=98-80*k/63
  rubber(d,55,y,47,19);rect(d,32,y-1,46,2,'#acb0b5')
  line(d,35,y-6,75,y-6,'#85858a',.6)
def logo(d):
 text(d,20,16,'soniq-TS12',24,'#abe3d3',117,'lm')
def page(d,pg,side):
 text(d,248,16,titles[pg],15,cream,143)
 for i,label in enumerate(['PLAY','SHAPE']):
  x=364+59*i;led(d,x,16,i==pg,2.8);text(d,x+22,16,label,12,cream,34)
 lcd(d,11,40,458,50)
 for i in range(4):
  x=60+120*i
  text(d,x,52,rows[pg*8+side*4+i][1],14,'#53b9af',99)
  if i:line(d,x-60,47,x-60,83,'#204340')
 line(d,0,231,480,231,'#0e1012');line(d,0,232,480,232,'#44444c')
valueY=64
controlY=102
knobs=[kind(j) for j in range(len(rows))]
strips={}
for t in sorted(set(knobs)):
 strip=Image.new('RGBA',(110,124*64))
 for k in range(64):
  im=Image.new('RGBA',xy(110,124));control(ImageDraw.Draw(im),t,k)
  strip.paste(im.resize((110,124),Image.Resampling.LANCZOS),(0,k*124))
 strips[t]=strip;strip.save(D/(t+'.png'))
for pg,title in enumerate(titles):
 preview=Image.new('RGB',(960,237))
 for side in range(2):
  im,d=paint();logo(d);page(d,pg,side)
  img=im.resize((480,237),Image.Resampling.LANCZOS)
  img.save(D/f'soniqts12p{pg+1}-{"right" if side else "left"}.png')
  if pg==0:
   for i in range(4):
    j=side*4+i;k=round(defaults[j]*63)
    a=strips[knobs[j]].crop((0,124*k,110,124*(k+1)))
    img.paste(a,(5+120*i,controlY),a)
    t=Image.new('RGBA',xy(100,26));text(ImageDraw.Draw(t),50,13,values[j],16,dark,96)
    v=t.resize((100,26));img.paste(v,(10+i*120,valueY),v)
   preview.paste(img,(480*side,0))
 if pg==0:preview.save(screens/'preview-1.png')
im,d=paint();logo(d);lcd(d,12,46,456,180);rect(d,14,123,452,26,dark,2)
im.resize((480,237)).save(D/'picker.png')
for view,items,pos in [('bank',['R2','R3','R4'],0),('preset',[json.loads(t.rstrip(',')) for t in Path('names.inc').read_text().splitlines()[1:8]],3)]:
 ui=im.copy();d=ImageDraw.Draw(ui)
 text(d,307,20,('BANK' if view=='bank' else 'R2')+f'    /    {pos+1} OF {3 if view=="bank" else 60}',17,cream,327)
 for i,label in enumerate(items[:pos+4]):text(d,240,136+26*(i-pos),f'{i+(view=="bank"):02}   {label}',19 if i==pos else 17,accent if i==pos else dark,430)
 ui.resize((480,237)).save(screens/f'{view}-list.png')

wide=D/'MST_wide_v3.png'
def mag(*args):subprocess.run(['magick',*args],check=True)
mag('artwork/soniq-TS12.png','-resize','366x116','-gravity','center','-background','#282828','-extent','480x172','-alpha','remove','-alpha','off','-strip',wide)
mag(wide,'-resize','240x','-background','#282828','-gravity','center','-extent','240x196','-strip',D/'MST_logo.png')
for keyname,dims in [('plugin','127x70'),('artwork','134x66')]:
 mag(screens/'preview-1.png','-crop','480x237+0+0','+repage','-resize',dims,'-gravity','center','-background','#202124','-extent',dims,'-strip',D/('MST_'+keyname+'_v2.png'))
mag(D/'MST_plugin_v2.png','-gravity','center','-background','#161719','-extent','151x172',wide,'+append',screens/'overview.png')
