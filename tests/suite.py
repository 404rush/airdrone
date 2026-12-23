# Full click-through test of AirDrone. Usage: python3 suite.py [path/to/index.html] [group ...]
import asyncio, sys, json, time, os, traceback
from playwright.async_api import async_playwright
from lib import open_game, vis, btns, click_text, wait_vis, fly_demo, wait_for

PATH = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1].endswith('.html') else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'index.html')
ONLY = [a for a in sys.argv[1:] if not a.endswith('.html')]
RESULTS = []
def rec(name, ok, note=''):
    RESULTS.append((name, ok, note)); print(('PASS ' if ok else 'FAIL ') + name + ('  ' + note if note else ''), flush=True)

async def ev(pg, js, arg=None): return await pg.evaluate(js, arg) if arg is not None else await pg.evaluate(js)
async def key(pg, k, n=1):
    for _ in range(n): await pg.keyboard.press(k)
async def phase(pg): return await ev(pg, "__air.state.phase")
async def light(pg):  # Light graphics for speed
    await ev(pg, "document.querySelector('[data-k=quality] button[data-v=\"0\"]').click()")

async def t_boot(p):
    b, pg, logs = await open_game(p, PATH)
    n = await ev(pg, "document.querySelectorAll('#courseList tr').length")
    en = await ev(pg, "[!document.getElementById('startHands').disabled,!document.getElementById('startKeys').disabled]")
    rec('boot: 4 courses, start buttons enabled', n == 4 and all(en), f'{n} {en}')
    errs=[l for l in logs if ('PAGEERROR' in l or 'console.error' in l) and 'Failed to load resource' not in l]
    rec('boot: no console errors', not errs, str(errs[:3]))
    await b.close()

async def t_menu(p):
    b, pg, logs = await open_game(p, PATH)
    # every segmented option
    segs = await ev(pg, "[...document.querySelectorAll('.seg button')].map(b=>b.parentElement.dataset.k+':'+b.dataset.v)")
    for s in segs:
        k, v = s.split(':'); await pg.click(f'.seg[data-k="{k}"] button[data-v="{v}"]')
    st = await ev(pg, "[__air.state.session,__air.state.dist,__air.state.scheme,__air.state.quality]")
    rec('menu: segmented options all clickable', st == ['free', 2, 'tilt', 0], str(st))
    for s in ('[data-k=session] button[data-v=train]', '[data-k=dist] button[data-v="1"]', '[data-k=scheme] button[data-v=sticks]'): await pg.click(s)
    # course rows by click and keyboard
    for i in range(4):
        await pg.click(f'#courseList tr:nth-child({i+1})')
    rec('menu: course row click selects course', await ev(pg, "__air.course.id") == 'highlow')
    await pg.focus('#courseList tr:nth-child(2)'); await key(pg, 'Enter')
    await asyncio.sleep(.6)
    rec('menu: Enter on a course row selects it without starting a flight', await ev(pg, "__air.course.id") == 'slalom' and await phase(pg) == 'menu', await phase(pg))
    await pg.focus('#courseList tr:nth-child(1)'); await key(pg, 'Space'); await asyncio.sleep(.3)
    rec('menu: Space on a course row selects it', await ev(pg, "__air.course.id") == 'basics')
    # Tab moves focus in menu
    await pg.focus('#startKeys'); await key(pg, 'Tab')
    foc = await ev(pg, "document.activeElement.id||document.activeElement.tagName")
    rec('menu: Tab moves keyboard focus', foc != 'startKeys', foc)
    # settings from menu
    await pg.click('#menuCtrl'); ok = await vis(pg, 'settings')
    await pg.fill('#sSens', '1.5'); await pg.dispatch_event('#sSens', 'input')
    await pg.fill('#sSmooth', '2'); await pg.dispatch_event('#sSmooth', 'input')
    await pg.check('#sInvP'); await pg.check('#sInvR')
    c = await ev(pg, "[__air.CTRL.sens,__air.CTRL.invP,__air.CTRL.invR,+__air.CTRL.smooth.toFixed(2)]")
    dis = await ev(pg, "document.getElementById('calibBtn').disabled")
    await pg.click('#resetCtrl'); c2 = await ev(pg, "[__air.CTRL.sens,__air.CTRL.invP,__air.CTRL.smooth]")
    await pg.focus('#sSens'); v0 = await ev(pg, "+document.getElementById('sSens').value"); await key(pg, 'ArrowRight'); v1 = await ev(pg, "+document.getElementById('sSens').value")
    rec('settings: sliders, checkboxes, reset work', ok and c == [1.5, True, True, 1.08] and c2 == [1, False, 1.6] and dis, f'{c} {c2} calibDisabled={dis}')
    rec('settings: arrow keys adjust a focused slider', v1 > v0, f'{v0}->{v1}')
    await key(pg, 'Escape'); await asyncio.sleep(.2)
    esc = not await vis(pg, 'settings')
    if not esc: await pg.click('#closeSet')
    rec('settings: Escape closes the sheet', esc)
    rec('menu: no errors', not [l for l in logs if 'PAGEERROR' in l], str(logs[:3]))
    await b.close()

async def t_flight_keys(p):
    b, pg, logs = await open_game(p, PATH); await light(pg)
    await pg.click('#startKeys'); await asyncio.sleep(1.5)
    rec('keys: session starts', await phase(pg) == 'fly' and await vis(pg, 'hud'))
    # wait on the drone's state, not on the clock: physics only advances per rendered frame
    await key(pg, 'Space'); armed = await wait_for(pg, "__air.D.armed", 10)
    await key(pg, 'KeyT'); await wait_for(pg, "__air.D.pos.y>.8", 60)
    up = await ev(pg, "__air.D.pos.y")
    rec('keys: Space arms, T takes off', armed and up > .8, f'armed={armed} y={up:.2f}')
    y0 = await ev(pg, "__air.D.pos.y")
    await pg.keyboard.down('KeyW'); climbed = await wait_for(pg, f"__air.D.pos.y>{y0 + .3}", 40); await pg.keyboard.up('KeyW')
    await pg.keyboard.down('ArrowUp'); await wait_for(pg, "__air.D.stats.dist>.1", 40); await pg.keyboard.up('ArrowUp')
    await pg.keyboard.down('KeyD'); await asyncio.sleep(.5); await pg.keyboard.up('KeyD')
    dist = await ev(pg, "__air.D.stats.dist")
    rec('keys: sticks move the drone', climbed and dist > .1, f'climbed={climbed} dist={dist:.2f}')
    for k in ['KeyM', 'KeyM', 'KeyM', 'KeyM', 'KeyC', 'KeyC', 'KeyC', 'KeyC', 'KeyL', 'KeyL', 'KeyB', 'KeyB', 'KeyG', 'KeyG', 'KeyN', 'Tab', 'Tab', 'KeyQ', 'KeyE', 'KeyK']:
        await key(pg, k); await asyncio.sleep(.08)
    st = await ev(pg, "[__air.state.mode,__air.state.cam,__air.state.showPaths,__air.state.hud]")
    rec('keys: mode, camera, paths, boxes, ghost, hud toggles cycle back', st == ['POS', 0, True, True], str(st))
    await key(pg, 'KeyH'); await asyncio.sleep(.3); rth = await ev(pg, "!!__air.state.rth")
    await key(pg, 'KeyH'); await asyncio.sleep(.3); rth2 = await ev(pg, "!!__air.state.rth")
    rec('keys: H toggles return home', rth and not rth2)
    # pause sheet, each button
    await key(pg, 'Escape'); await asyncio.sleep(.3); p1 = await vis(pg, 'pause') and await ev(pg, "__air.state.paused")
    await key(pg, 'Space'); await asyncio.sleep(.2); a1 = await ev(pg, "__air.D.armed")
    await key(pg, 'KeyR'); await asyncio.sleep(.2); rr = await ev(pg, "__air.state.runId")
    rec('pause: Escape pauses, gameplay keys are ignored while paused', p1 and a1, f'paused={p1} stillArmed={a1}')
    await pg.click('#ctrlBtn'); s1 = await vis(pg, 'settings'); await key(pg, 'Escape'); await asyncio.sleep(.2)
    s2 = await vis(pg, 'settings'); p2 = await vis(pg, 'pause')
    rec('pause > hand controls > Escape returns to the pause sheet', s1 and not s2 and p2, f'{s1} {s2} {p2}')
    if s2: await pg.click('#closeSet')
    await pg.click('#resumeBtn'); await asyncio.sleep(.3)
    rec('pause: Resume', not await vis(pg, 'pause') and not await ev(pg, "__air.state.paused"))
    await key(pg, 'KeyP'); await pg.click('#restartBtn'); await asyncio.sleep(.3)
    rec('pause: Restart run', not await ev(pg, "__air.state.paused") and await ev(pg, "!__air.D.armed"))
    hb = await ev(pg, "!!document.getElementById('hudPause')")
    if hb:
        await pg.click('#hudPause'); await asyncio.sleep(.3)
        rec('hud: on-screen pause button opens the pause sheet', await vis(pg, 'pause'))
    else:
        rec('hud: on-screen pause button exists (touch users have no Escape key)', False)
        await key(pg, 'Escape')
    await pg.click('#menuBtn'); await asyncio.sleep(.5)
    rec('pause: Main menu', await phase(pg) == 'menu' and await vis(pg, 'menu'))
    rec('flight keys: no errors', not [l for l in logs if 'PAGEERROR' in l], str([l for l in logs if 'PAGEERROR' in l][:3]))
    await b.close()

async def t_training_flow(p):
    b, pg, logs = await open_game(p, PATH); await light(pg)
    await pg.click('#courseList tr:nth-child(3)'); await pg.click('#startKeys'); await asyncio.sleep(1)
    r1 = await fly_demo(pg); ok1 = await wait_vis(pg, 'result', 5)
    rec('demo 1 recorded', ok1 and not r1['crashed'], str(r1) + str(await btns(pg, 'resBtns')))
    # bogus restart after a finished run: arm again from the LAND pad and hop
    await asyncio.sleep(.8)
    bog = await ev(pg, """()=>{const A=__air,S=A.state,D=A.D;const n0=A.cur().eps.length;A.arm();let t=0;S.debugSticks={thr:1,yaw:0,pitch:0,roll:0};
      while(t<1.2){A.simTick(1/60);t+=1/60;}S.debugSticks={thr:-1,yaw:0,pitch:0,roll:0};while(t<6){A.simTick(1/60);t+=1/60;}S.debugSticks=null;return [n0,A.cur().eps.length,A.REC.on]}""")
    await asyncio.sleep(1)
    rec('a finished demo cannot be extended into a fake run by re-arming', bog[0] == bog[1] and not bog[2], str(bog))
    await click_text(pg, 'resBtns', 'Record another'); await asyncio.sleep(.5)
    r2 = await fly_demo(pg); ok2 = await wait_vis(pg, 'result', 5)
    rec('demo 2 recorded', ok2 and not r2['crashed'], str(r2))
    await click_text(pg, 'resBtns', 'Train policy'); tr = await wait_vis(pg, 'train', 3)
    await asyncio.sleep(.3); await click_text(pg, 'trBtns', 'Skip'); await asyncio.sleep(.5)
    tb = await btns(pg, 'trBtns')
    rec('training sheet opens, Skip finishes it', tr and any('Deploy' in x for x in tb), str(tb))
    await key(pg, 'Escape'); still = await vis(pg, 'train')
    rec('training: Escape does not hide the sheet into a paused game', still and not await vis(pg, 'pause'))
    await click_text(pg, 'trBtns', 'Deploy autonomously'); await asyncio.sleep(.5)
    dep = await ev(pg, """()=>{const A=__air,S=A.state,D=A.D;let t=0;while(t<120&&A.AUTO.phase!=='done'){S.debugSticks={thr:0,yaw:0,pitch:0,roll:0};A.simTick(1/60);t+=1/60;}S.debugSticks=null;return [t.toFixed(1),A.AUTO.phase,D.crashed,D.crashReason,S.nextGate]}""")
    okr = await wait_vis(pg, 'result', 5)
    rec('deploy runs to an end and shows a debrief', okr and dep[1] == 'done', str(dep) + str(await btns(pg, 'resBtns')))
    title = await ev(pg, "document.getElementById('resTitle').textContent")
    bb = await btns(pg, 'resBtns')
    if any(x.startswith('Benchmark') for x in bb):
        await click_text(pg, 'resBtns', 'Benchmark'); await asyncio.sleep(1)
        okb = await wait_vis(pg, 'result', 60)
        bt = await ev(pg, "document.getElementById('resTitle').textContent")
        rec('benchmark completes and returns control', okb and 'Benchmark' in bt and not await ev(pg, "__air.state.paused||__air.state.bench"), bt)
    else:
        rec('benchmark reachable after a clean lap', False, title + str(bb))
    await click_text(pg, 'resBtns', 'Deploy and watch'); await asyncio.sleep(.5)
    # clear data in the middle of a deploy countdown
    await ev(pg, "document.getElementById('bClear').click()"); lab1 = await ev(pg, "document.getElementById('bClear').textContent")
    await ev(pg, "document.getElementById('bClear').click()"); await asyncio.sleep(3.2); lab2 = await ev(pg, "document.getElementById('bClear').textContent")
    st = await ev(pg, "[__air.state.run,__air.AUTO.phase,!!__air.POLICY]")
    rec('clear data during a deploy leaves a usable demo run', st[0] == 'demo' and not st[2], str(st))
    rec('clear data button keeps its label', lab1 == 'Sure?' and lab2 == 'Clear data', f'{lab1} / {lab2}')
    rec('training flow: no errors', not [l for l in logs if 'PAGEERROR' in l], str([l for l in logs if 'PAGEERROR' in l][:3]))
    await b.close()

async def t_crash_and_free(p):
    b, pg, logs = await open_game(p, PATH); await light(pg)
    await pg.click('#courseList tr:nth-child(3)'); await pg.click('#startKeys'); await asyncio.sleep(1)
    r = await fly_demo(pg, speed=5, mode='POS', off=[1.3, 0, 0, 0, 0, 0, 0])
    ok = await wait_vis(pg, 'result', 5); t = await ev(pg, "document.getElementById('resTitle').textContent")
    rec('crash in demo shows rejection with retry', ok and r['crashed'] and 'rejected' in t, t + str(await btns(pg, 'resBtns')))
    await key(pg, 'KeyR'); await asyncio.sleep(.4)
    rec('R resets after a crash', not await vis(pg, 'result') and not await ev(pg, "__air.D.crashed"))
    # touchdown mid course
    td = await ev(pg, """()=>{const A=__air,S=A.state,D=A.D;S.mode='POS';A.arm();let t=0;S.debugSticks={thr:1,yaw:0,pitch:0,roll:0};while(t<1.5){A.simTick(1/60);t+=1/60;}
      S.debugSticks={thr:-1,yaw:0,pitch:0,roll:0};while(t<8){A.simTick(1/60);t+=1/60;}S.debugSticks=null;return [D.armed,D.landed]}""")
    ok = await wait_vis(pg, 'result', 4); t = await ev(pg, "document.getElementById('resTitle').textContent")
    rec('touching down mid-demo rejects the run', ok and 'rejected' in t, t)
    await click_text(pg, 'resBtns', 'Main menu'); await asyncio.sleep(.4)
    await pg.click('.seg[data-k=session] button[data-v=free]'); await pg.click('#startKeys'); await asyncio.sleep(1)
    print('   free?', await ev(pg, "[__air.state.phase,__air.state.session,__air.state.run]"))
    c = await ev(pg, """()=>{const A=__air,S=A.state,D=A.D;S.mode='ATT';A.arm();let t=0;S.debugSticks={thr:1,yaw:0,pitch:0,roll:0};while(t<2){A.simTick(1/60);t+=1/60;}
      S.debugSticks={thr:0,yaw:0,pitch:1,roll:0};S.debugSticks.pitch=1;while(t<20&&!D.crashed){A.simTick(1/60);t+=1/60;}S.debugSticks=null;return [D.crashed,D.crashReason]}""")
    ok = await wait_vis(pg, 'result', 4)
    rec('free flight crash shows a reset sheet', ok, str(c) + str(await btns(pg, 'resBtns')))
    if ok: await click_text(pg, 'resBtns', 'Reset')
    await asyncio.sleep(.3)
    rec('free flight reset works', not await ev(pg, "__air.D.crashed"))
    # battery runs flat in free flight: lands itself, then refuses to fly again
    bt = await ev(pg, """()=>{const A=__air,S=A.state,D=A.D;S.mode='POS';A.arm();let t=0;D.energy=A.P.batteryWh*.08;S.debugSticks={thr:1,yaw:0,pitch:0,roll:0};while(t<2.5){A.simTick(1/60);t+=1/60;}
      S.debugSticks={thr:0,yaw:0,pitch:0,roll:0};while(t<60&&!(D.landed&&!D.armed)){A.simTick(1/60);t+=1/60;}D.energy=A.P.batteryWh*.01;A.arm();const re=D.armed;S.debugSticks=null;return [D.landed,re,+D.soc.toFixed(2)]}""")
    rec('a flat battery lands itself and blocks re-arming', bt[0] and not bt[1], str(bt))
    rec('crash and free flight: no errors', not [l for l in logs if 'PAGEERROR' in l], str([l for l in logs if 'PAGEERROR' in l][:3]))
    await b.close()

async def t_data(p):
    b, pg, logs = await open_game(p, PATH); await light(pg)
    await pg.click('#courseList tr:nth-child(2)'); await pg.click('#startKeys'); await asyncio.sleep(1)
    for k in range(2):
        r = await fly_demo(pg); await wait_vis(pg, 'result', 5); await asyncio.sleep(.2)
        await click_text(pg, 'resBtns', 'Record another' if k == 0 else 'Main menu'); await asyncio.sleep(.3)
    await pg.click('#startKeys'); await asyncio.sleep(.8)
    async with pg.expect_download() as d: await pg.click('#bJson')
    dl = await d.value; jp = await dl.path(); j = json.load(open(jp))
    async with pg.expect_download() as d: await pg.click('#bCsv')
    cs = open(await (await d.value).path()).read().splitlines()
    rec('export JSON and CSV', j['format'] == 3 and len(j['episodes']) == 2 and len(cs) > 50, f"{len(j['episodes'])} eps, {len(cs)} csv rows")
    async with pg.expect_file_chooser() as fc: await pg.click('#bImp')
    await (await fc.value).set_files(jp); await asyncio.sleep(1)
    n = await ev(pg, "__air.cur().eps.length")
    rec('import the exported dataset', n == 4, str(n))
    bad = '/tmp/bad.json'; open(bad, 'w').write('{"nope":1}')
    async with pg.expect_file_chooser() as fc: await pg.click('#bImp')
    await (await fc.value).set_files(bad); await asyncio.sleep(.8)
    msg = await ev(pg, "document.getElementById('msg').textContent")
    rec('import rejects a wrong file politely', 'not an AirDrone' in msg, msg)
    # persistence across reload
    await pg.reload()
    for _ in range(120):
        if await ev(pg, '!!window.__booted'): break
        await asyncio.sleep(.5)
    rec('dataset survives a reload', await ev(pg, "(__air.course.id==='slalom')&&__air.cur().eps.length===4"), str(await ev(pg, "[__air.course.id,__air.cur().eps.length]")))
    rec('data: no errors', not [l for l in logs if 'PAGEERROR' in l], str([l for l in logs if 'PAGEERROR' in l][:3]))
    await b.close()

async def t_hands(p):
    # synthetic hand landmarks fed through the real tracking code
    b, pg, logs = await open_game(p, PATH); await light(pg)
    await pg.click('#startKeys'); await asyncio.sleep(1)
    await ev(pg, """()=>{const A=__air,HT=A.HT,S=A.state;S.useHands=true;HT.status='ready';HT.neutral=null;
      const OPEN=[[0,0],[-.34,-.12],[-.56,-.32],[-.70,-.48],[-.82,-.62],[-.22,-.64],[-.27,-.92],[-.30,-1.10],[-.32,-1.25],[0,-.68],[0,-1.0],[0,-1.2],[0,-1.36],[.20,-.64],[.24,-.92],[.26,-1.08],[.28,-1.22],[.38,-.54],[.46,-.76],[.50,-.90],[.54,-1.02]];
      const FIST=OPEN.map(([x,y],i)=>i>=5&&i%4!==1?[x*.6,-.55]:[x,y]);
      window.__H={pose:'open',ly:0,ry:0,on:true};
      const mk=(cx,cy,mir,T)=>T.map(([x,y])=>({x:cx+(mir?-x:x)*.14,y:cy+y*.19,z:0}));
      window.__feed=dt=>{const h=window.__H;if(!h.on){A.processHands({landmarks:[],worldLandmarks:[]},dt,performance.now());return;}
        const T=h.pose==='fist'?FIST:OPEN;const l=mk(.72,.80-h.ly*.12,false,T),r=mk(.28,.80-h.ry*.12,true,T);
        A.processHands({landmarks:[l,r],worldLandmarks:[l,r]},dt,performance.now());};
      window.__runH=(sec,fn)=>{let t=0;while(t<sec){if(fn)fn(t);window.__feed(1/30);for(let k=0;k<2;k++){A.handGestures(1/60);A.simTick(1/60);}t+=1/30;}};}""")
    r = await ev(pg, "()=>{__runH(1.4);return [__air.D.armed,!!__air.HT.neutral]}")
    rec('hands: open palms arm the drone', r == [True, True], str(r))
    r = await ev(pg, "()=>{__runH(3,t=>{__H.ly=Math.min(1.2,t)});const y=__air.D.pos.y;__H.ly=0;__runH(1);return [+y.toFixed(2),__air.state.inputSrc]}")
    rec('hands: raising the left hand climbs', r[0] > .6 and r[1] == 'hands', str(r))
    r = await ev(pg, "()=>{__H.on=false;__runH(1);const fs=__air.state.failsafe;__runH(8.5);return [fs,!!__air.state.rth]}")
    rec('hands: losing hands holds, then returns home', r == [True, True], str(r))
    r = await ev(pg, "()=>{__H.on=true;__H.pose='open';__runH(1);const c=__air.state.rth;return [!!c]}")
    await ev(pg, "()=>{__air.toggleRTH();}")
    # land, then fists to disarm
    r = await ev(pg, "()=>{__H.ly=-1.2;__runH(12);__H.ly=0;__H.pose='fist';__runH(2);return [__air.D.landed,__air.D.armed]}")
    rec('hands: both fists disarm on the ground', r == [True, False], str(r))
    # calibration: start, then cancel with Escape
    await ev(pg, "()=>{__H.pose='open';__runH(.5);__air.startCalibration();}")
    c1 = await ev(pg, "!!__air.state.calib"); await key(pg, 'Escape'); await asyncio.sleep(.3)
    c2 = await ev(pg, "!!__air.state.calib"); pz = await ev(pg, "__air.state.paused")
    if pz: await key(pg, 'Escape')
    rec('hands: Escape cancels calibration', c1 and not c2, f'{c1} {c2} paused={pz}')
    await ev(pg, "()=>{__air.startCalibration();}")
    r = await ev(pg, "()=>{__runH(2.2);__runH(5.5,t=>{__H.ly=Math.sin(t*3)*1.3;__H.ry=Math.cos(t*3)*1.3});return [!!__air.state.calib,!!__air.CTRL.cal]}")
    rec('hands: full calibration completes', r == [False, True], str(r))
    await key(pg, 'Escape'); await pg.click('#menuBtn'); await asyncio.sleep(.3)
    rec('hands: menu stops the camera and clears calibration', await ev(pg, "__air.HT.video===null&&!__air.state.calib"))
    rec('hands: no errors', not [l for l in logs if 'PAGEERROR' in l], str([l for l in logs if 'PAGEERROR' in l][:3]))
    await b.close()

async def t_softlocks(p):
    b, pg, logs = await open_game(p, PATH); await light(pg)
    await pg.click('#courseList tr:nth-child(3)'); await pg.click('#startKeys'); await asyncio.sleep(1)
    for _ in range(2):
        await fly_demo(pg); await wait_vis(pg, 'result', 5); await click_text(pg, 'resBtns', 'Record another' if _ == 0 else 'Main menu'); await asyncio.sleep(.3)
    await pg.click('#startKeys'); await asyncio.sleep(.5)
    await ev(pg, "()=>{__air.startTraining();}"); await wait_for(pg, "[...document.querySelectorAll('#trBtns button')].some(b=>b.textContent.includes('Deploy autonomously'))", 60)
    await click_text(pg, 'trBtns', 'Deploy autonomously'); await asyncio.sleep(.3)
    # policy skips a gate on purpose: move the drone around gate 2 so it is never crossed
    r = await ev(pg, """()=>{const A=__air,S=A.state,D=A.D;let t=0;while(t<150&&A.AUTO.phase!=='done'){S.debugSticks={thr:0,yaw:0,pitch:0,roll:0};A.simTick(1/60);t+=1/60;
        if(S.nextGate===1)A.gates[1].passed=true, A.gates[1].prevLz=null;}S.debugSticks=null;return [t.toFixed(1),A.AUTO.phase,S.nextGate,D.landed]}""")
    rec('deploy that misses a gate still ends with a debrief', r[1] == 'done', str(r))
    await asyncio.sleep(1)
    # stuck policy: freeze progress and check for a timeout
    await ev(pg, "()=>{__air.newRun('deploy')}")
    r = await ev(pg, """()=>{const A=__air,S=A.state,D=A.D;let t=0;while(t<200&&A.AUTO.phase!=='done'){S.debugSticks={thr:0,yaw:0,pitch:0,roll:0};if(A.AUTO.phase==='fly')A.AUTO.i=Math.min(A.AUTO.i,40);A.simTick(1/60);t+=1/60;}S.debugSticks=null;return [t.toFixed(1),A.AUTO.phase]}""")
    rec('a deploy that stops making progress times out', r[1] == 'done', str(r))
    await asyncio.sleep(1)
    # benchmark that throws must not leave the game paused
    await ev(pg, "()=>{document.getElementById('result').classList.add('hidden');}")
    r = await ev(pg, """async()=>{const A=__air;const f=A.AUTO.finish;A.AUTO.finish=function(){throw new Error('boom')};A.runBenchmark();await new Promise(r=>setTimeout(r,2500));A.AUTO.finish=f;return [A.state.paused,A.state.bench]}""")
    rec('a failing benchmark does not freeze the game', r == [False, False], str(r))
    # NaN guard
    r = await ev(pg, "()=>{__air.newRun('demo');__air.arm();__air.D.vel.x=NaN;for(let k=0;k<30;k++)__air.simTick(1/60);return [Number.isFinite(__air.D.pos.x),Number.isFinite(__air.D.vel.x)]}")
    rec('a NaN in the physics recovers instead of freezing', r == [True, True], str(r))
    # tab hidden while flying pauses
    await ev(pg, "()=>{__air.newRun('demo')}")
    await ev(pg, "()=>{Object.defineProperty(document,'hidden',{configurable:true,get:()=>true});Object.defineProperty(document,'visibilityState',{configurable:true,get:()=>'hidden'});document.dispatchEvent(new Event('visibilitychange'))}")
    rec('switching tabs mid-flight pauses', await ev(pg, "__air.state.paused"))
    rec('softlocks: no page errors', not [l for l in logs if 'PAGEERROR' in l and 'boom' not in l], str([l for l in logs if 'PAGEERROR' in l][:3]))
    await b.close()

async def t_small(p):
    for (w, h, touch) in [(390, 844, True), (844, 390, True), (1024, 640, False)]:
        b, pg, logs = await open_game(p, PATH, w=w, h=h, touch=touch); await light(pg)
        ov = await ev(pg, "(()=>{const d=document.querySelector('#menu .dock');const r=d.getBoundingClientRect();return [r.bottom<=innerHeight+1,document.getElementById('startKeys').getBoundingClientRect().width>0]})()")
        rec(f'{w}x{h}: menu actions reachable', all(ov), str(ov))
        if touch:
            await pg.tap('#startKeys'); await asyncio.sleep(1)
            tm = await ev(pg, "!!document.getElementById('touch')&&!document.getElementById('touch').classList.contains('hidden')")
            rec(f'{w}x{h}: touch sticks shown on a touch screen', tm)
            if tm:
                await pg.tap('#tArm'); a = await wait_for(pg, "__air.D.armed", 10)
                box = await pg.locator('#tpL').bounding_box()
                cx, cy = box['x'] + box['width'] / 2, box['y'] + box['height'] / 2
                await pg.evaluate("""([x,y])=>{const el=document.getElementById('tpL');const o={pointerId:7,bubbles:true,clientX:x,clientY:y,pointerType:'touch'};el.dispatchEvent(new PointerEvent('pointerdown',o));
                  window.dispatchEvent(new PointerEvent('pointermove',{...o,clientY:y-60}));}""", [cx, cy])
                await wait_for(pg, "__air.D.pos.y>.5", 60); y = await ev(pg, "__air.D.pos.y")
                await pg.evaluate("()=>window.dispatchEvent(new PointerEvent('pointerup',{pointerId:7,bubbles:true}))")
                rec(f'{w}x{h}: touch arm and left stick climb', a and y > .5, f'armed={a} y={y:.2f}')
                await pg.tap('#hudPause'); await asyncio.sleep(.4)
                rec(f'{w}x{h}: on-screen pause works by touch', await vis(pg, 'pause'))
        await b.close()

TESTS = {'boot': t_boot, 'menu': t_menu, 'keys': t_flight_keys, 'train': t_training_flow, 'crash': t_crash_and_free, 'data': t_data, 'hands': t_hands, 'soft': t_softlocks, 'small': t_small}

async def main():
    async with async_playwright() as p:
        for name, fn in TESTS.items():
            if ONLY and name not in ONLY: continue
            try: await fn(p)
            except Exception as e:
                rec(f'{name}: harness exception', False, repr(e)[:300]); traceback.print_exc()
    f = [r for r in RESULTS if not r[1]]
    print(f'\n{len(RESULTS) - len(f)} passed, {len(f)} failed')
    for r in f: print('  FAIL', r[0], r[2][:200])
    return 1 if f else 0
sys.exit(asyncio.run(main()))