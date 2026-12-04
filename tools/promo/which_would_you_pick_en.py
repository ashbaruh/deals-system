from PIL import Image,ImageDraw,ImageFont
import subprocess,wave,math,struct,io,os
import pathlib,os
R_=str(pathlib.Path(__file__).resolve().parents[2]); os.makedirs('en',exist_ok=True)
def font(s):
    f=ImageFont.truetype(R_+'/webgen/Rubik.ttf',s); f.set_variation_by_axes([800]); return f
BG=(18,22,40);Y=(255,204,0)
def pin(k):
    h=subprocess.run(['git','-C',R_,'log','--all','-1','--pretty=%H','--diff-filter=AM','--',f'public/pins/*/{k}.jpg'],capture_output=True,text=True).stdout.strip()
    ls=subprocess.run(['git','-C',R_,'ls-tree','-r','--name-only',h,'public/pins'],capture_output=True,text=True).stdout.split()
    p=next(x for x in ls if x.endswith(f'/{k}.jpg'))
    im=Image.open(io.BytesIO(subprocess.run(['git','-C',R_,'show',f'{h}:{p}'],capture_output=True).stdout)).convert('RGB')
    c=Image.new('RGB',(840,860),'white'); c.paste(im.crop((80,180,920,980)),(0,60)); ImageDraw.Draw(c).ellipse((625,-35,885,225),fill='white'); return c
def t(d,y,s,sz,c='white',x=540,w=960):
    f=font(sz)
    while d.textlength(s,font=f)>w: sz-=2; f=font(sz)
    d.text((x,y),s,font=f,fill=c,anchor='mm')
def base():
    im=Image.new('RGB',(1080,1920),BG);d=ImageDraw.Draw(im)
    d.rounded_rectangle((70,200,1010,290),45,fill=(34,158,217));t(d,245,'Deals: dealim.net/en',52);return im,d
def badge(d,cx,cy,r,l):
    d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=Y);t(d,cy,l,int(r*1.25),BG,x=cx)
V={'gaming':('GAMING SETUP',[('3704353936','ATTACK SHARK magnetic keyboard'),('2706899994','ATTACK SHARK wireless mouse'),('3675906639','FiiO JD1 gaming earphones')]),
'coche':('FOR YOUR CAR',[('3701296572','Car seat cover'),('3709231875','Cup holder organizers (2 pcs)'),('3680323267','Clear protective car cover')]),
'cocina':('KITCHEN & COFFEE',[('3618950676','Espresso coffee distributor'),('3715732324','1.5 L camping kettle'),('3707609001','Silicone candy mold')]),
'mascotas':('FOR YOUR PET',[('3688662912','Suction cup cat toy'),('3672300649','Fleece dog bed'),('3645465484','Christmas pet sweater')]),
'escritorio':('YOUR DESK',[('3693466471','AJAZZ AKP button panel'),('3679917894','UGREEN laptop stand'),('2050165031','Levitating LED lamp')])}
for n,(key,(title,items)) in enumerate(V.items(),1):
    frames=[];clock=0;dings=[]
    def add(im,dur):
        global clock
        p=f'en/{key}{len(frames)}.png';im.save(p);frames.append((os.path.abspath(p),dur));clock+=dur
    pics=[pin(k) for k,_ in items]
    def overview(head,sub,last=False):
        im,d=base();t(d,380,head,76,Y);t(d,470,sub,50)
        for i,(p,(k,nm)) in enumerate(zip(pics,items)):
            y=540+i*320;d.rounded_rectangle((70,y,1010,y+300),30,fill='white')
            im.paste(p.crop((0,60,840,860)).resize((294,280)),(85,y+10))
            badge(d,450,y+150,55,'ABC'[i])
            words=nm.split();a=' '.join(words[:len(words)//2]);b=' '.join(words[len(words)//2:])
            t(d,y+120,a,40,BG,x=760,w=460);t(d,y+185,b,40,BG,x=760,w=460)
        return im,d
    im,d=overview('WHICH WOULD YOU PICK?',title);add(im,2.0)
    for i,(p,(k,nm)) in enumerate(zip(pics,items)):
        im,d=base();t(d,420,title,64,Y);im.paste(p,(120,550))
        badge(d,120+755,550+95,135,'ABC'[i]);t(d,1490,nm,60)
        dings.append(clock);add(im,3.0)
    im,d=overview('A, B or C?','Tell us in the comments')
    t(d,1555,'More deals: dealim.net/en',56,Y);t(d,1635,'Telegram: t.me/discount_deals_promo',44);t(d,1700,'#ad · Affiliate links on the site',32);add(im,4.5)
    open('en/list.txt','w').write(''.join(f"file '{p}'\nduration {u}\n" for p,u in frames)+f"file '{frames[-1][0]}'\n")
    R=44100;N=int(clock*R);a=[0.0]*N
    def tone(at,fr,dur,v):
        s=int(at*R)
        for j in range(int(dur*R)):
            if s+j<N:a[s+j]+=v*math.sin(2*math.pi*fr*j/R)*math.exp(-5*j/(dur*R))
    b=0.0
    while b<clock:tone(b,60,0.25,0.5);tone(b+0.25,220,0.08,0.08);b+=0.5
    for x in dings:
        for q,fr in enumerate((784,988,1319)):tone(x+q*0.09,fr,0.5,0.28)
    w=wave.open('en/a.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(R);w.writeframes(b''.join(struct.pack('<h',int(max(-1,min(1,v))*32000)) for v in a));w.close()
    subprocess.run(f'ffmpeg -y -loglevel error -f concat -safe 0 -i en/list.txt -i en/a.wav -vf fps=30,format=yuv420p -c:v libx264 -crf 24 -c:a aac -b:a 96k -t {clock} en/dia{n}_{key}.mp4',shell=True,check=True)
    print(key,clock)
S=Image.new('RGB',(5*360,3*640),'black')
for c,key in enumerate(V):
    for r,i in enumerate((0,1,4)): S.paste(Image.open(f'en/{key}{i}.png').resize((360,640)),(c*360,r*640))
S.save('en/preview.jpg')
