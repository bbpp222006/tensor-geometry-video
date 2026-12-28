from generate_audio import Path,np,decode,ff,json,sp,R
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
from functools import lru_cache
from math import sin,cos,pi,ceil
import argparse,wave
T=json.loads(Path('timeline.json').read_text('utf8'));rows=T['scenes']
W,H=1280,720
C,G,Y,P,F,A,M,D='#38BDF8','#34D399','#FBBF24','#A78BFA','#F87171','#F3F8FF','#A7BCD6','#0B0F1A'
titles=['当信息有了长度 · EP01','最短的光纤，怎么铺？','换一种算法，能更省吗？','第一位快递员  /  信鸽','第二位快递员  /  硬盘卡车','每共享 1 比特，搬多远？','两个视角，各漏掉了什么？','藏在半周长里的秘密']
y,x=np.mgrid[:H,:W];base=np.exp(-((x-550)**2/370000+(y-315)**2/115000));bg=Image.fromarray((np.array([11,15,26])+base[:,:,None]*[4,16,29]).astype('uint8'));del x,y,base
d=ImageDraw.Draw(bg,'RGBA')
for x in range(0,W,40):d.line((x,0,x,H),(120,170,212,12))
for y in range(0,H,40):d.line((0,y,W,y),(120,170,212,12))
for x in range(80,W,160):
 for y in range(120,610,160):d.ellipse((x-1,y-1,x+1,y+1),(148,200,235,55))
@lru_cache(200)
def font(z,mono):return ImageFont.truetype('C:/Windows/Fonts/'+('consolab.ttf' if mono else 'msyhbd.ttc'),z)
def text(x,y,s,z=30,c=A,a='mm',mono=False):
 f=font(max(1,round(z)),mono);b=f.getbbox(s);w=b[2]-b[0];h=b[3]-b[1];x-=dict(mm=w/2,lm=0,rm=w)[a];d.text((round(x-b[0]),round(y-b[1]-h/2)),s,c,font=f)
def box(x,y,w,h,c='#263A54',fill='#101D30',r=16):d.rounded_rectangle((x,y,x+w,y+h),r,fill,c,2)
def dot(x,y,r,c=A,stroke=None,w=2):d.ellipse((x-r,y-r,x+r,y+r),c,stroke,w)
def line(a,b,c,w=3):d.line([a,b],c,w)
def mix(a,b,t):return tuple(u+(v-u)*t for u,v in zip(a,b))
def clip(t):return min(1,max(0,t))
def ease_in_out_cubic(t):
 t=clip(t);return 4*t**3 if t<.5 else 1-4*(1-t)**3
def ease_out_back(t):
 t=clip(t)-1;return 1+2.70158*t**3+1.70158*t*t
def wire(a,b,c,t,w=4):
 line(a,b,c,w);k=t%1
 for j in range(8):dot(*mix(a,b,max(0,k-.01*(7-j))),1+j*.57,c if j<6 else A)
def tri(cx,t,mode='base',q=3):
 pts=[(cx,164),(cx-200,510.41),(cx+200,510.41)];o=(cx,395)
 for j,a in enumerate(pts):
  b=pts[(j+1)%3];line(a,b,'#38536C',2)
  if mode=='star':wire(o,a,C,t*.63+j/3)
  elif j<q and not (mode=='chain' and j==2):wire(a,mix(a,b,clip(q-j)),dict(base=C,chain=G,gold=Y)[mode],t*.46-j*.33)
 if mode=='star':
  d.arc((cx-50,345,cx+50,445),-90,30,Y,3);text(cx+76,363,'120°',22,Y);text(cx-74,280,'0.577 m',23,A,mono=True);dot(*o,18,D,C,4);dot(*o,9,A)
 for j,(x,y) in enumerate(pts):
  if mode=='base' and j>q+.5:continue
  c=Y if mode=='gold' else C;dot(x,y,21+3*sin(t*3+j),None,'#345371');dot(x,y,14,D,c,4);dot(x,y,6,A);text(x+[0,-40,40][j],y+[-40,0,0][j],'ABC'[j],30,A,mono=True)
 if mode in ('base','gold') and q>=3:
  for dx,y in [(-153,319),(153,319),(0,550)]:text(cx+dx,y,'1 m',26,M,mono=True)
def bird(x,y,k,t):
 def p(u,v):return (x+u*k,y+v*k)
 def poly(c,*v):d.polygon([p(*a) for a in v],c)
 flap=65+25*sin(t*6);poly('#92BFE5',(-8,2),(18,-flap),(33,-flap+20),(23,-24),(20,6));poly('#C1DDFA',(-21,1),(-85,-17),(-78,-2),(-87,6),(-64,16),(-26,14));d.ellipse((*p(-45,-15),*p(42,25)),A);poly(A,(5,19),(36,-37),(61,-25),(41,11),(22,20));dot(*p(47,-26),17*k,A);dot(*p(52,-30),3.4*k,D);poly(Y,(62,-28),(79,-22),(61,-19));poly('#D1E7FA',(14,0),(-16,13),(-43,1),(-66,-27),(-33,-22));poly('white',(14,1),(-21,3),(-50,-20),(-76,-flap),(-47,-flap+15),(-61,-flap-5),(-24,-flap+15),(-31,-flap-7),(-4,-flap+19));line(p(-8,23),p(-8,39),Y,2);d.rectangle((*p(-36,35),*p(20,70)),Y);poly('#FFE088',(-36,35),(-8,55),(20,35))
 if k>.55:text(*p(-8,54),'0/1',21*k,D,mono=True)
def truck(x,y,k,brick=False):
 def p(u,v):return (x+k*u,y+k*v)
 def rect(a,b,u,v,c,o=None):d.rounded_rectangle((*p(a,b),*p(u,v)),max(1,int(5*k)),c,o,max(1,int(3*k)))
 rect(-290,-40,287,-18,'#4D6682');rect(-300,-215,123,-48,'#142842',P if brick else C);rect(136,-177,223,-40,P if brick else C);d.polygon([p(218,-171),p(249,-149),p(279,-86),p(289,-37),p(216,-37)],P if brick else C);d.polygon([p(186,-151),p(237,-151),p(260,-99),p(186,-99)],'#10233C');rect(150,-150,176,-100,'#193650');rect(272,-72,295,-55,Y);rect(184,-86,210,-81,D)
 for i in range(8):
  for j in range(4):
   u=-286+i*50;v=-201+j*37;rect(u,v,u+44,v+30,'#A36974' if brick else '#24425C',M if brick else '#427895')
   if not brick:rect(u+6,v+7,u+35,v+10,M);dot(*p(u+35,v+22),3*k,G if (i+j)%4 else Y)
 for u in (-242,-177,67,225):
  for r,c in [(33,D),(25,M),(19,'#23405C'),(8,A)]:dot(*p(u,-7),k*r,c)
def chip(t,k):
 for j in range(4):
  def p(x,y):return 355+k*(x*cos(j*pi/2)-y*sin(j*pi/2)),350+k*(x*sin(j*pi/2)+y*cos(j*pi/2))
  for i in range(-4,5):
   a,b,e=p(123,i*23),p(153,i*23),p(214,i*39);line(a,b,Y,3);wire(b,e,Y,t+i/9,3);dot(*e,5,Y)
 for a,c in [(125,C),(111,'#34506C'),(93,Y)]:box(355-a*k,350-a*k,2*a*k,2*a*k,c,r=round(k*14))
 text(355,350,'GPU',54*k,Y,mono=True)
def draw(n,t):
 global d
 r=rows[n-1];dur=r['duration'];u=t/dur;subs=r['subtitles'];s=max(i for i,v in enumerate(subs) if v['start']<=t);beat=lambda i,l=1:ease_in_out_cubic((t-subs[i]['start'])/l)
 im=bg.copy();d=ImageDraw.Draw(im,'RGBA');text(56,53,f'0{n} / 08',24,C,'lm',True);text(206,52,titles[n-1],33,A,'lm');text(1222,53,'欧几里得张量几何   /   EP 01',19,M,'rm');line((55,91),(1225,91),'#2A3A50',2);line((55,91),(55+1170*u,91),C,3)
 if n==1:
  if t<1.6:text(640,329,'当信息有了长度',80,A);text(640,430,'EP 01    /    从「鸽子协议」到「比特·米」',31,C)
  else:
   tri(640-254*beat(2),t,'base',3*ease_in_out_cubic((t-1.6)/4))
   if beat(2)>.98:text(922,240,'共享随机密码',34,M);text(922,350,'1 bit',103,Y,mono=True);text(922,470,'光纤总长度最短是多少？',30,A)
 elif n==2:
  h=beat(2,1.5);tri(355,t,'star' if h>.35 else 'chain',2*ease_in_out_cubic(t/3));text(930,206,'光纤总长度',29,M);text(930,313,'2.0 m' if not h else ('√3 ≈ 1.732 m' if h==1 else f'{2-.268*h:.3f} m'),59,C if h else G);text(930,448,'费马点  /  三路分线' if h>.35 else 'A → B → C',32,A)
 elif n==3:
  text(344,310,'1.732 m',90,M,mono=True);text(344,190,'物理线网',29,M);h=beat(5,.6)
  if h:line((145,377),mix((145,377),(550,237),h),F,9)
  if h>.5:text(913,307,'1.5 ?',max(1,147*ease_out_back((h-.5)*2)),Y,mono=True);text(913,190,'每比特平均成本',29,Y)
  else:text(910,306,'?',155,Y)
  a=beat(2,5);text(640,479,f'打包  {int(a*1e6):,}  次任务',29,A)
  for i in range(80):d.rectangle((161+i*12,524,169+i*12,540),G if i<80*a else '#314256')
 elif n==4:
  text(945,166,'RFC 1149 · 鸽子协议 (1990)',30,Y);h=beat(5,4);bird(202+310*h,252+6*sin(t*3),1.22,t)
  for i in range(11):line((98+i*51,361),(98+i*51,345 if i%5==0 else 352),M,2)
  line((98,361),(608,361),M,2);text(353,387,'10 m',24,C,mono=True);text(948,277,'1 bit × 10 m = 10 bit·m',34,C,mono=True)
  if s>=4:
   for j in range(10):bird(122+j%5*96+54*h,459+j//5*70,.38,t+j)
   text(948,476,'10 bit × 1 m = 10 bit·m',34,G,mono=True);text(355,583,'每只飞 1 m',22,G)
 elif n==5:
  h=beat(6,2.4)
  if h<.5:
   k=1-1.85*h;line((80,491),(671,491),C,3)
   for j in range(7):
    x=80+(j*85-t*120)%560;line((x,515),(x+34,515),M,4)
   truck(319+73*clip(t/15),489-26*k,k);text(943,222,'1000 TB × 100 km',37,C,mono=True);text(943,299,'100 TB × 1000 km',37,M,mono=True);text(943,438,'100,000 TB·km',48,Y,mono=True)
  else:chip(t,.08+.92*ease_out_back(2*h-1));text(943,212,'数据量  ×  距离',31,M);text(943,333,'bit · m',92,Y,mono=True);text(943,448,'比特·米',39,A)
 elif n==6:
  tri(326,t,'star');text(930,169,'每比特成本   /   bit·m / bit',28,M)
  for j,(a,b,c) in enumerate([('点对点连线','2.0',G),('费马点路由器','1.732',C),('多拷贝编码极限','1.5',Y)]):
   if s<j:continue
   y=254+j*114;box(658,y-45,548,90,c,'#28251D' if j==2 else '#111E30');text(686,y,a,27,A,'lm');text(1175,y,b+' bit·m',35,c,'rm',True)
 elif n==7:
  h=beat(7,1.45)
  if h<.4:
   for x,c,label in [(60,F,'经典信息论（空间盲）'),(670,P,'经典几何学（信息盲）')]:box(x,137,550,432,c);text(x+275,193,label,30,c)
   for j,a in enumerate(['客厅  /  1 m','地球 → 火星']):
    y=300+154*j;text(107,y-34,a,23,M,'lm');wire((110,y+30),(376,y+30),F,t*.33);bird(151+170*(.5-.5*cos(t*1.4)),y+6,.42,t);text(496,y,'1 bit',48,A,mono=True)
   dot(111,484,14,C);dot(375,484,12,F);truck(925+35*sin(t),408,.62,True);line((731,426),(1154,426),P,4);text(945,498,'1.732 m  /  砖块不能编码',25,M)
  else:
   k=ease_in_out_cubic((h-.4)/.6)
   for j,c in enumerate([F,P]):dot(640+(j*2-1)*310*(1-k),292,120,None,c,3)
   if k>.75:
    text(640,290,'bit · m',52,Y,mono=True)
    for j,a in enumerate(['芯片布线','量子纠缠','金融网络']):
     x=300+j*340;wire((640,415),(x,485),[C,P,G][j],t*.5);box(x-118,486,236,77,[C,P,G][j]);text(x,524,a,30)
 else:
  if u<.91:
   tri(366,t,'gold',3*ease_in_out_cubic(t/6));text(936,217,'1 + 1 + 1 = 3',47,M,mono=True)
   if s>=2:text(936,316,'÷ 2',37,C);text(936,437,'1.5',124*ease_out_back(beat(2)),Y,mono=True)
   if s>=6:
    z=beat(6,3);x=668-505*z;y=378
    for j in range(int(22*z)):line((674-j*24,y),(661-j*24,y),A,3)
    for sign in (-1,1):
     v=sign*(19+14*sin(6*t));line((x-90,y-v),(x+59,y+v),A,7);dot(x+72,y+v,17,None,C,6)
    dot(x,y,7,Y)
  else:text(640,253,'下集预告：EP02',40,C);text(640,384,'随机切一刀！',81,Y)
 # Thresholded bloom at reduced resolution.
 small=im.resize((320,180),Image.Resampling.BILINEAR).point(lambda v:max(0,v-54));glow=small.filter(ImageFilter.GaussianBlur(3.4));im=ImageChops.add(im,glow.point(lambda v:v*.64).resize((W,H),Image.Resampling.BILINEAR));d=ImageDraw.Draw(im,'RGBA')
 if n!=1 or t>1.6:
  a=subs[s]['text'];lines=[a]
  if len(a)>26:
   j=min(range(len(a)-26,27),key=lambda i:(a[i-1] not in '，。；：、',abs(i-len(a)/2)));lines=[a[:j],a[j:]]
  d.rounded_rectangle((100,611,1180,705),20,(3,8,18,205),(74,108,148,100),1)
  for j,a in enumerate(lines):text(640,658+(j-(len(lines)-1)/2)*39,a,31,A)
 return Image.blend(bg,im,min(1,t/.35,(dur-t)/(.8 if n==8 else .28)))
def preview():
 Path('preview').mkdir(exist_ok=True);board=Image.new('RGB',(1612,1830),'#394659')
 for j,s in enumerate([3,4,8,6,3,4,6,7]):
  a=rows[j]['subtitles'][s];im=draw(j+1,(a['start']+a['end'])/2);im.save(f'preview/scene_{j+1:02}.png');board.paste(im.resize((800,450),Image.Resampling.LANCZOS),(4+804*(j%2),6+456*(j//2)))
 board.save('preview_storyboard.png')
def soundtrack():
 voice=np.concatenate([decode(r['file']) for r in rows]);music=np.zeros_like(voice)
 for i,a in enumerate(range(0,len(voice),4*R)):
  b=music[a:a+6*R];t=np.arange(len(b))/R;env=np.sin(pi*t/6)**2
  for j,f in enumerate([(147,220,330,440),(123.47,185,294,370),(98,147,247,330),(110,165,247,330)][i%4]):
   b+=.007*env*np.sin(2*pi*f*t+.2*np.sin(2*t));v=np.maximum(0,t-j*.78);b+=.009*np.exp(-3*v)*np.sin(4*pi*f*v)
 a=round((rows[-1]['start']+rows[-1]['subtitles'][7]['start'])*R);v=np.arange(2400)/R;music[a:a+2400]+=.045*np.random.default_rng(9).normal(size=len(v))*np.exp(-45*v);music[-R:]*=np.linspace(1,0,R)
 with wave.open('mix.wav','wb') as w:w.setparams((1,2,R,0,'NONE',''));w.writeframes((np.clip(voice+music,-.98,.98)*32767).astype('<i2').tobytes())
def full():
 soundtrack();p=sp.Popen([ff,'-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r','30','-i','-','-i','mix.wav','-c:v','libx264','-preset','fast','-crf','17','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart','ep1.mp4'],stdin=sp.PIPE)
 for j,r in enumerate(rows):
  for k in range(ceil(30*r['start']),ceil(30*(rows[j+1]['start'] if j<7 else T['total']))):p.stdin.write(draw(j+1,k/30-r['start']).tobytes())
 p.stdin.close();assert not p.wait()
if __name__=='__main__':
 p=argparse.ArgumentParser();g=p.add_mutually_exclusive_group(required=True);g.add_argument('--full',action='store_true');g.add_argument('--preview',action='store_true');full() if p.parse_args().full else preview()
