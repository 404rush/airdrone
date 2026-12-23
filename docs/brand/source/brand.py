import asyncio,math,sys
from playwright.async_api import async_playwright
from fonts import CSS
INK='#17191a';MAG='#d63fd0';CON='#dfe1db';CY='#2fb3dc';WH='#f6f6f2';ORG='#f2641c';GRID='#d6d9d2'
def mix(a,b,f):
  a=[int(a[i:i+2],16) for i in (1,3,5)];b=[int(b[i:i+2],16) for i in (1,3,5)]
  return '#'+''.join(f'{round(a[i]+(b[i]-a[i])*f):02x}' for i in range(3))
# ---------- the mark: a quad seen from above, props spinning ----------
DISC_ON_INK='#5b2a59'   # magenta prop disc over ink, solid so it stays crisp
def quad(frame,disc,rim,nose,cut,d=60,r=50,arm=16):
  c=128;P=[(c-d,c-d),(c+d,c-d),(c-d,c+d),(c+d,c+d)]
  s=''.join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{disc}"/>' for x,y in P)
  s+=''.join(f'<circle cx="{x}" cy="{y}" r="{r-2.5}" fill="none" stroke="{rim}" stroke-width="5"/>' for x,y in P)
  s+=f'<path d="M{c-d} {c-d}L{c+d} {c+d}M{c+d} {c-d}L{c-d} {c+d}" stroke="{frame}" stroke-width="{arm}" stroke-linecap="round"/>'
  s+=''.join(f'<circle cx="{x}" cy="{y}" r="11" fill="{frame}"/>' for x,y in P)
  s+=f'<rect x="{c-23}" y="{c-36}" width="46" height="72" rx="19" fill="{frame}"/><circle cx="{c}" cy="{c-17}" r="9" fill="{nose}"/>'
  return s
DISC_ON_MAG='#ef9fea'
def tile_svg(rx=56,title=True,s=.85):
  t='<title>AirDrone</title>' if title else ''
  o=128-128*s
  return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256" role="img">{t}'
          f'<rect width="256" height="256" rx="{rx}" fill="{MAG}"/>'
          f'<g transform="translate({o:g} {o:g}) scale({s})">{quad(INK,DISC_ON_MAG,DISC_ON_MAG,MAG,MAG)}</g></svg>')
def mark_svg(frame=INK,disc='#ecc3ea',rim=MAG):
  return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256" role="img"><title>AirDrone</title>{quad(frame,disc,rim,MAG,WH)}</svg>'
WORD='font-family:AnybodyI;font-weight:800;font-stretch:135%;letter-spacing:-.012em'
# ---------- trail: a wobbly human demo that settles into a clean learned line ----------
def bez(p0,p1,p2,p3,t):
  u=1-t;return (u**3*p0[0]+3*u*u*t*p1[0]+3*u*t*t*p2[0]+t**3*p3[0], u**3*p0[1]+3*u*u*t*p1[1]+3*u*t*t*p2[1]+t**3*p3[1])
def trail(curves,n=420,amp=11,settle=.42,seed=1.3):
  pts=[]
  for i,cv in enumerate(curves):
    for k in range(n//len(curves)+(1 if i==len(curves)-1 else 0)):
      pts.append(bez(*cv,k/(n//len(curves))))
  out=[]
  for i,(x,y) in enumerate(pts):
    t=i/(len(pts)-1)
    j=min(i+1,len(pts)-1);h=max(i-1,0)
    tx,ty=pts[j][0]-pts[h][0],pts[j][1]-pts[h][1];L=math.hypot(tx,ty) or 1
    nx,ny=-ty/L,tx/L
    w=max(0.0,1-t/settle)**1.6
    o=amp*w*(math.sin(t*61+seed)+.55*math.sin(t*137+2*seed)+.3*math.sin(t*23))
    out.append((x+nx*o,y+ny*o,t))
  return out
def trail_svg(pts,width,c1=CY,c2=MAG,blend=(.30,.50)):
  s=''
  for i in range(len(pts)-1):
    t=pts[i][2];f=min(1,max(0,(t-blend[0])/(blend[1]-blend[0])))
    s+=f'<path d="M{pts[i][0]:.1f} {pts[i][1]:.1f}L{pts[i+1][0]:.1f} {pts[i+1][1]:.1f}" stroke="{mix(c1,c2,f)}"/>'
  return f'<g fill="none" stroke-width="{width}" stroke-linecap="round">{s}</g>'
def at(pts,t):
  i=min(range(len(pts)),key=lambda k:abs(pts[k][2]-t));j=min(i+3,len(pts)-1);h=max(i-3,0)
  return pts[i][0],pts[i][1],math.degrees(math.atan2(pts[j][1]-pts[h][1],pts[j][0]-pts[h][0]))
def gate(x,y,ang,L=120):
  # a gate seen from above: an orange beam across the line, posts at each end
  return (f'<g transform="translate({x:.1f} {y:.1f}) rotate({ang+90:.1f})">'
          f'<rect x="{-L/2}" y="-6" width="{L}" height="12" rx="2" fill="{ORG}"/>'
          f'<rect x="{-L/2-9}" y="-11" width="22" height="22" fill="{INK}"/><rect x="{L/2-13}" y="-11" width="22" height="22" fill="{INK}"/>'
          f'<rect x="{-L/2-4}" y="-6" width="12" height="12" fill="{WH}"/><rect x="{L/2-8}" y="-6" width="12" height="12" fill="{WH}"/></g>')
def drone_at(x,y,ang,size):
  s=size/256
  return f'<g transform="translate({x:.1f} {y:.1f}) rotate({ang+90:.1f}) scale({s}) translate(-128 -128)">{quad(INK,"#ecc3ea",MAG,MAG,WH)}</g>'
def plan(w,h,curves,gates_t,amp,width,drone_size,grid=40):
  pts=trail(curves,amp=amp)
  g=''.join(f'<path d="M{x} 0V{h}" stroke="{GRID}" stroke-width="1.5"/>' for x in range(grid,w,grid))
  g+=''.join(f'<path d="M0 {y}H{w}" stroke="{GRID}" stroke-width="1.5"/>' for y in range(grid,h,grid))
  body=trail_svg(pts,width)
  gs=''.join(gate(*at(pts,t)) for t in gates_t)
  ex,ey,ea=at(pts,1.0)
  return pts,f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" style="position:absolute;inset:0">{g}{body}{gs}{drone_at(ex,ey,ea,drone_size)}</svg>'
def banner_html(W=1600,H=560,og=False):
  if og:
    curves=[((40,560),(260,560),(380,520),(560,520)),((560,520),(760,520),(860,470),(960,400)),((960,400),(1050,330),(1080,250),(1090,150))]
    gts=(.36,.64,.85);amp=13;wd=11;ds=150
  else:
    curves=[((-20,470),(200,500),(380,455),(600,462)),((600,462),(860,470),(1040,440),(1180,350)),((1180,350),(1300,270),(1360,200),(1440,150))]
    gts=(.33,.62,.84);amp=12;wd=10;ds=150
  pts,svg=plan(W,H,curves,gts,amp,wd,ds)
  def lab(t,txt,dx,dy,col):
    x,y,_=at(pts,t);return f'<div class=lab style="left:{x+dx:.0f}px;top:{y+dy:.0f}px;color:{col}">{txt}</div>'
  if og:
    text=f'<div class=w style="left:64px;top:70px;font-size:122px">airdrone</div><p style="left:70px;top:222px;font-size:30px">Fly a drone with your hands.<br>Teach it a course. Watch it fly alone.</p>'
    labs=lab(.12,'your flight',-6,-58,'#1c8fb3')+lab(.50,'its flight',10,26,'#a52ea0')
  else:
    text=f'<div class=w style="left:74px;top:78px;font-size:150px">airdrone</div><p style="left:82px;top:262px;font-size:27px">Fly a drone with your hands. Teach it a course.<br>Watch it fly the course alone.</p>'
    labs=lab(.12,'your flight',-10,-60,'#1c8fb3')+lab(.48,'its flight',-40,-58,'#a52ea0')
  return f"""<html><head><style>{CSS}*{{margin:0}}body{{width:{W}px;height:{H}px;background:{CON};position:relative;overflow:hidden}}
  .w{{position:absolute;{WORD};line-height:1;color:{INK}}}
  p{{position:absolute;font-family:B612;color:#3a3f3c;line-height:1.45}}
  .lab{{position:absolute;font:italic 400 20px B612;white-space:nowrap}}
  .sig{{position:absolute;right:26px;bottom:14px;font:400 20px Hiero,'Noto Sans CJK JP',B612;color:#7d837d}}</style></head>
  <body>{svg}{text}{labs}<div class=sig>﹏𓊝﹏</div></body></html>"""
def lockup_html(color,disc,frame):
  return f"""<html><head><style>{CSS}*{{margin:0}}body{{background:transparent;display:inline-flex;align-items:center;gap:30px;padding:30px 44px 30px 30px}}
  svg{{width:190px;height:190px;display:block}}.w{{{WORD};font-size:150px;line-height:1;color:{color};padding-bottom:14px}}</style></head>
  <body>{mark_svg(frame=frame,disc=disc)}<div class=w>airdrone</div></body></html>"""
async def shot(pg,html,path,w,h,transparent=False,el=None,jpg=False):
  await pg.set_viewport_size({'width':w,'height':h});await pg.set_content(html);await pg.evaluate("document.fonts.ready");await asyncio.sleep(.3)
  kw=dict(path=path,omit_background=transparent)
  if jpg: kw=dict(path=path,type='jpeg',quality=90)
  if el: await (await pg.query_selector(el)).screenshot(**kw)
  else: await pg.screenshot(**kw)
async def main(out):
  async with async_playwright() as p:
    import os;exe=os.environ.get('CHROME_PATH');b=await p.chromium.launch(**({'executable_path':exe} if exe else {}));pg=await b.new_page()
    await shot(pg,banner_html(),out+'/banner.jpg',1600,560,jpg=True)
    await shot(pg,banner_html(1200,630,True),out+'/og.jpg',1200,630,jpg=True)
    await shot(pg,lockup_html(INK,'#ecc3ea',INK),out+'/wordmark-dark.png',1400,300,True,'body')
    await shot(pg,lockup_html(WH,DISC_ON_INK,WH),out+'/wordmark-light.png',1400,300,True,'body')
    for n,svg,name in ((512,tile_svg(),'logo-512.png'),(192,tile_svg(0,False,.74),'icon-192.png'),(512,tile_svg(0,False,.74),'icon-512.png'),(512,mark_svg(),'mark-512.png')):
      await shot(pg,f"<html><body style='margin:0'>{svg.replace('<svg ',f'<svg width=\"{n}\" height=\"{n}\" ')}</body></html>",out+'/'+name,n,n,True)
    await b.close()
  open(out+'/logo.svg','w').write(tile_svg()+'\n');open(out+'/mark.svg','w').write(mark_svg()+'\n')
if __name__=='__main__': asyncio.run(main(sys.argv[1]))
