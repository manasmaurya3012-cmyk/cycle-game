# part of the posters of assets/ui: run from the repository, in the order given in PROGRESS.md; works in a folder art/ that is not kept
import json
P=json.load(open('art/j1.json'))[0]['js']
def m(n,id,set,**k): return {**dict(n=n,id=id,set=set,a=.6,sun=-.62,eye=-.45,d=2.6,up=-.02,fov=11.2,ly=-.075,js=P),**k}
def full(n,id,set,**k): return m(n,id,set,**{**dict(d=4.4,fov=20,ly=-.50,up=-.25),**k})
busts=[m('b_arjun','arjun',0),m('b_riya','riya',4),m('b_veer','veer',2),m('b_maya','maya',4),m('b_sunny','sunny',1),m('b_tina','tina',2)]
json.dump(busts[:3]+[full('f_arjun','arjun',2,a=.5)],open('art/p1.json','w')); json.dump(busts[3:]+[full('f_riya','riya',4,a=.45,pose='hips')],open('art/p2.json','w'))
H=json.load(open('art/cc.json')); HD=H[0]['js'].split("put('sedan_taxi'")[0]; RD=H[1]['js']
def car(n,k,t,yaw,dist=6.6,fov=27,h=10,hgt=.95): return dict(n=n,h=h,js=HD+f"put('{k}',-1258,700,{yaw},{t}); await look([-1258-{dist}*.95,700-{dist}*.3,{hgt},-1258,700,.62,{fov}]); return find(g.cars);")
R=lambda s,n,**r:dict(n=n,h=10,js=__import__('functools').reduce(lambda a,b:a.replace(*b),r['r'],s))
json.dump([car('shola','shola','[.85,.05,.28]',2.65),car('toofan','toofan','[.22,.09,.62]',2.55),car('garjan','garjan','[.80,.80,.84]',2.7),car('lehar','lehar','[.05,.45,.60]',2.7)],open('art/p3.json','w'))
json.dump([car('taxi','sedan_taxi','null',2.6),car('police','police','null',2.6),
 dict(n='heli',h=10,js=HD+"const o=g.craft.list.find(c=>c.k==='heli'); const put2=()=>{o.x=-1258; o.z=-700; o.y=30; o.yaw=2.55;}; put2(); await look([-1272,695,29,-1258,700,32,34]); put2(); g.step(.001); return find(g.craft);"),
 dict(n='boat',h=10,js=HD+"const o=g.craft.list.find(c=>c.k==='boat'); const X=o.x,Y=-o.z,f=o.yaw+Math.PI+.6; await look([X-Math.sin(f)*-9,Y-Math.cos(f)*9,2.2,X,Y,1,34]); return find(g.craft);")],open('art/p4.json','w'))
r1=[('Math.cos(a)*5)','Math.cos(a)*4.6)'),('c.fov=28','c.fov=28'),('c.lookAt(b.x,.8,b.z)','c.lookAt(b.x,.78,b.z)')]
json.dump([R(H[1]['js'],'ride1',r=r1),R(H[2]['js'],'ride2',r=r1),
 dict(n='palm',h=10,js=HD+"await look([-1000,985,1.2,-1000,1010,5.5,50]); g.cam().updateMatrixWorld(); return find(g.bay.trees);")],open('art/p5.json','w'))
W=lambda n,h,v,pre='':dict(n=n,h=h,js=HD+pre+f"await look({v}); return 'sky';")
json.dump([W('sky1',15.5,'[-1230,704,3,-1100,672,14,40]'),W('sky2',10,'[-560,-330,60,-180,170,84,40]'),W('sky3',10,'[-640,-520,34,-250,200,70,38]'),W('street',10,'[2,-6,1.4,0,60,7,50]')],open('art/p6.json','w'))
