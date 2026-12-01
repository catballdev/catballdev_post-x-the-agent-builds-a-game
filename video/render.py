from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import subprocess, shutil, math
W,H,FPS=1280,720,30
ROOT=Path(__file__).resolve().parent
FR=ROOT/'main_frames'
if FR.exists(): shutil.rmtree(FR)
FR.mkdir(parents=True)
BOLD='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
MONO='/usr/share/fonts/truetype/noto/NotoSansMono-Bold.ttf'
F=lambda p,s: ImageFont.truetype(p,s)
fbig=F(BOLD,104); fmed=F(BOLD,54); fcap=F(BOLD,31); fsmall=F(BOLD,27); fmono=F(MONO,21); fmono2=F(MONO,19)
WHITE=(255,255,255); PINK=(255,54,177); CYAN=(46,252,255); GOLD=(255,217,90)
game=sorted((ROOT/'frames_game').glob('frame_*.png'))
code_lines=['function spawn(type){','  items.push({type,x:40+rand()*(W-80),y:-34});','let near = Math.abs(dx) < player.w*.48 + o.r;','if(o.type === \'star\'){ score += 10; flash = .18; }','if(o.type === \'bomb\'){ lives--; shake = .34; }']
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def tb(d,xy,text,font,fill=WHITE,anchor='mm',stroke=0):
    d.text(xy,text,font=font,fill=fill,anchor=anchor,stroke_width=stroke,stroke_fill=(0,0,0))
def cap(d,text):
    d.rounded_rectangle((260,648,1020,699),25,fill=(0,0,0,190),outline=(255,255,255,70),width=2)
    tb(d,(640,674),text,fcap,WHITE)
def bg_grid(im,t):
    d=ImageDraw.Draw(im,'RGBA')
    for y in range(0,H,48): d.line((0,y,W,y),fill=(20,70,110,55),width=1)
    for x in range(0,W,54): d.line((x+math.sin(t+x)*8,0,x,H),fill=(20,70,110,55),width=1)
def claim(t):
    im=Image.new('RGB',(W,H),(0,0,0)); d=ImageDraw.Draw(im,'RGBA')
    s=.82+.18*ease(t/.4); y=318-24*(1-ease(t/.4))
    font=F(BOLD,int(104*s)); tb(d,(640,y),'ONE PROMPT.',font,WHITE,stroke=2)
    d.rounded_rectangle((418,389,862,400),5,fill=PINK)
    tb(d,(640,438),'one prompt in. one playable game out.',fmono,(210,220,235))
    cap(d,'i gave my AI agent ONE prompt')
    return im
def process(t):
    im=Image.new('RGB',(W,H),(5,7,16)); bg_grid(im,t); d=ImageDraw.Draw(im,'RGBA')
    d.rounded_rectangle((110,82,1170,606),22,fill=(8,11,20,245),outline=(46,252,255,125),width=2)
    d.rectangle((110,82,1170,132),fill=(14,19,34,255))
    for i,c in enumerate([(255,95,112),(255,217,90),(75,255,176)]): d.ellipse((133+i*28,100,149+i*28,116),fill=c)
    tb(d,(640,108),'THE AGENT, AT WORK',fsmall,(220,250,255))
    prompt1='$ agent -- build a tiny browser game: catch falling stars, dodge the'
    prompt2='bombs. call it NEON STARFALL'
    typed=int(max(0,t-0.2)*38); y=171
    line1=prompt1[:min(len(prompt1),typed)]
    line2=prompt2[:max(0,min(len(prompt2),typed-len(prompt1)))]
    cursor='▋' if int(t*4)%2 else ''
    d.text((148,y),line1+(cursor if typed < len(prompt1) else ''),font=fmono,fill=(230,244,255))
    if typed >= len(prompt1): d.text((148,y+34),line2+cursor,font=fmono,fill=(230,244,255))
    if t>2.9: d.text((148,252),'writing game.html ...',font=fmono,fill=GOLD)
    n=max(0,min(len(code_lines),int((t-3.3)/.72)+1))
    for i,line in enumerate(code_lines[:n]):
        d.text((148,298+i*38),line,font=fmono2,fill=(145,255,196) if 'score' in line else (185,210,255))
    if t>7.1: d.text((148,530),'done: 1 file, 0 libraries',font=fmono,fill=CYAN)
    cap(d,'it wrote the whole game while i watched')
    return im
def fit_game(p):
    im=Image.open(p).convert('RGB')
    if im.size!=(W,H): im=im.resize((W,H),Image.Resampling.LANCZOS)
    canvas=Image.new('RGB',(W,H),(0,0,0))
    canvas.paste(im,(0,-26))
    return canvas
def gameplay(t):
    idx=min(len(game)-1,int((t/18)*len(game)))
    im=fit_game(game[idx]); d=ImageDraw.Draw(im,'RGBA')
    if t<3:
        d.rounded_rectangle((250,22,1030,83),30,fill=(0,0,0,178),outline=(46,252,255,150),width=2)
        tb(d,(640,53),'NEON STARFALL - it actually plays',fsmall,WHITE)
    caps=['catch a star: +10','dodge the bombs: 3 lives','no libraries. no network. one HTML file']
    cap(d,caps[min(2,int(t/6))])
    return im
def payoff(t):
    im=Image.new('RGB',(W,H),(0,0,0)); d=ImageDraw.Draw(im,'RGBA')
    lines=[('ONE PROMPT.',190),('ONE GAME.',302),('ZERO EXCUSES.',414)]
    for i,(txt,y) in enumerate(lines):
        a=ease((t-i*.38)/.45); x=640+(1-a)*(-220 if i%2==0 else 220)
        tb(d,(x,y),txt,F(BOLD,72),WHITE,stroke=2)
    tb(d,(640,532),'come build yours on make.fun',fsmall,(210,220,235))
    d.rounded_rectangle((405,585,875,596),5,fill=PINK)
    cap(d,'your agent could be next')
    return im
def frame(i):
    t=i/FPS
    if t<3: im=claim(t)
    elif t<11: im=process(t-3)
    elif t<29: im=gameplay(t-11)
    else: im=payoff(t-29)
    im.save(FR/f'f_{i:04d}.png',quality=95)
for i in range(36*FPS):
    if i%90==0: print('frame',i)
    frame(i)
subprocess.run(['ffmpeg','-y','-framerate','30','-i',str(FR/'f_%04d.png'),'-i',str(ROOT/'music.wav'),'-t','36','-c:v','libx264','-pix_fmt','yuv420p','-c:a','aac','-shortest',str(ROOT/'main.mp4')],check=True)
print('wrote',ROOT/'main.mp4')
