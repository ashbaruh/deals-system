"""Screen-recorded demo of the amplifier tool, 16:9, captions burned in (Ash, 2.1.2027, channel Next-Gen Audio Tuning).
Serve public/ on :8123, then: python3 video/tool_demo.py [pre]  (pre = preview frames only). Output pic.mp4, no sound.
Read the tool result first and rewrite hook and captions: every figure on a card must be on the filmed page."""
import sys,subprocess,base64
from playwright.sync_api import sync_playwright as P
PRE=len(sys.argv)>1; FPS=30; k=0; nf=0; marks=[]
enc=None if PRE else subprocess.Popen('ffmpeg -v error -y -f image2pipe -c:v mjpeg -framerate 30 -i - -vf format=yuv420p -c:v libx264 -crf 17 -preset veryfast -pix_fmt yuv420p pic.tmp.mp4'.split(),stdin=subprocess.PIPE)
UI='''()=>{document.documentElement.style.scrollBehavior='auto';
const s=document.createElement('style');s.textContent=`::-webkit-scrollbar{display:none}
.vx{position:fixed;z-index:99999;pointer-events:none;box-sizing:border-box;font-family:inherit}
#vc{left:0;right:0;bottom:0;height:92px;background:#0b1f3a;color:#fff;display:flex;align-items:center;justify-content:center;font-size:31px;font-weight:700;text-align:center;letter-spacing:-.3px}
#vc b{color:#5ee0cf;font-weight:800}
#vk{inset:0;background:#0b1f3a;color:#fff;display:flex;flex-direction:column;justify-content:center;padding:0 80px;gap:14px}
#vk .a{font-size:40px;font-weight:600;color:#c9d6e6}#vk .b{font-size:84px;font-weight:800;line-height:1.02;letter-spacing:-2px}#vk .b i{font-style:normal;color:#5ee0cf}#vk .c{font-size:30px;color:#c9d6e6}
#vh{border:4px solid #f2a900;border-radius:12px;opacity:0}
#vp{width:34px;height:34px;left:0;top:0}`;document.head.append(s);
for(const i of ['vh','vc','vp','vk']){const d=document.createElement('div');d.id=i;d.className='vx';document.body.append(d)}
vp.innerHTML='<svg viewBox="0 0 24 24" width="34" height="34"><path d="M4 2l15 12-7 1 4 7-3 1.500-4-7-5 5z" fill="#111" stroke="#fff" stroke-width="1.500"/></svg>';vc.style.display='none'}'''
ease=lambda t:t*t*(3-2*t)
with P() as p:
    b=p.chromium.launch();c=b.new_page(viewport={'width':960,'height':540},device_scale_factor=2)
    c.route('**/*',lambda r:r.continue_() if 'localhost' in r.request.url else r.abort())
    c.goto('http://localhost:8123/en/audio/amplifier-for-my-speakers.html?c=GBP');c.wait_for_timeout(2000);c.evaluate(UI)
    cur=[700,420]; sy=0
    def snap(path=None):
        global nf
        d=c.screenshot(type='jpeg',quality=92)
        if PRE: open(path,'wb').write(d)
        else: enc.stdin.write(d); nf+=1
    def run(sec,fn=lambda t:None,name=''):
        global k
        n=round(sec*FPS); marks.append((name,round(nf/FPS,2)))
        if PRE: fn(1.0);k+=1;snap(f'p{k:02d}.jpg');return
        if fn is None.__class__: pass
        for i in range(n): fn((i+1)/n); snap()
    def hold(sec,name=''):
        global nf
        marks.append((name,round(nf/FPS,2)))
        if PRE: return
        d=c.screenshot(type='jpeg',quality=92)
        for _ in range(round(sec*FPS)): enc.stdin.write(d); nf+=1
    js=c.evaluate
    def cap(h): js("h=>{vc.style.display='flex';vc.innerHTML='<span>'+h+'</span>'}",h)
    def scroll(y,sec,name=''):
        global sy_; y0=js('scrollY')
        run(sec,lambda t:js('y=>scrollTo(0,y)',y0+(y-y0)*ease(t)),name)
    def move(loc,sec=.6):
        q=loc.bounding_box();x1,y1=q['x']+min(q['width']*.6,120),q['y']+q['height']*.6;x0,y0=cur
        def f(t):
            e=ease(t);js('a=>{vp.style.transform=`translate(${a[0]}px,${a[1]}px)`}',[x0+(x1-x0)*e,y0+(y1-y0)*e])
        run(sec,f);cur[:]=[x1,y1]
    def box(sel_js,pad=8):
        js('''([s,p])=>{const e=eval(s),r=e.getBoundingClientRect();Object.assign(vh.style,{left:r.left-p+'px',top:r.top-p+'px',width:r.width+2*p+'px',height:r.height+2*p+'px',opacity:1})}''',[sel_js,pad])
    nobox=lambda:js('vh.style.opacity=0')
    card=lambda h:js("h=>{vk.style.opacity=1;vk.innerHTML=h}",h)
    js("vp.style.transform='translate(700px,420px)'")
    # hook
    card('<div class=a>KEF LS50 Meta. I said I had</div><div class=b>£800 for<br>an amp.</div>');hold(1.9,'hook1'); PRE and snap('p00a.jpg')
    card('<div class=a>KEF LS50 Meta. I said I had £800.</div><div class=b>Its answer<br>starts at <i>£379.</i></div>');hold(2.3,'hook2'); PRE and snap('p00b.jpg')
    cap('Step 1: <b>your speakers</b>')
    c.evaluate('scrollTo(0,130)')
    run(.35,lambda t:js('o=>vk.style.opacity=o',1-t),'form')
    inp=c.get_by_placeholder('Type a brand or model').first
    move(inp);inp.focus();txt='KEF LS50 Meta'
    def ty(t):
        want=txt[:round(t*len(txt))];have=inp.input_value()
        if len(want)>len(have): c.keyboard.type(want[len(have):])
    if PRE: c.keyboard.type(txt)
    run(1.5,ty);c.keyboard.press('Enter');js('document.activeElement.blur()');c.wait_for_timeout(300);hold(.5)
    cap('Step 2: <b>budget, £800</b>')
    bt=lambda n:c.get_by_role('button',name=n,exact=True).first
    def click(l,h=.5): move(l);l.click();c.wait_for_timeout(250);js("y=>scrollTo(0,y)",js('scrollY'));hold(h)
    click(bt('£800'),.9); PRE and snap('p02b.jpg')
    cap('Step 3: <b>distance and country</b>')
    scroll(330,.6);click(bt('3 m'))
    se=c.locator('select').filter(has_text='Choose a country').first
    move(se);se.select_option(label='United Kingdom');c.wait_for_timeout(250);hold(.6)
    go=c.locator('button.go').first;scroll(460,.4);move(go);hold(.25);y=js('scrollY');PRE and snap('p03b.jpg')
    go.click();c.wait_for_timeout(1600);js('y=>scrollTo(0,y)',y);js("vp.style.display='none'")
    top=lambda s:js('s=>eval(s).getBoundingClientRect().top+scrollY',s)
    H=lambda s:f"[...document.querySelectorAll('main h3')].find(h=>h.innerText.includes('{s}'))"
    d=H('What your speakers ask')
    cap('The label says 8 ohm. They drop to <b>3.5</b>.')
    scroll(top(d)-90,1.0,'demand');box(f"[...({d}).parentElement.querySelectorAll('li')].find(l=>l.innerText.includes('3.5'))",5);hold(3.6);PRE and snap('p05b.jpg');nobox()
    for m,t,s in (('Denon PMA-600NE','<b>£399.</b> Denon PMA-600NE',3.8),('Marantz PM6007','<b>£379.</b> Marantz PM6007',3.8),('Mission 778X','<b>£549.</b> Mission 778X. Still a tie',3.8)):
        h=H(m);cap(t);scroll(top(h)-70,1.1,m)
        box(f"[...({h}).closest('article,section,div').querySelectorAll('*')].filter(e=>/^Price\\s+£/.test(e.innerText||'')&&e.getBoundingClientRect().width<300).pop()",9);hold(s);PRE and snap(f'q{m[:3]}.jpg');nobox()
    e="[...document.querySelectorAll('main p,main li,main div')].filter(x=>/^156 models examined/.test(x.innerText||'')).pop()"
    cap('156 checked. 56 had <b>no proven rating</b> for this load.')
    scroll(top(e)-190,1.2,'156');box(e,8);hold(4.4);PRE and snap('q156.jpg');nobox()
    e2="[...document.querySelectorAll('main p')].filter(x=>/^The match covers safety/.test(x.innerText||'')).pop()"
    cap('It matches power and load, <b>not sound</b>. Listen first.')
    scroll(top(e2)-190,.6,'limits');box(e2,8);hold(3.6);PRE and snap('qlim.jpg');nobox()
    card('<div class=a>Which amp fits</div><div class=b>your<br>speakers?</div><div class=b style="font-size:46px;letter-spacing:-.5px;margin-top:14px"><i>dealim.net/en/audio-setup</i></div><div class=c>Free. No sign-up. No buy links.</div>')
    run(.3,lambda t:js('o=>vk.style.opacity=o',t),'end');hold(5)
if enc:
    enc.stdin.close();assert enc.wait()==0;subprocess.run(['mv','pic.tmp.mp4','pic.mp4'])
print(nf/FPS,[m for m in marks if m[0]])
