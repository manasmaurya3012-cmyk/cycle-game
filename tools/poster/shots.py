# what photo.cjs takes for the pictures of assets/ui: python3 shots.py outdir -> outdir/j0.json ... j2.json (they can run side by side)
import json,sys,re,os
# somebody from head to waist, the sun of the afternoon on the face. a: how far the body is turned, eye: where they look
P="""const P=g.room.spot, A=P.az+Math.PI+(j.a||0); await H.be(j.id,j.set,P.x,P.y,A); g.room.disc(); g.life.quick=true; if(j.pose)g.life.gesture(j.pose);
const h0=g.me.hero, solve=h0.solve; h0.solve=function(t,...q){t.look=j.eye||0; return solve.call(this,t,...q);};
for(let i=0;i<110;i++){ g.me.yaw=g.me.cy=A; g.step(.03); if(i%10===0)await H.wait(30);} delete h0.solve; const h=H.head(), az=P.az, d=3.2; H.cam(h[0]+Math.sin(az)*d,h[1]+Math.cos(az)*d,h[2]-.10,h[0],h[1],h[2]+(j.cy||-.18),j.f||18); return g.me.hero.parts;"""
WHO=re.findall(r"\['(\w+)', '\w+', ",open(os.path.dirname(os.path.abspath(__file__))+'/../../src/who.js').read())
s=lambda i:1 if i%2 else -1
L=[dict(n='p_'+k,id=k,set=None,a=.28*s(i),eye=-.28*s(i),w=700,h=1370,js=P) for i,k in enumerate(WHO)]
fly=lambda *v:f"await H.fly({','.join(map(str,v))});"
def view(n,w,h,v,pre='',**k): L.append(dict(n=n,w=w,h=h,js=pre+fly(*v),**k))
# behind the portraits, one after the other (lay.py)
view('b_arjun',900,1760,(2,-20,1.5,0,60,9,44)); view('b_riya',900,1760,(-1120,860,1.7,-1000,900,16,40)); view('b_veer',900,1760,(-560,-330,60,-180,170,80,40)); view('b_maya',900,1760,(-1290,520,3,-700,790,70,34)); view('b_sunny',900,1760,(-1180,1000,1.7,-880,905,30,34)); view('b_tina',900,1760,(-1290,640,5,-1000,700,30,40))
view('b_load',1640*2,767*2,(250,-640,58,-20,190,52,42))
# the cards
N="H.clear(0,-10,60); "
view('continue',1840,1404,(2.6,-15.5,1.45,-.9,0,1.25,38),N+"H.car('shola',-.7,-8.6,-2.55,[.72,.05,.04]); ")
view('races',1800,792,(-3.0,-14.5,1.05,.4,0,.85,30),N+"H.car('garjan',2.6,-3.2,2.35,[.80,.80,.84]); H.car('toofan',-.7,-8.0,2.25,[.05,.22,.62]); ")
view('jobs',1800,792,(-3.2,-14.2,1.15,.3,0,.95,30),N+"H.car('sedan_taxi',-.45,-7.6,2.1,null); ")
C=(250,-640,58,-20,190,60,40)
L.append(dict(n='roam',w=1800,h=792,js=fly(*C)+"const o=g.craft.list.find(c=>c.k==='heli'), put=()=>{o.x=250; o.z=617; o.y=59.5; o.yaw=2.2;}; put(); "+fly(*C)+"put(); g.step(.001);"))
# on the motorbike, on the pier with the skyline behind
R="""const P=g.room.spot, A=P.az+Math.PI; await H.be('arjun',{o:['m16',3,0]},-1225,698,A); g.room.disc(); g.game.hold=false; H.clear(-1235,700,60); g.motos.add('sport',-1225,700,A,null); for(let i=0;i<30;i++)await H.wait(100); g.go(-1225,699.1,A); for(let i=0;i<4;i++)g.step(.03); for(let t=0;t<5&&g.mode==='walk';t++){g.act(); for(let i=0;i<8;i++)g.step(1/30);} for(let i=0;i<300&&g.mode!=='ride';i++)g.step(1/30); for(let i=0;i<24;i++){g.keys.pedal=1;g.step(1/30);} g.keys.pedal=0; const b=g.rd, a=b.yaw+Math.PI-.55, d=2.75; console.log(g.mode,b.x,b.z,b.yaw); H.cam(b.x+Math.sin(a)*d,-(b.z+Math.cos(a)*d),1.12,b.x,-b.z,1.24,28);"""
L.append(dict(n='new',w=1840,h=1404,js=R))
o=sys.argv[1]; k=3
T=[[],[],[]]
for i,x in enumerate(L): T[i%k].append(x)
for i in range(k): json.dump(T[i],open(f'{o}/j{i}.json','w'))
