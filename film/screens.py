import sys
from PIL import Image,ImageDraw,ImageFont
fonts,dest=sys.argv[1:3]
K=4
GROUND,LIFTED,RIM,BRIGHT,QUIET=(16,16,18),(42,42,47),(48,48,53),(243,243,245),(163,163,172)
RED,AMBER=(224,27,53),(240,185,90)
DARK=dict(back=(16,16,18),side=(23,23,26),pick=(48,48,54),ink=BRIGHT,soft=QUIET,line=(58,58,64))
LIGHT=dict(back=(236,236,240),side=(220,220,226),pick=(198,198,207),ink=(22,22,26),soft=(98,98,108),line=(180,180,190))
def face(size,weight):return ImageFont.truetype(f'{fonts}/inter-{weight}.ttf',size*K)
class Page:
    def __init__(s,w,h,fill):s.im=Image.new('RGB',(w*K,h*K),fill);s.d=ImageDraw.Draw(s.im)
    def box(s,x,y,w,h,r,fill,line=None,lw=0):s.d.rounded_rectangle([x*K,y*K,(x+w)*K-1,(y+h)*K-1],r*K,fill,line,int(lw*K))
    def text(s,x,y,t,size,fill,weight='regular',anchor='lm'):s.d.text((x*K,y*K),t,font=face(size,weight),fill=fill,anchor=anchor)
    def save(s,name):s.im.resize((s.im.width//2,s.im.height//2),Image.LANCZOS).save(f'{dest}/{name}.png')
def settings(name,c,on):
    p=Page(960,540,c['back']);p.box(0,0,232,540,0,c['side'])
    p.text(30,44,'Settings',22,c['soft'],'medium')
    for i,t in enumerate(('Sound','Display','Colors','Background','Privacy')):
        y=84+62*i
        if i==2:p.box(14,y,204,50,9,c['pick'])
        p.text(32,y+25,t,25,c['ink'],'semibold' if i==2 else 'regular')
    p.text(280,72,'Colors',42,c['ink'],'semibold')
    for i,side in enumerate((LIGHT,DARK)):
        x=280+324*i;hit=i==on
        p.box(x,136,300,214,14,side['side'],RED if hit else c['line'],5 if hit else 2)
        p.box(x+44,176,212,134,9,side['back'],side['line'],1.5)
        p.box(x+64,200,104,13,6,side['soft']);p.box(x+64,228,164,13,6,side['line']);p.box(x+64,256,136,13,6,side['line'])
        p.text(x+4,384,('Light','Dark')[i],27,c['ink'],'semibold' if hit else 'regular')
    p.text(280,452,'Accent',25,c['soft'])
    for i,q in enumerate((RED,(196,120,40),(70,130,110),(80,96,160))):p.box(396+58*i,433,38,38,19,q)
    p.save(name)
def mail(name,gone):
    c=DARK;p=Page(960,540,c['back'])
    p.text(48,46,'New mail',22,c['soft'],'medium')
    for y,a,b in((104,'To','Sam'),(158,'Subject','Notes from today')):p.text(48,y,a,27,c['soft']);p.text(190,y,b,27,c['ink'],'medium')
    p.box(48,196,864,2,0,c['line'])
    for i,t in enumerate(('Launch moves to Tuesday.','Robin tests the installer.','Next call at ten.')):p.text(48,240+50*i,t,28,c['ink'])
    p.box(48,440,170,62,11,c['pick'] if gone else BRIGHT);p.text(133,471,'Sent' if gone else 'Send',27,c['ink'] if gone else GROUND,'semibold','mm')
    p.save(name)
def card():
    p=Page(640,290,GROUND)
    p.text(32,42,'Mail',21,QUIET,'medium')
    p.text(32,92,'Blood Drive wants to click "Send"',33,BRIGHT,'semibold')
    p.text(32,136,'The control says "send".',22,QUIET)
    p.box(32,232,170,5,2,LIFTED);p.box(32,232,128,5,2,AMBER)
    p.box(232,204,180,58,11,LIFTED);p.text(322,233,"Don't allow",23,BRIGHT,'medium','mm')
    p.box(428,204,180,58,11,BRIGHT);p.text(518,233,'Allow once',23,GROUND,'semibold','mm')
    p.save('card')
sizes=[]
def bubble(name,text,tint=BRIGHT,steps=False):
    w=round(face(40,'medium').getlength(text)/K)+2;words=text.split()
    for n in range(1,len(words)+1) if steps else [len(words)]:
        p=Page(w,60,GROUND);p.text(1,30,' '.join(words[:n]),40,tint,'medium');p.save(f'{name}{n if steps else ""}')
    sizes.append(f'size {name} {w} {len(words)}')
settings('light',LIGHT,0);settings('dark',DARK,1);mail('mail',False);mail('sent',True);card()
bubble('ask1_','Make my screen dark',steps=True);bubble('ask2_','Where do I change the wallpaper?',steps=True);bubble('ask3_','Send my notes to Sam',steps=True)
bubble('say1','Dark mode is on.');bubble('say2','Right here, under Background.');bubble('say3','Sent.');bubble('busy','Using your PC',QUIET)
p=Page(300,110,(26,26,29));p.text(150,55,'Right Ctrl',50,BRIGHT,'medium','mm');p.save('key')
p=Page(300,110,(224,14,26));p.text(150,55,'Right Ctrl',50,(255,255,255),'medium','mm');p.save('keydown')
print('\n'.join(sizes))
