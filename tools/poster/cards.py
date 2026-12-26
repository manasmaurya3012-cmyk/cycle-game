# part of the posters of assets/ui: run from the repository, in the order given in PROGRESS.md; works in a folder art/ that is not kept
from mk import *
def cont(W=1180,H=900):
    b=grad(H,W,SK['pink']); b=sun(b,W*.70,H*.36,H*.21); b=clouds(b,11,.06,.40,n=9); b=scene(b,'sky1',-W*.10,H*.12,.90,.72,fade=(.50,.66,'#6a2a98')); b=road(b,H*.76,'#6a2a98','#24104f')
    b=palm(b,W*.93,H*.84,H*.80,3,lean=-.07); b=palm(b,W*.06,H*.84,H*.66,8,lean=.08)
    b=put(b,'shola',W*.63,H*.93,.80,shadow=.7); b=put(b,'b_arjun',W*.20,H*1.02,.60) if 0 else put(b,'f_arjun',W*.17,H*1.22,.92); return b
def new(W=1180,H=900):
    b=grad(H,W,SK['hot']); b=sun(b,W*.32,H*.38,H*.22); b=clouds(b,5,.06,.40,n=9); b=scene(b,'sky2',-W*.16,-H*.06,.90,.70,fade=(.62,.9,'#6a2a98')); b=road(b,H*.78,'#6a2a98','#24104f'); b=palm(b,W*.05,H*.9,H*.80,4,lean=.07); b=put(b,'ride1',W*.60,H*.97,1.05,shadow=.7); return b
def roam(W=1000,H=440):
    b=grad(H,W,SK['violet']); b=sun(b,W*.52,H*.50,H*.28); b=clouds(b,2,.05,.5,n=8); b=road(b,H*.8,'#3a1a78','#24104f'); b=scene(b,'sky2',-W*.12,-H*.22,.74,.66,fade=(.78,1.0,'#3a1a78')); b=put(b,'heli',W*.72,H*.90,.68); return b
def races(W=1000,H=440):
    b=grad(H,W,SK['hot']); b=sun(b,W*.80,H*.30,H*.22); b=clouds(b,7,.05,.5,n=7); b=scene(b,'sky1',-W*.18,-H*.42,.78,.78,fade=(.45,.62,'#7a2f9c')); b=road(b,H*.60,'#6a2a98','#1d0b45'); b=put(b,'garjan',W*.42,H*.80,.46,shadow=.6,ton=.12); b=put(b,'toofan',W*.72,H*.97,.60,shadow=.7); return b
def jobs(W=1000,H=440):
    b=grad(H,W,SK['pink']); b=sun(b,W*.50,H*.34,H*.24); b=road(b,H*.70,'#3a1a78','#1d0b45'); b=scene(b,'street',-W*.14,-H*.62,.80,.72,fade=(.60,.88,'#3a1a78')); b=put(b,'taxi',W*.70,H*.97,.58,shadow=.7,ton=.06); return b
if __name__=='__main__':
    R={'continue':cont(),'new':new(),'roam':roam(),'races':races(),'jobs':jobs()}
    for k,v in R.items(): save(f'art/o/{k}.png',v)
    
    A='assets/ui/'; os.makedirs(A,exist_ok=True)
    def w(k,i,W,H,q): save(A+k+'.webp',cv2.resize(i,(W,H),interpolation=cv2.INTER_AREA),q)
    w('continue',R['continue'],920,702,80); w('new',R['new'],920,702,80)
    for k in ('roam','races','jobs'): w(k,R[k],900,396,80)
    save('art/s2.jpg',np.vstack([np.hstack([R['continue'],R['new']]),cv2.resize(np.hstack([R['roam'],R['races'],R['jobs']]),(2360,346),interpolation=cv2.INTER_AREA)]))
