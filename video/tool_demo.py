"""Series "Best Amp for <speaker>": films the real tool (Ash, 2.1.2027). Channel Next-Gen Audio Tuning (16:9) and TikTok (9:16).
  cd public && python3 -m http.server 8123 &   then   python3 video/tool_demo.py <key> <h|v> <out.mp4> [pre]
Picks, prices, watts and the "left out" count are read from the page and the catalogue, never typed here. Output has a silent sound track: add music on the platform."""
import sys,subprocess,json,re,os
from playwright.sync_api import sync_playwright as P
V={ # speaker, short name, budget, currency, country, text of the line to mark, caption for it, [extra caption on pick n]
 'ls50':('KEF LS50 Meta','KEF LS50 Meta',800,'GBP','United Kingdom','3.5 ohm','The label says 8 ohm. They drop to <b>3.5</b>.',{}),
 'r3':('KEF R3 Meta','KEF R3 Meta',1500,'GBP','United Kingdom','3.2 ohm','The label says 4 ohm. They drop to <b>3.2</b>.',{}),
 'linton':('Wharfedale Linton','Wharfedale Linton',1500,'GBP','United Kingdom','3.5 ohm','The label says 6 ohm. They drop to <b>3.5</b>.',{}),
 'forte':('Klipsch Forte IV','Klipsch Forte IV',1500,'USD','United States','lowest impedance','No lowest-ohm figure found. <b>Play it safe.</b>',{}),
 'elac':('ELAC Debut 3.0 DB63 (B6.3)','ELAC Debut 3.0',1000,'GBP','United Kingdom','recommends','The maker suggests <b>20 to 140 W</b>.',{}),
}
key,fmt,out=sys.argv[1:4];PRE=len(sys.argv)>4;SP,NAME,BUD,CUR,CO,MARK,MCAP,_=V[key];vert=fmt=='v';sym={'GBP':'£','USD':'$'}[CUR];money=f'{sym}{BUD:,}'
W,H=(540,960) if vert else (960,540);T=262 if vert else 70;FPS=30;nf=0;pn=0
cat={i['brand']+' '+i['model']:i for i in json.load(open(os.environ.get('CAT','gear/catalog.json')))['items']}
def watts(n):
    f=cat[n]['f'];k=next((k for k in('w4','w6','w8') if k in f),None);return f"{f[k]['v']} W into {k[1]} ohm" if k else ''
CSS='''::-webkit-scrollbar{display:none}html{scroll-behavior:auto!important}
.vx{position:fixed;z-index:99999;pointer-events:none;box-sizing:border-box;font-family:inherit}
#vc{left:0;right:0;background:#0b1f3a;color:#fff;display:none;flex-direction:column;align-items:center;justify-content:center;text-align:center;font-weight:700;line-height:1.12}
#vc b{color:#5ee0cf;font-weight:800}#vc small{color:#c9d6e6;font-weight:600}
#vk{inset:0;background:#0b1f3a;color:#fff;display:flex;flex-direction:column;justify-content:center;gap:14px}#vk i{font-style:normal;color:#5ee0cf}#vk .a,#vk .c{color:#c9d6e6;font-weight:600}#vk .b{font-weight:800;line-height:1.03;letter-spacing:-2px}#vk .u{font-weight:800;color:#5ee0cf}
#vh{border:4px solid #f2a900;border-radius:12px;opacity:0}#vp{width:34px;height:34px;left:0;top:0}'''+('''
#vc{top:0;height:244px;padding:118px 26px 8px;font-size:30px;gap:5px}#vc small{font-size:19px}#vk{padding:0 40px 90px}#vk .a{font-size:34px}#vk .b{font-size:70px}#vk .c{font-size:25px}#vk .u{font-size:33px}''' if vert else '''
#vc{bottom:0;height:96px;font-size:30px;gap:3px}#vc small{font-size:17px}#vk{padding:0 80px}#vk .a{font-size:40px}#vk .b{font-size:82px}#vk .c{font-size:27px}#vk .u{font-size:44px}''')
enc=None if PRE else subprocess.Popen(f'ffmpeg -v error -y -f image2pipe -c:v mjpeg -framerate 30 -i - -vf format=yuv420p -c:v libx264 -crf 20 -preset medium -pix_fmt yuv420p {out}.tmp.mp4'.split(),stdin=subprocess.PIPE)
ease=lambda t:t*t*(3-2*t)
with P() as p:
    b=p.chromium.launch();c=b.new_page(viewport={'width':W,'height':H},device_scale_factor=2)
    c.route('**/*',lambda r:r.continue_() if 'localhost' in r.request.url else r.abort())
    c.goto(f'http://localhost:8123/en/audio/amplifier-for-my-speakers.html?c={CUR}');c.wait_for_timeout(2000);js=c.evaluate
    js('''s=>{const e=document.createElement('style');e.textContent=s;document.head.append(e);for(const i of ['vh','vc','vp','vk']){const d=document.createElement('div');d.id=i;d.className='vx';document.body.append(d)}
    vp.innerHTML='<svg viewBox="0 0 24 24" width="34" height="34"><path d="M4 2l15 12-7 1 4 7-3 1.500-4-7-5 5z" fill="#111" stroke="#fff" stroke-width="1.500"/></svg>'}''',CSS)
    cur=[W*.7,H*.75];js("a=>{vp.style.transform=`translate(${a[0]}px,${a[1]}px)`}",cur)
    def shot(): return c.screenshot(type='jpeg',quality=92)
    def run(sec,f):
        global nf
        if PRE: f(1.0);return
        for i in range(round(sec*FPS)): f((i+1)/round(sec*FPS));enc.stdin.write(shot());nf+=1
    def hold(sec,key_=False):
        global nf,pn
        d=shot()
        if PRE:
            if key_: pn+=1;open(f'{out}.{pn:02d}.jpg','wb').write(d)
            return
        for _ in range(round(sec*FPS)): enc.stdin.write(d);nf+=1
    def cap(h,s='dealim.net/en/audio-setup'): js("a=>{vc.style.display='flex';vc.innerHTML='<span>'+a[0]+'</span><small>'+a[1]+'</small>'}",[h,s])
    def scroll(y,sec):
        y0=js('scrollY');run(sec,lambda t:js('y=>scrollTo(0,y)',y0+(y-y0)*ease(t)))
    top=lambda s:js('s=>eval(s).getBoundingClientRect().top+scrollY',s)
    def to(s,sec,off=0): scroll(max(0,top(s)-T-off),sec)
    def move(l,sec=.5):
        q=l.bounding_box();x1,y1=q['x']+min(q['width']*.6,120),q['y']+q['height']*.6;x0,y0=cur
        run(sec,lambda t:js('a=>{vp.style.transform=`translate(${a[0]}px,${a[1]}px)`}',[x0+(x1-x0)*ease(t),y0+(y1-y0)*ease(t)]));cur[:]=[x1,y1]
    def box(s,pad=6): js('''([s,p])=>{const r=eval(s).getBoundingClientRect();Object.assign(vh.style,{left:r.left-p+'px',top:r.top-p+'px',width:r.width+2*p+'px',height:r.height+2*p+'px',opacity:1})}''',[s,pad])
    nobox=lambda:js('vh.style.opacity=0');card=lambda h:js("h=>{vk.style.opacity=1;vk.innerHTML=h}",h)
    # dry run on a second page: what does the tool really answer?
    d=b.new_page();d.route('**/*',lambda r:r.continue_() if 'localhost' in r.request.url else r.abort())
    d.goto(f"http://localhost:8123/en/audio/amplifier-for-my-speakers.html?b={BUD}&c={CUR}&m=3&sp={cat[SP]['id']}&co={'GB' if CUR=='GBP' else 'US'}");d.wait_for_timeout(1500)
    t=d.inner_text('main');picks=re.findall(r'\n(?:Equal match|Best match|Best documented[^:\n]*|Second choice|Third choice): ([^\n]+)\n[\s\S]*?\nPrice\n([^\n]+)',t);tie=t.count('Equal match:')==len(picks)
    left=re.search(r'(\d+) models examined\. Left out: (\d+) without a proven rating',t).groups();d.close()
    low=min(picks,key=lambda x:float(re.sub(r'[^\d.]','',x[1])))[1].replace('≈ ','')
    print(key,picks,left,'tie',tie,'low',low);assert len(picks)==3 and tie
    hold_hook=1.9
    card(f'<div class=a>What is the</div><div class=b>best amp for<br><i>{NAME}?</i></div>');hold(2.0,True)
    card(f'<div class=a>Budget: {money}. I checked {left[0]} amps.</div><div class=b>The top 3<br>start at <i>{low}.</i></div>');hold(2.3,True)
    cap('1. <b>Your speakers</b>');inp=c.get_by_placeholder('Type a brand or model').first;js('y=>scrollTo(0,y)',max(0,inp.bounding_box()['y']-T-45))
    run(.3,lambda t:js('o=>vk.style.opacity=o',1-t));move(inp);inp.focus()
    def ty(t):
        w=SP[:round(t*len(SP))];h=inp.input_value()
        if len(w)>len(h): c.keyboard.type(w[len(h):])
    run(1.3,ty);c.keyboard.press('Enter');js('document.activeElement.blur()');c.wait_for_timeout(300);hold(.4,True)
    bt=lambda n:c.get_by_role('button',name=n,exact=True).first
    cap(f'2. <b>Budget: {money}</b>')
    if bt(money).count(): move(bt(money));bt(money).click()
    else:
        n=c.locator('input[type=number]:visible').filter(has_not_text='zz').nth(0);n=c.locator('fieldset',has_text='Budget for the amplifier only').locator('input').first
        move(n);n.fill(str(BUD));n.dispatch_event('change')
    c.wait_for_timeout(300);js('document.activeElement.blur()');hold(.6,True)
    cap('3. <b>Distance and country</b>');scroll(js('scrollY')+150,.5);move(bt('3 m'));bt('3 m').click();c.wait_for_timeout(200);hold(.3)
    se=c.locator('select').filter(has_text='Choose a country').first;move(se);se.select_option(label=CO);c.wait_for_timeout(250);hold(.45)
    go=c.locator('button.go').first;scroll(js('scrollY')+130,.4);move(go);hold(.25,True);y=js('scrollY');go.click();c.wait_for_timeout(1600);js('y=>scrollTo(0,y)',y);js("vp.style.display='none'")
    h3=lambda s:f"[...document.querySelectorAll('main h3')].find(h=>h.innerText.includes({json.dumps(s)}))"
    D=h3('What your speakers ask');cap(MCAP);to(D,.9,24);box(f"[...({D}).parentElement.querySelectorAll('li,p')].find(l=>l.innerText.includes({json.dumps(MARK)}))",5);hold(3.3,True);nobox()
    for n,(m,pr) in enumerate(picks):
        h=h3(': '+m);cap(f'<b>{pr}</b> {m}',watts(m));to(h,1.0,16)
        box(f"[...({h}).closest('article,section,div').querySelectorAll('*')].filter(e=>/^Price\\s+\\S/.test(e.innerText||'')&&!/match/.test(e.innerText)).pop()",8);hold(3.1,True);nobox()
    E1=f"[...document.querySelectorAll('main p,main li,main div')].filter(x=>/^{left[0]} models examined/.test(x.innerText||'')).pop()"
    cap(f'{left[0]} checked. {left[1]} had <b>no proven rating</b> for this load.');to(E1,1.1,60);box(E1,8);hold(3.4,True);nobox()
    E2="[...document.querySelectorAll('main p')].filter(x=>/^The match covers safety/.test(x.innerText||'')).pop()"
    cap('The top 3 are a tie, by power and load. <b>Not by sound.</b>');to(E2,.5,60);box(E2,8);hold(3.4,True);nobox()
    card('<div class=a>Next one:</div><div class=b>your<br>speakers?</div><div class=c>Write the model in the comments, or try it free:</div><div class=u>dealim.net/en/audio-setup</div>')
    run(.3,lambda t:js('o=>vk.style.opacity=o',t));hold(4.6,True)
if enc:
    enc.stdin.close();assert enc.wait()==0
    subprocess.run(f'ffmpeg -v error -y -i {out}.tmp.mp4 -f lavfi -i anullsrc=r=48000:cl=stereo -shortest -c:v copy -c:a aac -b:a 32k -movflags +faststart {out}'.split(),check=True);os.remove(out+'.tmp.mp4');print(out,nf/FPS,'s',os.path.getsize(out)//1000,'KB')
