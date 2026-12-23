// Scripted pilot: returns a function giving stick inputs each tick, flying through every gate then landing on LAND.
// off: per-gate lateral offset in metres (vary the demos, or force a crash). speed: cruise m/s.
// opt.dy: per-gate height offset, opt.cap: speed cap near gates, opt.k2: approach slow-down gain.
window.__mkPilot=function(A,off,speed,opt){
  opt=opt||{};const D=A.D,S=A.state,LAND={x:-19,z:5};
  const wps=[];
  A.gates.forEach((g,i)=>{const ux=Math.sin(g.yaw),uz=Math.cos(g.yaw),rx=Math.cos(g.yaw),rz=-Math.sin(g.yaw),o=(off&&off[i])||0,dy=(opt.dy&&opt.dy[i])||0;
    const c={x:g.x+rx*o,y:g.h+dy,z:g.z+rz*o};
    wps.push({x:c.x-ux*5.5,y:c.y,z:c.z-uz*5.5,r:1.3,slow:2},{x:c.x-ux*2.6,y:c.y,z:c.z-uz*2.6,r:.6,slow:1},{x:c.x,y:c.y,z:c.z,r:.7,slow:1},{x:c.x+ux*1.6,y:c.y,z:c.z+uz*1.6,r:1.0});});
  wps.push({x:LAND.x,y:2.2,z:LAND.z+2.5,r:1.2},{x:LAND.x,y:1.6,z:LAND.z,r:.25,land:true});
  for(let i=0;i<wps.length;i++){const p=i?wps[i-1]:{x:-19,z:12},dx=wps[i].x-p.x,dz=wps[i].z-p.z,n=Math.hypot(dx,dz)||1;wps[i].ux=dx/n;wps[i].uz=dz/n;}
  let k=0,t=0;const clamp=(v,a,b)=>Math.max(a,Math.min(b,v)),wrap=a=>Math.atan2(Math.sin(a),Math.cos(a));
  return function(){
    t+=1/60;
    if(D.crashed)return {thr:0,yaw:0,pitch:0,roll:0};
    if(D.landed&&!D.armed)return {thr:0,yaw:0,pitch:0,roll:0};
    if(D.landed&&t<.4)return {thr:0,yaw:0,pitch:0,roll:0};
    let w=wps[Math.min(k,wps.length-1)];
    const dx=w.x-D.pos.x,dz=w.z-D.pos.z,dh=Math.hypot(dx,dz),dy=w.y-D.pos.y;
    const along=-(dx*w.ux+dz*w.uz),lat=Math.abs(-dx*w.uz+dz*w.ux);
    if(!w.land&&k<wps.length-1&&(Math.hypot(dh,dy*1.5)<w.r||(along>0&&lat<2&&Math.abs(dy)<.6))){k++;w=wps[k];}
    const vmax=S.mode==='SPORT'?12:6;
    const sp=w.land?Math.min(2.2,dh*1.4):w.slow===2?Math.min(speed,Math.max(1.5,dh*(opt.k2||.8)+1.2)):Math.min(w.slow?Math.min(speed,opt.cap||3.6):speed,Math.max(1.2,dh*1.6+1.5));
    // steer back onto the segment line so the drone arrives square to the gate
    const ex=-dx+(dx*w.ux+dz*w.uz)*w.ux,ez=-dz+(dx*w.ux+dz*w.uz)*w.uz;
    const vfac=w.land?1:clamp(1-Math.abs(dy)/2.5,.15,1);
    let vx=dh>.05?dx/dh*sp*vfac:0,vz=dh>.05?dz/dh*sp*vfac:0;if(w.slow===1&&!w.land){vx-=ex*1.2;vz-=ez*1.2;}
    const h=D.heading,fx=Math.sin(h),fz=-Math.cos(h),rx=Math.cos(h),rz=Math.sin(h);
    let pitch=clamp((vx*fx+vz*fz)/vmax,-1,1),roll=clamp((vx*rx+vz*rz)/vmax,-1,1);
    let yaw=0;if(dh>1.2){const want=Math.atan2(dx,-dz);yaw=clamp(wrap(want-h)*1.6,-1,1);}
    let thr=clamp(dy*1.1,-.9,1);
    if(D.landed&&D.armed&&!w.land)thr=1;
    if(w.land){if(dh<.3){thr=-.7;pitch*=.5;roll*=.5;}else thr=clamp(dy*1.1,-.5,.6);
      if(D.landed){thr=-1;pitch=roll=0;}}
    return {thr,yaw,pitch,roll};
  };
};
