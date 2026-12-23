# Checks the hidden extras. Spoilers ahead. Usage: python3 eggs.py [path/to/index.html]
import asyncio,sys
from playwright.async_api import async_playwright
from lib import *
import os
P=sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','index.html')
async def main():
  async with async_playwright() as p:
    b,pg,logs=await open_game(p,P)
    await pg.evaluate("document.querySelector('[data-k=quality] button[data-v=\"0\"]').click()")
    await pg.evaluate("document.activeElement.blur()")
    await pg.keyboard.type('rush');await asyncio.sleep(.5)
    print('rush unlocked',await pg.evaluate("[__air.course.id,document.querySelectorAll('#courseList tr').length,document.getElementById('loadMsg').textContent,localStorage.getItem('airdrone_rush')]"))
    await pg.click('#signGlyph');await asyncio.sleep(.3);print('night',await pg.evaluate("[__air.EGG.night,document.getElementById('loadMsg').textContent]"))
    await pg.click('#signGlyph')
    print('console',await pg.evaluate("[AirDrone.help(),AirDrone.about(),Object.keys(AirDrone.stats()).length]"))
    await pg.click('#startKeys');await asyncio.sleep(1)
    res=[]
    for k in range(3):
      r=await fly_demo(pg);ok=await wait_vis(pg,'result',5)
      res.append((r,await pg.evaluate("document.getElementById('resTitle').textContent")))
      await asyncio.sleep(.3);await click_text(pg,'resBtns','Record another' if k<2 else 'Train policy');await asyncio.sleep(.4)
    for x in res:print('rush demo',x)
    await wait_for(pg,"[...document.querySelectorAll('#trBtns button')].some(b=>b.textContent.includes('Deploy autonomously'))",60);await click_text(pg,'trBtns','Deploy autonomously');await asyncio.sleep(.3)
    dep=await pg.evaluate("""()=>{const A=__air,S=A.state,D=A.D;let t=0;while(t<150&&A.AUTO.phase!=='done'){S.debugSticks={thr:0,yaw:0,pitch:0,roll:0};A.simTick(1/60);t+=1/60;}S.debugSticks=null;return [t.toFixed(1),D.crashed,D.crashReason,S.nextGate]}""")
    await wait_vis(pg,'result',5);print('rush deploy',dep,await pg.evaluate("[document.getElementById('resTitle').textContent,document.getElementById('stamp').textContent]"))
    # barrel roll
    await pg.keyboard.press('KeyR');await asyncio.sleep(.3)
    await pg.evaluate("()=>{__air.newRun('free');}")
    await pg.evaluate("()=>{const A=__air,S=A.state;A.arm();S.debugSticks={thr:1,yaw:0,pitch:0,roll:0};for(let i=0;i<150;i++)A.simTick(1/60);S.debugSticks=null;}")
    for k in ['ArrowUp','ArrowUp','ArrowDown','ArrowDown','ArrowLeft','ArrowRight','ArrowLeft','ArrowRight','KeyB','KeyA']:await pg.keyboard.press(k)
    await asyncio.sleep(.25);print('roll',await pg.evaluate("[__air.EGG.roll,__air.state.showDet,document.getElementById('msg').textContent]"))
    # bullseye: drop the drone gently right on the tag
    print('errors',[l for l in logs if 'PAGEERROR' in l])
    await b.close()
asyncio.run(main())