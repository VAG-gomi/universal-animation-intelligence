"""Generate examples/race8/demo.html (self-contained, no external requests).
Act keyframes embedded from engine.py so demo and tested engine share data.
JS mirrors engine math: channels -> FK/IK -> springs -> layered shapes."""
import json, os
from .engine import ACTS, BASE, L, LIMITS

HTML = r"""<!doctype html><html><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>UAI Race-8 — Real 2D Articulated Animation</title>
<style>body{font-family:system-ui;margin:12px;background:#f4efe8;color:#222}
button{margin:2px;padding:8px 12px;border-radius:8px;border:1px solid #999;background:#fff}
button.on{background:#333;color:#fff}canvas{max-width:96vw;height:auto;background:#fdf8f0;border:1px solid #ccc;border-radius:12px}
#hud{font-variant-numeric:tabular-nums;margin:6px 0}</style></head><body>
<h2>Race-8: continuous articulated 2D animation</h2>
<p>Every frame is a newly computed pose: keyframes &rarr; FK/IK skeleton &rarr;
spring hair/skirt/cardigan &rarr; layered vector shapes on bones.
No crossfade, no morph, no whole-image transform, no held picture.
Code-drawn likeness UNKNOWN &mdash; owner eye is the gate. Not pro, not general UAI.</p>
<div id="acts"></div>
<div><button id="play">Pause</button><button id="back">|&lt; frame</button>
<button id="fwd">frame &gt;|</button>
<label><input type="checkbox" id="sil"> Silhouette</label>
<label><input type="checkbox" id="skel"> Skeleton overlay</label>
<button id="sheet">Export contact sheet PNG</button>
<button id="json">Export pose JSON</button></div>
<input id="scrub" type="range" min="0" max="239" value="0" style="width:720px;max-width:96vw">
<div id="hud"></div>
<canvas id="c" width="720" height="720"></canvas>
<canvas id="chart" width="720" height="54"></canvas>
<p>Timing chart: ticks = keyframes, shaded = labelled hold (breathing/tremble continue).
Walk is a treadmill: ground stripes move at stance-foot speed so the planted foot
does not slide relative to ground.</p>
<script>
const ACTS=__ACTS__, BASE=__BASE__, L=__L__;
const FPS=60,GROUND=620,RX=360,RY=424,SH=40,HH=20;
const GAIT={cycle:120,stride:72,lift:30};GAIT.ground=2*GAIT.stride/(GAIT.cycle/2);
let act='hears_name',frame=0,playing=true,last=performance.now(),fpsE=60,msE=0;
const cv=document.getElementById('c'),ctx=cv.getContext('2d');
function ease(u,k){u=Math.min(1,Math.max(0,u));
 if(k==='linear')return u;if(k==='in')return u*u;if(k==='out')return 1-(1-u)**2;
 if(k==='back'){const c=1.70158;return 1+(c+1)*(u-1)**3+c*(u-1)**2}
 return u*u*(3-2*u)}
function channels(a,f){const sp=ACTS[a];let fr=sp.loop?f%sp.frames:Math.min(f,sp.frames);
 let cur={...BASE},full=[];
 for(const [kf,over,ez] of sp.keys){cur={...cur,...over};full.push([kf,{...cur},ez])}
 let pose={...full[full.length-1][1],_arc_u:0};
 if(fr<=full[0][0])pose={...full[0][1],_arc_u:0};
 else for(let i=0;i<full.length-1;i++){const [f0,p0,ez]=full[i],[f1,p1]=full[i+1];
  if(f0<=fr&&fr<=f1){const u=ease((fr-f0)/Math.max(1,f1-f0),ez);pose={};
   for(const k in p0)pose[k]=p0[k]+(p1[k]-p0[k])*u;
   pose._arc_u=Math.sin(Math.PI*u);break}}
 const t=f/FPS;pose.breath=Math.sin(2*Math.PI*t/3.6);
 pose.torso+=0.7*pose.breath;pose.root_y+=1.1*pose.breath;
 pose.shoulder_l+=0.8*pose.breath;pose.shoulder_r-=0.8*pose.breath;
 if(a==='hears_name'&&fr>=60&&fr<=150)pose.head+=0.35*Math.sin(2*Math.PI*f/7);
 const ph=f%204;
 if(ph<7&&a!=='hears_name')pose.eye_open*=Math.max(0.05,Math.abs(ph-3)/3);
 if(a==='idle'&&fr>=100&&fr<=106)pose.eye_open=Math.min(pose.eye_open,Math.max(0.05,Math.abs(fr-103)/3));
 return pose}
const rad=d=>d*Math.PI/180,add=(p,v)=>[p[0]+v[0],p[1]+v[1]];
const down=(a,l)=>[Math.sin(rad(a))*l,Math.cos(rad(a))*l];
const up=(a,l)=>[Math.sin(rad(a))*l,-Math.cos(rad(a))*l];
function ik(root,tgt,l1,l2,sign){let dx=tgt[0]-root[0],dy=tgt[1]-root[1];
 let d=Math.hypot(dx,dy);const mx=l1+l2-1e-9;
 if(d>mx){dx*=mx/d;dy*=mx/d;d=mx} if(d<1e-9){dy=1e-9;d=1e-9}
 const a=(l1*l1-l2*l2+d*d)/(2*d),h=Math.sqrt(Math.max(0,l1*l1-a*a));
 const ux=dx/d,uy=dy/d;
 return [[root[0]+a*ux+sign*h*(-uy),root[1]+a*uy+sign*h*ux],[root[0]+dx,root[1]+dy]]}
function footT(f){const out={};
 for(const [s,p0] of [['l',0],['r',0.5]]){const ph=((f/GAIT.cycle)+p0)%1;
  const hx=RX+(s==='l'?HH:-HH);
  if(ph<0.5){const u=ph/0.5;out[s]=[hx+GAIT.stride*(1-2*u),GROUND,true]}
  else{const u=(ph-0.5)/0.5;out[s]=[hx+GAIT.stride*(-1+2*u),GROUND-GAIT.lift*Math.sin(Math.PI*u),false]}}
 return out}
function skeleton(a,f){const p=channels(a,f);
 const pelvis=[RX+p.root_x,RY+p.root_y];
 const chest=add(pelvis,up(p.pelvis_tilt+p.torso,L.torso));
 const neck=add(chest,up(p.pelvis_tilt+p.torso+p.neck,L.neck));
 const ha=p.pelvis_tilt+p.torso+p.neck+p.head;
 const head=add(neck,up(ha,L.head_r*0.92));
 const ta=rad(p.pelvis_tilt+p.torso),perp=[Math.cos(ta)*p.facing,Math.sin(ta)*0.35];
 const j={pelvis,chest,neck,head,pose:p,head_angle:ha};
 for(const [s,sgn] of [['l',1],['r',-1]]){
  j['shoulder_'+s]=[chest[0]+sgn*SH*perp[0],chest[1]+sgn*SH*perp[1]+4];
  j['hip_'+s]=[pelvis[0]+sgn*HH*perp[0],pelvis[1]+sgn*HH*perp[1]+6];
  const a1=p['shoulder_'+s],el=add(j['shoulder_'+s],down(a1,L.upper_arm));
  const a2=a1+p['elbow_'+s];let wr=add(el,down(a2,L.forearm));
  wr=[wr[0],wr[1]-14*p._arc_u*((a==='shy_wave'||a==='hears_name')?1:0.3)];
  j['elbow_'+s]=el;j['wrist_'+s]=wr;
  j['hand_'+s]=add(wr,down(a2+p['wrist_'+s],L.hand));
  if(a==='walk'){const [tx,ty,st]=footT(f)[s];
   const [kn,an]=ik(j['hip_'+s],[tx,ty-10],L.thigh,L.shin,1);
   j['knee_'+s]=kn;j['ankle_'+s]=an;j['toe_'+s]=[an[0]+L.foot*0.8,ty];j['stance_'+s]=st}
  else{const h1=p['hip_'+s],kn=add(j['hip_'+s],down(h1,L.thigh));
   const an=add(kn,down(h1+p['knee_'+s],L.shin));
   j['knee_'+s]=kn;j['ankle_'+s]=an;
   j['toe_'+s]=[an[0]+L.foot*0.8*(p.facing>=0?1:-1),an[1]+6]}}
 return j}
// secondary springs (incremental; resimulate on scrub)
let S=null;
function resetS(){S={hair:[],hairV:[],skirt:[],skirtV:[],hem:[],hemV:[],at:-1};
 for(let i=0;i<7;i++){const ox=-54+i*18;
  S.hair.push([0,1,2,3].map(s=>[RX+ox,248+s*52]));S.hairV.push([0,1,2,3].map(()=>[0,0]))}
 for(let i=0;i<8;i++){S.skirt.push([RX-56+i*16,534]);S.skirtV.push([0,0])}
 S.hem=[[RX-48,518],[RX+48,518]];S.hemV=[[0,0],[0,0]]}
function chain(pts,vels,anchor,seg,stiff,damp,grav){let prev=anchor;
 for(let i=0;i<pts.length;i++){const rest=[prev[0],prev[1]+seg];
  for(let ax=0;ax<2;ax++)vels[i][ax]=(vels[i][ax]+stiff*(rest[ax]-pts[i][ax]))*damp;
  vels[i][1]+=grav*(i===0?0.35:0.55);
  pts[i][0]+=vels[i][0];pts[i][1]+=vels[i][1];
  let dx=pts[i][0]-prev[0],dy=pts[i][1]-prev[1];const d=Math.hypot(dx,dy)||1e-9;
  pts[i]=[prev[0]+dx/d*seg,prev[1]+dy/d*seg];prev=pts[i]}}
function springsTo(a,f){if(!S||S.at>f||S.act!==a){resetS();S.act=a}
 while(S.at<f){S.at++;const sk=skeleton(a,S.at),fc=sk.pose.facing;
  for(let i=0;i<7;i++){const ox=(-54+i*18)*Math.max(0.25,Math.abs(fc));
   chain(S.hair[i],S.hairV[i],[sk.head[0]+ox-10*fc,sk.head[1]-26+Math.abs(i-3)*4],52,0.16,0.86,0.55)}
  for(let i=0;i<8;i++){const ox=(-56+i*16)*Math.max(0.3,Math.abs(fc));
   const pts=[S.skirt[i]],vels=[S.skirtV[i]];
   chain(pts,vels,[sk.pelvis[0]+ox,sk.pelvis[1]+88],30,0.30,0.80,0.3);
   S.skirt[i]=pts[0];S.skirtV[i]=vels[0]}
  for(let i=0;i<2;i++){const sgn=i?-1:1;
   const pts=[S.hem[i]],vels=[S.hemV[i]];
   chain(pts,vels,[sk.pelvis[0]+(i?48:-48)*Math.max(0.3,Math.abs(fc)),sk.pelvis[1]+40],18,0.26,0.82,0.3);
   S.hem[i]=pts[0];S.hemV[i]=vels[0]}}
 return S}
// ---- drawing: layered vector shapes attached to bones ----
function poly(c,pts,fill){c.beginPath();pts.forEach((p,i)=>i?c.lineTo(p[0],p[1]):c.moveTo(p[0],p[1]));
 c.closePath();c.fillStyle=fill;c.fill()}
function limb(c,a,b,w1,w2,fill){const dx=b[0]-a[0],dy=b[1]-a[1],d=Math.hypot(dx,dy)||1;
 const px=-dy/d,py=dx/d;
 poly(c,[[a[0]+px*w1/2,a[1]+py*w1/2],[b[0]+px*w2/2,b[1]+py*w2/2],
         [b[0]-px*w2/2,b[1]-py*w2/2],[a[0]-px*w1/2,a[1]-py*w1/2]],fill);
 c.beginPath();c.arc(a[0],a[1],w1/2,0,7);c.fillStyle=fill;c.fill();
 c.beginPath();c.arc(b[0],b[1],w2/2,0,7);c.fill()}
function line(c,a,b,w,col){c.beginPath();c.moveTo(a[0],a[1]);c.lineTo(b[0],b[1]);
 c.lineWidth=w;c.strokeStyle=col;c.lineCap='round';c.stroke()}
function draw(c,a,f,scale=1){const t0=performance.now();
 const sk=skeleton(a,f),sp=springsTo(a,f),p=sk.pose;
 const sil=document.getElementById('sil').checked;
 const C=sil?{hair:'#111',skin:'#111',card:'#111',cardD:'#111',shirt:'#111',
   skirt:'#111',skirtD:'#111',shoe:'#111',sock:'#111',eye:'#111',blush:'#111'}
  :{hair:'#211a26',skin:'#f3d7c2',card:'#dcc39e',cardD:'#c4a87e',shirt:'#f7f1e6',
    skirt:'#5a5f74',skirtD:'#43475c',shoe:'#4a3226',sock:'#f2ead9',eye:'#4a2c1a',
    blush:'rgba(240,110,140,'+(0.25+0.6*p.blush)+')'};
 c.save();c.scale(scale,scale);
 c.fillStyle=sil?'#fff':'#fdf3e3';c.fillRect(0,0,720,720);
 // ground + treadmill stripes
 c.fillStyle=sil?'#ddd':'#e8dcc4';c.fillRect(0,GROUND,720,100);
 const off=a==='walk'?-(f*GAIT.ground)%72:0;
 c.fillStyle=sil?'#bbb':'#d5c49c';
 for(let x=off-72;x<720;x+=72)c.fillRect(x,GROUND+8,34,6);
 line(c,[0,GROUND],[720,GROUND],3,sil?'#999':'#b49b6d');
 // back hair mass from strands
 const left=sp.hair[0],right=sp.hair[6];
 poly(c,[[sk.head[0]-48,sk.head[1]-30],...left,[sk.head[0],sp.hair[3][3][1]+16],
         ...[...right].reverse(),[sk.head[0]+48,sk.head[1]-30]],C.hair);
 if(!sil)for(let i=0;i<7;i++){c.beginPath();
   sp.hair[i].forEach((q,k)=>k?c.lineTo(q[0],q[1]):c.moveTo(q[0],q[1]));
   c.lineWidth=3;c.strokeStyle='rgba(150,165,200,0.35)';c.stroke()}
 const leg=s=>{limb(c,sk['hip_'+s],sk['knee_'+s],30,22,C.skin);
   limb(c,sk['knee_'+s],sk['ankle_'+s],21,15,C.skin);
   limb(c,[sk['ankle_'+s][0],sk['ankle_'+s][1]-26],sk['ankle_'+s],17,15,C.sock);
   poly(c,[[sk['ankle_'+s][0]-12,sk['ankle_'+s][1]-2],sk['toe_'+s],
           [sk['toe_'+s][0],sk['toe_'+s][1]+2],[sk['ankle_'+s][0]-13,sk['toe_'+s][1]+2]],C.shoe)};
 leg('r');leg('l');
 // skirt with plaid (clipped stripes follow hem springs)
 const waistL=[sk.pelvis[0]-36,sk.pelvis[1]+30],waistR=[sk.pelvis[0]+36,sk.pelvis[1]+30];
 const skirtPts=[waistL,...sp.skirt,waistR];
 poly(c,skirtPts,C.skirt);
 if(!sil){c.save();c.beginPath();
  skirtPts.forEach((q,i)=>i?c.lineTo(q[0],q[1]):c.moveTo(q[0],q[1]));c.closePath();c.clip();
  for(let i=0;i<8;i++)line(c,[sk.pelvis[0]-56+i*16,sk.pelvis[1]+10],sp.skirt[i],4,
    i%3?'rgba(30,34,54,0.55)':'rgba(170,60,70,0.65)');
  for(let rI=0;rI<3;rI++){c.beginPath();
   sp.skirt.forEach((q,i)=>{const y=q[1]-14-rI*22;i?c.lineTo(q[0],y):c.moveTo(q[0],y)});
   c.lineWidth=4;c.strokeStyle=rI?'rgba(30,34,54,0.5)':'rgba(170,60,70,0.6)';c.stroke()}
  c.restore()}
 // torso cardigan + shirt + buttons + pockets
 poly(c,[sk.shoulder_r,sk.shoulder_l,[sp.hem[1][0],sp.hem[1][1]],
         [sk.pelvis[0],sk.pelvis[1]+48],[sp.hem[0][0],sp.hem[0][1]]],C.card);
 poly(c,[[sk.chest[0]-17,sk.chest[1]-6],[sk.chest[0]+17,sk.chest[1]-6],
         [sk.pelvis[0]+13,sk.pelvis[1]+40],[sk.pelvis[0]-13,sk.pelvis[1]+40]],C.shirt);
 if(!sil){for(let i=0;i<4;i++){const u=0.15+i*0.22;
   const x=sk.chest[0]+(sk.pelvis[0]-sk.chest[0])*u+19*(p.facing>=0?1:-1);
   const y=sk.chest[1]+(sk.pelvis[1]+40-sk.chest[1])*u;
   c.beginPath();c.arc(x,y,4,0,7);c.fillStyle='#5a4632';c.fill()}
  poly(c,[[sk.pelvis[0]-44,sk.pelvis[1]+34],[sk.pelvis[0]-20,sk.pelvis[1]+34],
          [sk.pelvis[0]-20,sk.pelvis[1]+56],[sk.pelvis[0]-44,sk.pelvis[1]+56]],C.cardD);
  poly(c,[[sk.pelvis[0]+20,sk.pelvis[1]+34],[sk.pelvis[0]+44,sk.pelvis[1]+34],
          [sk.pelvis[0]+44,sk.pelvis[1]+56],[sk.pelvis[0]+20,sk.pelvis[1]+56]],C.cardD)}
 const arm=s=>{const dark=s==='r'&&!sil;
   limb(c,sk['shoulder_'+s],sk['elbow_'+s],27,21,dark?C.cardD:C.card);
   limb(c,sk['elbow_'+s],sk['wrist_'+s],20,15,dark?C.cardD:C.card);
   // hand + 5 fingers fanned from wrist->hand direction
   const w=sk['wrist_'+s],h=sk['hand_'+s];
   c.beginPath();c.arc(w[0],w[1],11,0,7);c.fillStyle=C.skin;c.fill();
   const base=Math.atan2(h[1]-w[1],h[0]-w[0]);
   for(let i=-2;i<=2;i++){const ang=base+i*0.32,len=i===0?24:19-Math.abs(i)*2;
     line(c,w,[w[0]+Math.cos(ang)*len,w[1]+Math.sin(ang)*len],5,C.skin)}};
 arm('r');arm('l');
 // neck + head
 limb(c,sk.neck,sk.head,20,24,C.skin);
 c.save();c.translate(sk.head[0],sk.head[1]);c.rotate(rad(sk.head_angle)*0.55);
 const fw=Math.max(0.42,Math.abs(p.facing));
 c.beginPath();c.ellipse(0,0,44*fw+8,50,0,0,7);c.fillStyle=C.skin;c.fill();
 if(!sil){const gx=p.gaze_x*7,gy=p.gaze_y*5,eo=Math.max(0.05,p.eye_open);
  for(const sgn of[-1,1]){const ex=sgn*17*fw+gx*(p.facing>=0?1:-1)*0.4;
   c.beginPath();c.ellipse(ex,2+gy,6.5,9*eo,0,0,7);c.fillStyle=C.eye;c.fill();
   c.beginPath();c.ellipse(ex-2,-2+gy,2,3*eo,0,0,7);c.fillStyle='#fff';c.fill();
   line(c,[ex-9,-13-p.brow*5],[ex+9,-15-p.brow*7],3.5,'#3a2a20');
   // blush hatch
   for(let i=0;i<4;i++)line(c,[sgn*26*fw-9,14+i*5],[sgn*26*fw+9,10+i*5],3,C.blush)}
  c.beginPath();c.ellipse(gx*0.5,24,4+p.mouth*4,2+p.mouth*6,0,0,7);
  c.fillStyle='#a85a5a';c.fill();
  c.beginPath();c.arc(gx*0.4,13,1.8,0,7);c.fillStyle='#d9a583';c.fill()}
 // bangs with strand gaps
 poly(c,[[-46*fw-6,-18],[-44*fw-6,-44],[0,-54],[44*fw+6,-44],[46*fw+6,-16],
   [30*fw,-26],[18*fw,-12],[6*fw,-27],[-6*fw,-13],[-20*fw,-27],[-32*fw,-14]],C.hair);
 c.restore();
 // front hair strands beside face
 for(const i of[0,6]){c.beginPath();
   sp.hair[i].forEach((q,k)=>k?c.lineTo(q[0],q[1]):c.moveTo(q[0],q[1]));
   c.lineWidth=19;c.strokeStyle=C.hair;c.lineCap='round';c.stroke()}
 if(document.getElementById('skel').checked){
  const bones=[['pelvis','chest'],['chest','neck'],['neck','head'],
   ['chest','shoulder_l'],['shoulder_l','elbow_l'],['elbow_l','wrist_l'],['wrist_l','hand_l'],
   ['chest','shoulder_r'],['shoulder_r','elbow_r'],['elbow_r','wrist_r'],['wrist_r','hand_r'],
   ['pelvis','hip_l'],['hip_l','knee_l'],['knee_l','ankle_l'],['ankle_l','toe_l'],
   ['pelvis','hip_r'],['hip_r','knee_r'],['knee_r','ankle_r'],['ankle_r','toe_r']];
  for(const [a2,b2] of bones)line(c,sk[a2],sk[b2],2.5,'rgba(220,40,60,0.85)');
  for(const k in sk)if(Array.isArray(sk[k])){c.beginPath();
    c.arc(sk[k][0],sk[k][1],4,0,7);c.fillStyle='#e0283c';c.fill()}}
 c.restore();
 msE=msE*0.9+(performance.now()-t0)*0.1;return sk}
function chart(){const ch=document.getElementById('chart'),c=ch.getContext('2d');
 const sp=ACTS[act];c.clearRect(0,0,720,54);c.fillStyle='#fff';c.fillRect(0,0,720,54);
 for(const [h0,h1] of sp.holds){c.fillStyle='#ffe1a8';
  c.fillRect(h0/sp.frames*720,6,(h1-h0)/sp.frames*720,34)}
 c.fillStyle='#333';for(const [kf] of sp.keys)c.fillRect(kf/sp.frames*720,6,2,34);
 c.fillStyle='#e0283c';c.fillRect((frame%sp.frames)/sp.frames*720,2,3,46);
 c.fillStyle='#333';c.font='13px system-ui';
 c.fillText(act+' timing chart — keyframes |, hold shaded, playhead red',8,52)}
const actsDiv=document.getElementById('acts');
for(const a in ACTS){const b=document.createElement('button');b.textContent=a;
 b.onclick=()=>{act=a;frame=0;resetS();
  [...actsDiv.children].forEach(x=>x.classList.toggle('on',x.textContent===a))};
 if(a===act)b.classList.add('on');actsDiv.appendChild(b)}
document.getElementById('play').onclick=e=>{playing=!playing;
 e.target.textContent=playing?'Pause':'Play'};
document.getElementById('fwd').onclick=()=>{playing=false;frame++};
document.getElementById('back').onclick=()=>{playing=false;frame=Math.max(0,frame-1);resetS()};
const scrub=document.getElementById('scrub');
scrub.oninput=()=>{playing=false;frame=+scrub.value;resetS()};
document.getElementById('sheet').onclick=()=>{const keepA=act,keepF=frame;
 const off=document.createElement('canvas');off.width=1440;off.height=1080;
 const oc=off.getContext('2d');const names=Object.keys(ACTS);
 names.forEach((a,i)=>{resetS();const sp=ACTS[a];
  [0,Math.floor(sp.frames/3),Math.floor(2*sp.frames/3),sp.frames-1].forEach((f,k)=>{
   oc.save();oc.translate(k*360,Math.floor(i/1)*180);oc.beginPath();
   oc.rect(0,0,360,180);oc.clip();oc.translate(90,0);oc.scale(0.25,0.25);draw(oc,a,f,1);oc.restore();
   oc.fillStyle='#000';oc.font='14px system-ui';oc.fillText(a+' f'+f,k*360+6,i*180+16)})});
 act=keepA;frame=keepF;resetS();
 const aEl=document.createElement('a');aEl.download='race8-contact-sheet.png';
 aEl.href=off.toDataURL();aEl.click()};
document.getElementById('json').onclick=()=>{const sp=ACTS[act],out=[];
 for(let f=0;f<sp.frames;f++){const sk=skeleton(act,f),j={};
  for(const k in sk)if(Array.isArray(sk[k]))j[k]=sk[k].map(v=>+v.toFixed(1));
  out.push({frame:f,joints:j,blush:+sk.pose.blush.toFixed(3),
            eye_open:+sk.pose.eye_open.toFixed(3)})}
 const blob=new Blob([JSON.stringify({act,frames:out},null,1)],{type:'application/json'});
 const aEl=document.createElement('a');aEl.download='race8-'+act+'-poses.json';
 aEl.href=URL.createObjectURL(blob);aEl.click()};
function loop(now){const dt=now-last;last=now;
 if(dt>0&&dt<250)fpsE=fpsE*0.92+(1000/dt)*0.08;
 if(playing)frame++;
 const sp=ACTS[act];
 if(!sp.loop&&frame>sp.frames+90){frame=0;resetS()}
 scrub.max=sp.frames-1;if(playing)scrub.value=frame%sp.frames;
 draw(ctx,act,frame);chart();
 document.getElementById('hud').textContent=
  act+' frame '+(frame%sp.frames)+'/'+sp.frames+' · display '+fpsE.toFixed(0)+
  ' fps · pose+draw '+msE.toFixed(2)+' ms · budget 16.7 ms (60 fps)';
 requestAnimationFrame(loop)}
resetS();requestAnimationFrame(loop);
</script></body></html>
"""

def main():
    acts = {a: dict(frames=s["frames"], loop=s["loop"], holds=s["holds"],
                    keys=[[k, o, e] for k, o, e in s["keys"]])
            for a, s in ACTS.items()}
    html = (HTML.replace("__ACTS__", json.dumps(acts))
                .replace("__BASE__", json.dumps(BASE))
                .replace("__L__", json.dumps(L)))
    out = os.path.join(os.path.dirname(__file__), "..", "..", "..",
                       "examples", "race8", "demo.html")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w") as fh:
        fh.write(html)
    print(out, len(html), "bytes")

if __name__ == "__main__":
    main()
