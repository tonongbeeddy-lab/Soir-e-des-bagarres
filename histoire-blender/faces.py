# Génère les textures de visage (expressions) en PNG transparent
from PIL import Image, ImageDraw
import math, os
S=512
def base():
    im=Image.new('RGBA',(S,S),(0,0,0,0));return im,ImageDraw.Draw(im)
def eye(d,cx,cy,w,h,look=0,lid=0):
    d.ellipse([cx-w,cy-h,cx+w,cy+h],fill=(255,255,255,255),outline=(25,18,15,255),width=6)
    pr=int(w*.72);px=cx+look
    d.ellipse([px-pr,cy-pr+8,px+pr,cy+pr+8],fill=(55,32,20,255))
    d.ellipse([px-pr*.55,cy-pr*.55+8,px+pr*.55,cy+pr*.55+8],fill=(10,8,8,255))
    d.ellipse([px+pr*.1,cy-pr*.6,px+pr*.55,cy-pr*.15],fill=(255,255,255,255))
    if lid: d.rectangle([cx-w-6,cy-h-6,cx+w+6,cy-h+lid],fill=(0,0,0,0))
    # cils
    for k in range(3): a=-2.6+k*.35; d.line([cx-w*.4+k*w*.4,cy-h+2,cx-w*.4+k*w*.4+math.cos(a)*14,cy-h-14],fill=(25,18,15,255),width=5)
def brow(d,cx,cy,ang,flip):
    w=60;dx=math.cos(ang)*w;dy=math.sin(ang)*w*(1 if flip else -1)
    d.line([cx-dx,cy+dy,cx+dx,cy-dy],fill=(40,26,18,255),width=16)
def mouth(d,kind):
    c=(70,25,25,255)
    if kind=='smile': d.arc([196,300,316,380],20,160,fill=c,width=10)
    if kind=='grin':
        d.chord([186,290,326,400],0,180,fill=(120,30,35,255));d.rectangle([200,292,312,312],fill=(255,255,255,255));d.chord([220,350,292,400],180,360,fill=(220,90,100,255))
    if kind=='sad': d.arc([206,340,306,420],200,340,fill=c,width=10)
    if kind=='talk': d.ellipse([226,315,286,370],fill=(120,30,35,255));d.rectangle([232,316,280,326],fill=(255,255,255,255))
    if kind=='shock': d.ellipse([230,320,282,395],fill=(90,25,30,255))
    if kind=='neutral': d.line([220,345,292,345],fill=c,width=10)
    if kind=='angry': d.arc([206,345,306,420],200,340,fill=c,width=12)
EX={'smile':dict(m='smile',b=(.05,.05)),'grin':dict(m='grin',b=(.15,.15)),'sad':dict(m='sad',b=(-.35,-.35)),'talk':dict(m='talk',b=(.05,.05)),
    'shock':dict(m='shock',b=(.25,.25),big=1),'neutral':dict(m='neutral',b=(0,0)),'angry':dict(m='angry',b=(.45,.45)),'closed':dict(m='smile',b=(.05,.05),closed=1)}
os.makedirs('faces',exist_ok=True)
for name,e in EX.items():
    im,d=base()
    if e.get('closed'):
        for cx in (176,336): d.arc([cx-42,180,cx+42,250],200,340,fill=(25,18,15,255),width=10)
    else:
        h=62 if e.get('big') else 50
        eye(d,176,215,40,h);eye(d,336,215,40,h)
    a1,a2=e['b']
    brow(d,176,140,a1,False);brow(d,336,140,a2,True)
    d.ellipse([140,265,200,300],fill=(255,140,140,70));d.ellipse([312,265,372,300],fill=(255,140,140,70))
    mouth(d,e['m'])
    im.save(f'faces/{name}.png')
print('ok')
