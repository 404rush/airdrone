"""Test helpers for AirDrone. Loads the game from disk in headless Chrome with software WebGL.
three.js is served from tests/node_modules (npm install in this folder) so the tests run offline."""
import os, asyncio, json, time
HERE=os.path.dirname(os.path.abspath(__file__))
THREE=os.environ.get('THREE_DIR',os.path.join(HERE,'node_modules','three'))+'/'
FPS=float(os.environ.get('TEST_FPS','0') or 0)  # cap the frame rate to act like a slow CI runner, e.g. TEST_FPS=4
CHROME=os.environ.get('CHROME_PATH')  # optional: use an installed Chrome instead of Playwright's Chromium
async def open_game(p, path, w=1280, h=800, dpr=1, touch=False, query='?debug', init=''):
    b=await p.chromium.launch(executable_path=CHROME,args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--autoplay-policy=no-user-gesture-required'])
    ctx=await b.new_context(viewport={'width':w,'height':h},device_scale_factor=dpr,has_touch=touch,is_mobile=touch,accept_downloads=True)
    if FPS>0: await ctx.add_init_script("(()=>{const raf=window.requestAnimationFrame.bind(window);window.requestAnimationFrame=cb=>raf(t=>setTimeout(()=>cb(performance.now()),%d));})();"%int(1000/FPS))
    await ctx.add_init_script("window.__noAdapt=true;if(window.name!=='airdrone-test'){localStorage.clear();window.name='airdrone-test';}"+init)
    pg=await ctx.new_page();logs=[]
    pg.on('pageerror',lambda e:logs.append('PAGEERROR '+str(e)))
    pg.on('console',lambda m:logs.append('console.'+m.type+': '+m.text) if m.type in('error','warning') else None)
    async def route(r):
        u=r.request.url
        if 'three@0.160.0' in u:
            fp=THREE+u.split('three@0.160.0/',1)[1].split('?')[0]
            if os.path.exists(fp):return await r.fulfill(path=fp,content_type='application/javascript')
        if u.startswith('file://'):return await r.continue_()
        return await r.abort()
    await pg.route('**/*',route)
    await pg.goto('file://'+os.path.abspath(path)+query)
    for _ in range(240):
        if await pg.evaluate('!!window.__booted'):break
        await asyncio.sleep(.5)
    else: raise RuntimeError('no boot '+str(logs[:5]))
    await pg.add_script_tag(path=os.path.join(os.path.dirname(__file__),'pilot.js'))
    pg.set_default_timeout(120000)
    return b,pg,logs
async def vis(pg,id): return await pg.evaluate(f"(()=>{{const e=document.getElementById('{id}');return !!e&&!e.classList.contains('hidden')&&getComputedStyle(e).display!=='none';}})()")
async def btns(pg,id): return await pg.evaluate(f"[...document.querySelectorAll('#{id} button')].map(b=>b.textContent+(b.disabled?' (disabled)':''))")
async def click_text(pg,cont,text):
    ok=await pg.evaluate("([c,t])=>{const b=[...document.querySelectorAll('#'+c+' button')].find(b=>b.textContent.startsWith(t));if(!b||b.disabled)return false;b.click();return true;}",[cont,text])
    if not ok: raise RuntimeError(f'no button {text} in {cont}: {await btns(pg,cont)}')
async def wait_vis(pg,id,timeout=20):
    t=time.time()
    while time.time()-t<timeout:
        if await vis(pg,id):return True
        await asyncio.sleep(.25)
    return False
async def fly_demo(pg,speed=6,mode='SPORT',off=None,popt="{cap:2.6,k2:.5}",crash=False):
    """fly a full demo via scripted sticks in fast sim (no rendering); returns result"""
    return await pg.evaluate(f"""()=>{{const A=__air,S=A.state,D=A.D;S.mode='{mode}';A.arm();
      const p=__mkPilot(A,{json.dumps(off) if off else 'A.gates.map(()=>(Math.random()-.5)*.4)'},{speed},{popt});let t=0;
      while(t<150){{S.debugSticks=p();A.simTick(1/60);t+=1/60;if(D.crashed||(!D.armed&&t>2)||document.getElementById('result').classList.contains('hidden')===false)break;}}
      S.debugSticks=null;return {{t:+t.toFixed(1),crashed:D.crashed,reason:D.crashReason,next:S.nextGate,armed:D.armed,landed:D.landed}};}}""")
async def wait_for(pg,js,timeout=60,step=.15):
    """Poll a JS expression until it is truthy or the timeout (wall seconds) runs out, then return its last value.
    The game steps physics per rendered frame, so slow runners need conditions, not fixed sleeps."""
    t0=time.time()
    while True:
        v=await pg.evaluate(js)
        if v or time.time()-t0>timeout: return v
        await asyncio.sleep(step)