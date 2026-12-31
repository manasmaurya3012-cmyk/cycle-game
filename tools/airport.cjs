// Plays the airport like a person: buys a ticket (with and without coins), misses a flight, goes where nobody may go (on foot, by car, by helicopter), fights in the terminal and on board, tries the door of the cockpit.
// usage: node tools/airport.cjs out%.jpg [case,case...]     PORT=8123 GFX=low DPR=1. Ends with 1 if anything is wrong. About half a minute for each case; no more than three side by side
// cases: ticket, missed, saved, foot, heli, car, run, road, hall, air, seat, gate, landing
const { chromium } = require('playwright'), [, , out = '', only] = process.argv;
const PRE = String.raw`while(!document.getElementById('start').hidden) await new Promise(r=>setTimeout(r,100));
const me=g.me, D=F.desk, wait=(ms)=>new Promise(r=>setTimeout(r,ms)), says=[], os=g.G.say; const $=(i)=>document.getElementById(i);
{ const A=document.getElementById('say')||document.body; }
let bad=0; const ok=(n,v,x='')=>{ if(!v) bad++; log(v?'ok   ':'WRONG',n,v?'':x); };
const turn=(x,y)=>{ me.cy=Math.atan2(-(x-me.x),-(-y-me.z)); };
const to=(x,y,tol=.5,max=60,run_=0)=>{ let t=0; while(Math.hypot(me.x-x,me.z+y)>tol && t<max){ turn(x,y); g.stick.y=-1; g.stick.x=0; if(run_) g.keys.run=1; g.step(.05); t+=.05; if(g.G.ending) break; } g.stick.y=0; g.keys.run=0; g.step(.05); return Math.hypot(me.x-x,me.z+y)<=tol; };
const hour=(h)=>{ g.S.hour=h; g.sky.set(h); g.step(.03); };
const until=(f,max,dt=.05)=>{ let t=0; while(!f()&&t<max){ g.step(dt); t+=dt; } return !!f(); };
const cops=()=>g.actors.list.filter(a=>a.role==='cop').length;
const btn=()=>$('act').hidden?'':$('act').dataset.t;
const hall=async()=>{ g.go(510,1376,0); for(let i=0;i<4000&&F.hall.state!==2;i++) g.step(.05); for(let i=0;i<20;i++) g.step(.05); };
{ const a=g.ui.alert.bind(g.ui); g.ui.alert=(t,o)=>{ says.push(t+(o?.sub?' | '+o.sub:'')); return a(t,o); }; }
const said=(r)=>says.some(s=>r.test(s));
const buy=async(n)=>{ g.act(); const c=[...document.querySelectorAll('.card')], q=c.find(e=>e.textContent.includes(n)&&e.querySelector('button')); if(!q) return 'no row '+c.map(e=>e.textContent).join('/'); q.querySelector('button').click(); await wait(60); return 1; };
const aboard=async(name,h,gi)=>{ hour(h); g.game.s.money=1000; F.hall.state===2||await hall(); g.game.s.ticket={n:name,seat:'9A'}; const X=[612,680,748,816][gi]+22,p=F.planes[gi-1]; me.put(X,-1428,0); until(()=>p.gateOpen&&p.t<0,300,.1); to(X,1455,.8,40); to(X-1.6,1458.4,.5,9); to(X-20.8,1458.4,.5,30); return p; };
const walkIn=(x,z,tol=.35,max=30)=>{ let t=0; const p=me.cabin?.p; if(!p) return false; for(;t<max;t+=.05){ const l=F.local(p.L.o,me.x,me.z); if(Math.hypot(l[0]-x,l[1]-z)<tol) break; const w=F.world(p.L.o,[x,z],{}); me.cy=Math.atan2(-(w.x-me.x),-(w.z-me.z)); g.stick.y=-1; g.step(.05); if(!me.cabin) break; } g.stick.y=0; g.step(.05); return t<max; };
const face=(x,z)=>{ me.cy=me.yaw=Math.atan2(-(x-me.x),-(z-me.z)); };
const tap=async(k,s=.7)=>{ g.brawl(k,true); g.step(.03); g.brawl(k,false); for(let t=0;t<s;t+=.03) g.step(.03); };
`;
const CASES = {
  ticket: String.raw`
await hall(); ok('walks to the desk', to(503,1382)&&to(502,1395)&&to(516,1399.2)); ok('button buy ticket',btn()==='Buy ticket',btn());
g.game.s.money=20; g.act(); await wait(100); await shot('list_poor');
{ const c=[...document.querySelectorAll('.card')].find(e=>e.querySelector('button')); c.querySelector('button').click(); await wait(60);} g.step(.05); ok('refused',said(/Not enough coins/)&&!g.game.s.ticket&&g.game.s.money===20,says.join(';')); await shot('refused');
g.game.s.money=100; hour(8); until(()=>0,.4); to(516,1399.2); await buy('HA 205'); g.step(.05); ok('bought',g.game.s.ticket?.n==='HA 205'&&g.game.s.money===30,JSON.stringify([g.game.s.ticket,g.game.s.money])); await shot('bought'); g.step(.05); ok('button shows ticket',btn()==='Ticket',btn()); g.act(); await wait(100); await shot('list_have'); g.ui.close(); await wait(50); log('goal',$('goal').innerText.replace(/\n/g,' | '),$('goal').hidden);
const X=748+22, p=F.planes[1]; me.put(X,-1424,0); g.step(.05); ok('wait button',btn()==='Wait',btn()); let r=to(X,1434,.6,4); ok('gate shut before boarding',!r&&-me.z<1430.2,[me.x,-me.z]); log('SAY',says.at(-1));
me.put(X,-1424,0); g.step(.05); g.act(); await wait(700); g.step(.05); log('after wait: left',D.left(D.f)|0,'hour',g.sky.hour); until(()=>p.gateOpen,60,.1); until(()=>0,1.5); log(says.slice(-3).join(' ; '));
ok('through the gate',to(X,1455,.8,40),[me.x,-me.z]); await shot('bridge'); to(X-1.6,1458.4,.5,9); to(748+1.2,1458.4,.5,30); ok('aboard',!!me.cabin?.air,[me.x,-me.z,p.open,p.dock]);
until(()=>p.t>3,120,.1); ok('used, not missed',!g.game.s.ticket&&!said(/Flight missed/)); ok('left on time',Math.abs(((g.sky.hour-10.6)*60))<3,g.sky.hour);
log("end",p.J.end); until(()=>p.t>p.J.end+12,700,.2); ok('landed with me',!!me.cabin&&p.open>.9,[!!me.cabin,p.open,p.t]); until(()=>!me.cabin,80,.1); await wait(600); g.step(.05); ok('shown out after a while',!me.cabin&&me.y<1&&-me.z<1430,[me.x,-me.z,me.y]); until(()=>p.t===null,6); ok('plane parked, free',p.t===null); log(says.slice(-4).join(' ; '));
`,
  missed: String.raw`
await hall(); g.game.s.money=1000; hour(9.4); me.put(516,-1399.2,0); g.step(.05); await buy('HA 205'); g.step(.05); ok('bought',g.game.s.money===930);
await shot('goal'); const p=F.planes[1]; me.put(720,-1414,0); until(()=>p.f&&p.t>-1,300,.1); ok('still has it before',!!g.game.s.ticket); until(()=>said(/Flight missed/),6); ok('missed',said(/Flight missed/)&&!g.game.s.ticket&&p.t>=0,p.t); log(says.slice(-6).join(' ; ')); await shot('missed');
const y0=p.L.o.y; until(()=>0,14); ok('plane left',Math.abs(p.L.o.y-y0)>5,p.L.o.y); 
me.put(770,-1428,0); to(770,1434,.6,5); ok('gate refuses',-me.z<1430.1&&says.at(-1).includes('ticket'),says.at(-1));
hour(13.9); until(()=>0,.5); me.put(516,-1399.2,0); g.step(.05); await buy('HA 309'); g.step(.05); ok('new ticket',g.game.s.ticket?.n==='HA 309',says.at(-1)); const q=F.planes[0]; until(()=>q.f?.n==='HA 309'&&q.t>-40,300,.1); me.put(702,-1428,0); ok('in bridge',to(702,1455,.8,30)); to(700,1458.4,.5,9); to(685.5,1458.4,.4,20); ok('beside the plane',me.y>3.5&&me.x<686.5,[me.x,-me.z,me.y]); until(()=>q.t>0.5,60,.05); ok('not taken along, not fallen',me.y>3.5&&me.x>688&&!me.cabin,[me.x,-me.z,me.y,q.dock]); ok('missed 2',says.filter(s=>/Flight missed/.test(s)).length===2&&!g.game.s.ticket); await shot('leftbridge'); ok('walks back out',to(701.5,1458.4,.5,20)&&to(702,1455,.6,9)&&to(702,1424,.8,40),[me.x,-me.z]);
hour(17.5); until(()=>0,.5); me.put(516,-1399.2,0); g.step(.05); await buy('HA 412'); ok('third',g.game.s.ticket?.n==='HA 412'); hour(20); until(()=>0,.3); ok('jump = missed',!g.game.s.ticket&&says.filter(s=>/Flight missed/.test(s)).length===3); log('money',g.game.s.money);
`,
  saved: String.raw`
await hall(); hour(8); g.game.s.money=500; me.put(516,-1399.2,0); g.step(.05); await buy('HA 205'); g.step(.05); const m=g.game.s.money; D.buy(D.f); ok('no second ticket',g.game.s.money===m&&/already have/.test(says.at(-1)),says.at(-1));
{ const s=JSON.parse(JSON.stringify(g.game.s)); g.game.s=s; g.step(.05); ok('ticket kept after loading',D.tk?.n==='HA 205'&&!said(/missed/)); } hour(5); g.step(.05); hour(23.9); 
g.game.s={...g.game.s,ticket:{n:'HA 205',seat:'9A'}}; hour(10); g.step(.05); ok('still there',!!D.tk); g.G.fresh?.(); g.step(.05); ok('new game: no ticket',!D.tk,g.game.s.ticket);
// nav cost
let c=0; const N=F.guard.car, N2=F.fray.feet; const mk=(n)=>{ const M=new n.constructor(n.W,{x0:n.x0,y0:n.y0,nx:n.nx,ny:n.ny,s:n.s,r:n.r,y:n.y,skip:n.skip}); const t=performance.now(); while(!M.tick(50)); const a=performance.now(); M.field([[M.x0+M.nx*M.s/2,M.y0+M.ny*M.s/2]]); return [a-t|0,+(performance.now()-a).toFixed(1)]; }; log('grid ms, field ms',mk(N),mk(N2));
// hit security, run, officers from cars come into the hall
await hall(); hour(12); until(()=>0,1); const L=g.law; g.actors.clear(); me.put(640,-1413,0); until(()=>0,.5); L.add(12,me.x,me.z); F.fray.hot=26; let inHall=0,doors=0; for(let t=0;t<90;t+=.05){ g.step(.05); g.law.grab=0; g.fight.hp=100; const q=g.actors.list.filter(a=>a.role==='cop'&&a.unit&&-a.z>1379&&-a.z<1430); if(q.length&&!inHall){ inHall=t; log('officer inside after',t|0,q.map(a=>[a.x|0,-a.z|0])); } if(q.some(a=>a.d<2)){ doors=t; break; } if(Math.abs(t%12-6)<.026) log(t|0,L.units.map(u=>[u.c.x|0,-u.c.z|0,u.st]),g.actors.list.filter(a=>a.role==='cop').map(a=>[a.x|0,-a.z|0,a.st,+a.d.toFixed(0)]),L.stars,F.guard.zone,'seen',L.seen); } ok('officers from the cars come in',!!inHall); ok('and reach me',!!doors,doors); log(says.slice(-3).join(';'));
`,
  foot: String.raw`
// on foot over the runway: warning, wanted, police cars through the barrier, get out, chase, arrest
hour(12); g.go(620,1530,0); g.step(.05); let t=0; const L=g.law;
const st=(f,m,dt=.05)=>{ const r=until(f,m,dt); return r; };
ok('warned first',st(()=>said(/Restricted area/),3)&&L.stars===0,says.join(';')); ok('then wanted',st(()=>L.stars>0,10),L.stars); log(says.join(' ; ')); await shot('wanted');
let inn=0,boomUp=0,shutAfter=0,through=null,outAt=0,maxk=0; const G=F.guard; const t0=performance.now();
for(let i=0;i<2400&&!g.G.ending;i++){ g.step(.05); t+=.05; for(const b of G.booms) maxk=Math.max(maxk,b.k); const u=L.units.find(u=>-u.c.z>1376&&u.c.x>250&&u.c.x<1100); if(u&&!inn){ inn=t; through=u; log('car inside after',t|0,'s at',u.c.x|0,-u.c.z|0); g.G.cam; await shot('inside'); } if(!outAt&&L.units.some(u=>u.st==='out')){ outAt=t; const u=L.units.find(u=>u.st==='out'); log('got out after',t|0,'s, distance',Math.hypot(u.c.x-me.x,u.c.z-me.z)|0); await shot('out'); } if(i%300===0) log(t|0,'units',L.units.map(u=>[u.c.x|0,-u.c.z|0,u.st,+u.c.v.toFixed(1),+(u.stuck||0).toFixed(1)]),'cops',cops(),'stars',L.stars,'nav',G.car.ready,'boom',G.booms.map(b=>+b.k.toFixed(2))); if(performance.now()-t0>62000) break; }
ok('car came through the gate',!!inn); ok('boom went up',maxk>.7,maxk); ok('officers got out',!!outAt); ok('arrested',!!g.G.ending,t); await shot('arrest');
`,
  heli: String.raw`
// helicopter into the airspace, landing on the runway, chase
hour(12); const o=g.craft.list.filter(c=>c.k==='heli').sort((a,b)=>Math.hypot(a.x-580,a.z+1300)-Math.hypot(b.x-580,b.z+1300))[0]; log('heli',o.x|0,-o.z|0); g.go(o.x+3,-o.z,0); g.world.remove(me); g.craft.enter(o); g.setMode('heli'); const L=g.law,G=F.guard; let t=0; says.length=0;
const h=g.craft.me; g.keys.pedal=1; until(()=>h.y>42,40); g.keys.pedal=0; log('y',h.y); ok('no trouble outside',L.stars===0&&!said(/airspace/),[G.zone,says]);
// fly north over the fence by moving it like a pilot: forward
h.yaw=0; const f0=-h.z; g.stick.y=-1; until(()=>G.zone==='sky',40); log('at',h.x|0,-h.z|0,h.y|0,G.zone); ok('airspace warning',until(()=>said(/Restricted airspace/),3)&&L.stars===0); until(()=>-h.z>1600,30); g.stick.y=0; ok('then wanted',until(()=>L.stars>0,12),[G.zone,L.stars]); await shot('sky');
ok('police helicopter',until(()=>!!L.bird,8)); g.keys.brake=1; until(()=>h.ground,60); g.keys.brake=0; log('landed',h.x|0,-h.z|0,h.y,'ground',h.ground); let inn=0; const t0=performance.now(); for(let i=0;i<2400&&!g.G.ending;i++){ g.step(.05); t+=.05; if(!inn&&L.units.some(u=>-u.c.z>1376)) { inn=t; log('inside',t|0); await shot('in'); } if(i%300===0) log(t|0,'units',L.units.map(u=>[u.c.x|0,-u.c.z|0,u.st,+u.c.v.toFixed(1)]),'cops',cops(),'stars',L.stars,L.bird?'bird':''); if(performance.now()-t0>50000) break; } ok('car inside',!!inn); ok('arrested',!!g.G.ending,t); await shot('arrest');
`,
  car: String.raw`
// by car: the barrier stays shut for me, warnings; then over the field in a car, police stop me
hour(12); const L=g.law,G=F.guard; g.go(405,1330,0); until(()=>0,1); const c=g.cars.add('josh',408.85,1345,0,[.24,.5,.012]); g.cars.around(408,-1345,100); g.world.add(c); g.cars.enter(c); g.setMode('drive'); g.step(.05); let mx=0; g.keys.pedal=1; for(let i=0;i<120;i++){ g.step(.05); mx=Math.max(mx,...G.booms.map(b=>b.k)); } const cm=g.cars.me; log('car at',cm.x|0,-cm.z,'boom',mx); ok('barrier holds and stays shut',-cm.z<1370&&mx===0); log(says.slice(-4).join(' ; ')); await shot('bar'); ok('told off',said(/No cars beyond/)); until(()=>L.stars>0,14); ok('police called for pushing',L.stars>0,says.at(-1)); g.keys.pedal=0;
L.clear(); g.actors.clear(); says.length=0; cm.x=700; cm.z=-1560; cm.yaw=-Math.PI/2; cm.v=0; G.w.f=0;G.w.t=0; g.keys.pedal=1; ok('warned in a car',until(()=>said(/Restricted area|runway/),3)&&!L.stars,says); ok('wanted in a car',until(()=>L.stars>0,9)); let t=0,inn=0; const t0=performance.now(); for(;t<110&&!g.G.ending;t+=.05){ const x=cm.x; g.keys.pedal=t<4?1:0; g.keys.brake=t>=4&&cm.v>.5?1:0; if(cm.z>-1500) cm.yaw=-Math.PI/2; g.step(.05); if(!inn&&L.units.some(u=>-u.c.z>1378)){inn=t;} if(Math.abs(t%15-5)<.026) log(t|0,'me',cm.x|0,-cm.z|0,cm.v|0,L.units.map(u=>[u.c.x|0,-u.c.z|0,u.st,+u.c.v.toFixed(1)]),'cops',cops(),L.stars); if(performance.now()-t0>50000) break; } ok('police car inside',!!inn,inn); ok('arrested in the car',!!g.G.ending,t); await shot('end');
`,
  run: String.raw`
// run away on foot over the apron: officers chase and catch; step times
hour(12); const L=g.law; g.go(700,1540,0); until(()=>L.stars>0,12); let t=0,ch=0,mind=99; const pts=[[760,1545],[640,1550],[560,1600],[700,1620],[800,1560]]; let k=0; for(;t<100&&!g.G.ending;t+=.05){ const [x,y]=pts[k%5]; if(Math.hypot(me.x-x,me.z+y)<3) k++; turn(x,y); g.stick.y=-1; g.step(.05); const c=g.actors.list.filter(a=>a.role==='cop'); if(c.length&&!ch){ ch=t; log('on foot after',t|0); } for(const a of c) mind=Math.min(mind,a.d); if(Math.abs(t%14-7)<.026) log(t|0,[me.x|0,-me.z|0],c.map(a=>[a.st,+a.d.toFixed(0)]),L.units.map(u=>[u.c.x|0,-u.c.z|0,u.st,+u.c.v.toFixed(0)]),'stars',L.stars); } g.stick.y=0; ok('chased on foot',!!ch); log('closest',mind); until(()=>g.G.ending,25); ok('caught once I stop',!!g.G.ending); if(g.G.ending) await wait(3300); for(let i=0;i<10;i++) g.step(.05);
await hall(); until(()=>0,1); const ms=(n)=>{ const a=[]; for(let i=0;i<n;i++){ const t=performance.now(); g.step(.0167); a.push(performance.now()-t);} a.sort((x,y)=>x-y); return [+a[n>>1].toFixed(1),+a[n*.95|0].toFixed(1)]; }; hour(12); me.put(520,-1393,0); ms(60); log('step ms calm',ms(150)); F.fray.panic(me.x,me.z); F.fray.hot=26; L.add(12,me.x,me.z); F.fray.call(2); log('step ms panic',ms(150));
`,
  road: String.raw`
// police cars that start on the ring road north of the field
hour(12); const L=g.law; g.go(620,1530,0); until(()=>L.stars>0,12); L.next=99; L.units=[]; const c=g.cars.add('police',246,1739,-Math.PI/2,[.01,.02,.06]); c.state=4;c.siren=true;c.on=true;c.v=8;g.world.add(c); L.units.push({c,at:104,to:103,crew:2,st:'drive',stuck:0}); let P=[]; for(let t=0;t<100&&!g.G.ending;t+=.05){ g.step(.05); L.next=99; me.hp=100; if(Math.abs(t%8-4)<.026) P.push([c.x|0,-c.z|0,+c.v.toFixed(0),c.gone?'gone':'']); } log(P); ok('found the gate',!!g.G.ending);
`,
  hall: String.raw`
await hall(); hour(12); const L=g.law, H=F.hall.folk; me.put(520,-1393,0); until(()=>0,1); 
const near=()=>H.filter(f=>f.on&&!f.gone&&!f.job&&!f.hide&&!f.seat).sort((a,b)=>Math.hypot(a.x-me.x,a.z-me.z)-Math.hypot(b.x-me.x,b.z-me.z));
const v=near()[0]; log('victim',v.x|0,-v.z|0,v.p.act,Math.hypot(v.x-me.x,v.z-me.z)); me.put(v.x+Math.sin(v.yaw)*1.1,v.z+Math.cos(v.yaw)*1.1,v.yaw); face(v.x,v.z); g.step(.05); const crowd0=H.filter(f=>!f.gone).length;
await tap('punch',.25); await shot('hit'); const a=g.actors.list.find(a=>Math.hypot(a.x-me.x,a.z-me.z)<3); ok('punch hits',!!a&&a.hp<a.max,a&&[a.hp,a.max]); await tap('punch',.4); await tap('kick',.6); let ran=0,caught=0; for(let i=0;i<60&&a&&!a.gone&&a.st!=='down';i++){ const d=Math.hypot(a.x-me.x,a.z-me.z); if(d>1.5){ turn(a.x,-a.z); g.stick.y=-1; for(let k=0;k<6;k++) g.step(.05); ran+=.3; g.stick.y=0; } else { face(a.x,a.z); await tap(i%2?'kick':'punch',.4);} if(g.G.ending){ caught=1; break; } } log('ran after him for',ran,'s'); ok('knocked down, or he ran off hurt, or security was quicker (hits.cjs hall goes after him)',a?.st==='down'||caught&&a.hp<a.max||a&&a.st==='flee'&&a.hp<a.max*.8,a&&[a.st,a.hp]); await shot('down'); ok('wanted',L.stars>0,L.stars); log(says.slice(-5).join(' ; '));
const fl=H.filter(f=>f.fear!==undefined); log('afraid',fl.length,'running',fl.filter(f=>!f.hide).length,'cower',fl.filter(f=>f.hide).length); until(()=>0,2.5); await shot('panic'); log('moving',fl.filter(f=>f.p.mv>1).length,'nav',F.fray.feet.ready,'cops',cops()); ok('people run',fl.filter(f=>f.p.mv>1).length>3); ok('security comes',cops()>0);
let t=0; const t0=performance.now(); for(;t<60&&!g.G.ending;t+=.05){ g.step(.05); if(Math.abs((t%10)-5)<.026) log(t|0,'cops',g.actors.list.filter(a=>a.role==='cop').map(a=>[a.x|0,-a.z|0,a.st,+a.d.toFixed(1)]),'hp',g.fight.hp|0,'gone',H.filter(f=>f.gone).length,'units',L.units.map(u=>[u.c.x|0,-u.c.z|0,u.st])); if(performance.now()-t0>45000)break; } ok('arrested or beaten',!!g.G.ending,t); await shot('arrest'); await wait(3300); for(let i=0;i<20;i++)g.step(.05); ok('free outside',!g.G.ending&&L.stars===0&&-me.z<1370||me.x<446,[me.x,-me.z]); hour(12); await hall(); until(()=>0,1); ok('hall full again',H.filter(f=>!f.gone).length>=crowd0-2,[H.filter(f=>!f.gone).length,crowd0]);
`,
  air: String.raw`
const L=g.law, p=await aboard('HA 205',9.6,2); ok('aboard',!!me.cabin?.air);
ok('walks to the front',walkIn(0,-23.5)); ok('door button',btn()==='Door',btn()); await shot('door'); g.act(); g.step(.05); ok('locked',/locked/.test(says.at(-1)),says.at(-1)); { const w=()=>F.local(p.L.o,me.x,me.z); const r=walkIn(0,-27,.3,5); ok('cannot walk in',!r&&w()[1]>-24.7,w()); says.length=0; until(()=>0,3); walkIn(0,-26,.3,1); log('push',says.at(-1),w().map(v=>+v.toFixed(2))); await tap('kick',.5); ok('kick does not open',w()[1]>-24.7); await shot('door2'); }
walkIn(-1.31,-22.7); walkIn(-1.31,-8); until(()=>p.t>p.J.high+5,300,.1); ok('in the air',F.aloft(),p.t); 
const list=()=>p.list.filter(e=>e.on&&!e.gone).sort((a,b)=>Math.hypot(a.x-me.x,a.z-me.z)-Math.hypot(b.x-me.x,b.z-me.z)); const e=list()[0]; { const l=[-1.31,e.q.z]; walkIn(l[0]*Math.sign(-e.q.x*-1||1)||-1.31,e.q.z,.3,20);} const v=list()[0]; face(v.x,v.z); log('dist',Math.hypot(v.x-me.x,v.z-me.z)); await tap('punch',.25); await shot('hit'); const a=g.actors.list.find(a=>a.deck); ok('passenger hit',!!a&&a.hp<a.max); for(let i=0;i<9&&a&&a.st!=='down';i++){ face(a.x,a.z); await tap(i%2?'kick':'punch',.6);} ok('knocked down, or he ran off hurt (hits.cjs plane goes after him)',a?.st==='down'||a&&a.hp<a.max*.8&&Math.hypot(a.x-me.x,a.z-me.z)>3,a&&[a.st,a.hp,Math.hypot(a.x-me.x,a.z-me.z)]); await shot('down'); ok('wanted',L.stars>0); until(()=>0,2.6); await shot('panic'); log('actors',g.actors.list.map(a=>[a.role,a.st,...F.local(p.L.o,a.x,a.z).map(v=>+v.toFixed(1)),+(a.y-p.L.o.h).toFixed(2)])); log(says.slice(-6).join(' ; ')); ok('riot',!!p.riot);
let t=0; for(;t<40&&!g.G.ending;t+=.05){ g.step(.05); if(Math.abs((t%6)-3)<.026) log(t|0,g.actors.list.filter(a=>a.role==='cop').map(a=>[a.st,...F.local(p.L.o,a.x,a.z).map(v=>+v.toFixed(1)),+a.d.toFixed(1)]),'hp',g.fight.hp|0,'me',F.local(p.L.o,me.x,me.z).map(v=>+v.toFixed(1))); } ok('arrested on board',!!g.G.ending,t); ok('no car sent',L.units.length===0); await shot('arrest'); await wait(3300); for(let i=0;i<20;i++)g.step(.05); ok('on the ground',!me.cabin&&me.y<3&&L.stars===0,[me.x,me.y,-me.z]); ok('nobody left',!g.actors.list.some(a=>a.deck));
`,
  seat: String.raw`
// seated: punch the neighbour; run away from security until landing, police at the door
const L=g.law, p=await aboard('HA 309',14,1); ok('aboard',!!me.cabin?.air); walkIn(-1.31,-22.7); walkIn(-1.31,-3); until(()=>p.t>p.J.high+5,300,.1);
const S=p.list.filter(e=>e.on&&e.q.kind===1&&e.q.z<8); let seat=null; for(const e of S){ for(const s of [-1,1]) for(const q of p.list) void q; } 
let best=null; for(let i=0;i<40&&!best;i++){ const t=g.target; if(t?.air){ const n=p.list.find(e=>e.on&&!e.gone&&Math.abs(e.q.z-t.q.z)<.1&&Math.abs(e.q.x-t.q.x)<.6&&e.q!==t.q); if(n) best=[t,n]; } if(!best){ g.stick.y=-1; g.stick.x=0; me.cy=p.L.o.yaw+Math.PI; g.step(.05);g.step(.05);g.step(.05); g.stick.y=0; } } log('seat',best&&[best[0].q.x,best[0].q.z,best[1].q.x]); 
if(best){ g.act(); until(()=>me.sat>.95,6); me.cy=p.L.o.yaw+(best[1].q.x>best[0].q.x?-1:1)*1.3; g.step(.05); await shot('sit'); await tap('punch',.5); ok('hits the neighbour from the seat',!!best[1].gone,says.at(-1)); await shot('sithit'); const a=g.actors.list.find(a=>a.deck&&a.role!=='cop'); log('a',a&&[a.st,a.hp,a.max]); ok('still sits',me.sat>.9); until(()=>0,1); g.act(); until(()=>!me.seq,4); ok('stands up',!me.seq&&!!me.cabin); }
ok('wanted',L.stars>0); p.t=p.J.end-3; let t=0; for(;t<3&&!g.G.ending;t+=.05) g.step(.05); log('t',p.t,p.J.end,'zone',F.guard.zone,g.G.ending); 
g.fight.hp=100; let k=0; for(;k<60&&!g.G.ending;k+=.05){ g.step(.05); if(Math.abs((k%7)-3)<.026) log(k|0,g.actors.list.filter(a=>a.role==='cop').map(a=>[a.st,!!a.deck,a.x|0,-a.z|0,+a.y.toFixed(1),+a.d.toFixed(1)]),'units',L.units.map(u=>[u.c.x|0,-u.c.z|0,u.st]),F.guard.zone); } ok('arrested',!!g.G.ending,k); await shot('end');
`,
  gate: String.raw`
// fight in the aeroplane while it still stands at the gate; then what a frightened cabin looks like
const L=g.law, p=await aboard('HA 412',18.1,2); ok('aboard',!!me.cabin?.air); walkIn(-1.31,-22.7); walkIn(-1.31,-3); const list=()=>p.list.filter(e=>e.on&&!e.gone).sort((a,b)=>Math.hypot(a.x-me.x,a.z-me.z)-Math.hypot(b.x-me.x,b.z-me.z)); until(()=>list().length>14||p.t>-14,60); log('t',p.t,'people',list().length); const v=list()[0]; face(v.x,v.z); await tap('kick',.12); await shot('a'); g.step(.05);g.step(.05);g.step(.05);g.step(.05); await shot('b'); me.cy=p.L.o.yaw+Math.PI; until(()=>0,.6); await shot("c"); let t=0; for(;t<14&&!g.G.ending;t+=.05){ g.step(.05); if(Math.abs(t%4-2)<.026) log(t|0,g.actors.list.filter(a=>a.role==='cop').map(a=>[a.st,!!a.deck,a.x|0,-a.z|0,+a.y.toFixed(1)]),'p.t',p.t|0); if(Math.abs(t-2.5)<.026) await shot('d'); } ok('arrested',!!g.G.ending,t); await shot('e');
`,
  landing: String.raw`
// hit security, get beaten or fight; ticket holder arrested; hospital; flee off a landed plane into the bridge with police outside
const L=g.law, p=await aboard('HA 205',9.6,2); walkIn(-1.31,-22.7); L.off=false; until(()=>p.t>p.J.end-4,600,.2); L.add(12,me.x,me.z); F.fray.hot=26; g.law.grab=0; let seen=0,met=0,out_=0; for(let t=0;t<60&&!g.G.ending;t+=.05){ g.step(.05); g.law.grab=0; if(p.met) met=1; const c=g.actors.list.filter(a=>a.role==='cop'); if(p.t>p.J.end+14&&me.cabin&&p.open>.9){ walkIn(-2.2,-23.6,.4,3); walkIn(-3.2,-23.6,.4,3); } if(!me.cabin&&!out_){ out_=t; log('out at',t|0,me.x|0,-me.z|0,c.map(a=>[!!a.deck,a.x|0,-a.z|0,+a.y.toFixed(1),+a.d.toFixed(1),a.st])); break; } } ok('police wait at the door',!!met); ok('can leave after landing',!!out_); if(out_){ until(()=>g.G.ending,25); ok('caught in the bridge',!!g.G.ending); }
`,
};
(async () => {
  let bad = 0; const L = only ? only.split(',') : Object.keys(CASES); for (const k of L) {
    const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }), p = await b.newPage({ viewport: { width: 844, height: 390 }, deviceScaleFactor: +process.env.DPR || 1 }), t0 = Date.now(); p.setDefaultTimeout(110000);
    p.on('pageerror', (e) => { bad++; console.log('ERR', e.stack.slice(0, 400)); }); p.on('console', (m) => { const t = m.text(); if (t[0] !== '>') return; if (t.startsWith('> WRONG')) bad++; console.log(k + ': ' + t.slice(2, 460)); });
    await p.exposeFunction('shot_', async (n) => { if (out) await p.screenshot({ path: out.replace('%', k + '_' + n), type: 'jpeg', quality: 88 }); });
    await p.goto(`http://localhost:${process.env.PORT || 8123}/index.html?dev&scale=1&gfx=${process.env.GFX || 'low'}`); await p.waitForFunction('window.game?.me && window.game.sky && window.game.flights', undefined, { timeout: 60000 }); await p.waitForTimeout(1200);
    await p.evaluate(async (src) => { const g = window.game, F = g.flights; g.S.cycle = true; g.S.hour = 9; g.sky.set(9); const run = (s) => { for (let t = 0; t < s; t += .05) g.step(.05); }, shot = async (n) => { g.draw(); await shot_(n); }, log = (...a) => console.log('> ' + a.map((x) => typeof x === 'string' ? x : JSON.stringify(x)).join(' ')); await (0, eval)('(async (g, F, run, shot, log) => {' + src + '})')(g, F, run, shot, log); }, PRE + '\n' + CASES[k]).catch((e) => { bad++; console.log(k, 'STOPPED', e.message.slice(0, 400)); });
    console.log(k, 'took', (Date.now() - t0) / 1000 | 0, 's'); await b.close();
  } console.log(bad ? bad + ' wrong' : 'all fine'); process.exit(bad ? 1 : 0);
})();
