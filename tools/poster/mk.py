# part of the posters of assets/ui: run from the repository, in the order given in PROGRESS.md; works in a folder art/ that is not kept
import sys,os,pickle; sys.path.insert(0,'art'); from ink import *
from PIL import Image,ImageDraw
P='#';C={}
def poly_a(h,w,pts):
    im=Image.new('L',(w*2,h*2),0); ImageDraw.Draw(im).polygon([(x*2,y*2) for x,y in pts],fill=255); return np.asarray(im.resize((w,h),Image.LANCZOS)).astype(np.float32)/255
def get(n):
    if n in C: return C[n]
    f=f'art/z/{n}.pkl'
    if os.path.exists(f) and os.path.getmtime(f)>max(os.path.getmtime(f'art/c/{n}_0.png'),os.path.getmtime('art/ink.py')): C[n]=pickle.load(open(f,'rb')); return C[n]
    per=n[0:2] in('b_','f_'); sc=n.startswith('sky') or n=='street'; c,a=pair('art/c/'+n,not sc)
    if n=='b_sunny':
        a=a*(1-poly_a(*a.shape,[(655,600),(700,540),(790,480),(850,520),(850,668),(770,655),(700,640)])); a=a*(1-poly_a(*a.shape,[(180,560),(262,612),(235,690),(150,650)]))
    if not sc: c,a=crop(c,a)
    if per: o=toon(c,a,n=6,it=6,rim=-9,shade=.5,sat=1.3,gam=.80,sig=1.3)
    elif sc: o=toon(c,a,n=6,it=3,shade=.35,sig=.9,line=.8)
    else: o=toon(c,a,n=6,it=5,rim=-4,rimc=(1,.72,.86),shade=.40,sat=1.25,gam=.72,sig=1.1)
    C[n]=(o,a); pickle.dump(C[n],open(f,'wb')); return C[n]
def hexc(s): return D([int(s[i:i+2],16)/255 for i in (1,3,5)],np.float32)
def tone(o,k,lo='#24104f',mid='#b03aa8',hi='#ffd3e6'):
    """pulls a picture into the three colours, k = how much"""
    g=(o@D([.3,.59,.11],np.float32)); m=np.stack([np.interp(g,[0,.45,1],[hexc(lo)[i],hexc(mid)[i],hexc(hi)[i]]) for i in range(3)],2).astype(np.float32); return o*(1-k)+m*k
def sun(b,x,y,r,col='#fff0f7',k=1):
    h,w=b.shape[:2]; Y,X=np.mgrid[0:h,0:w].astype(np.float32); d=np.hypot(X-x,Y-y); gl=np.exp(-np.maximum(d-r,0)/(r*.7))*.45*k; b=b+(hexc('#ffb3d4')-b)*gl[...,None]; m=sm(r+1.2,r-1.2,d) if 0 else np.clip(r-d+.5,0,1)*k; return b*(1-m[...,None])+hexc(col)*m[...,None]
def clouds(b,seed,y0,y1,col='#ffffff',k=.5,n=7):
    h,w=b.shape[:2]; R=np.random.RandomState(seed); im=Image.new('L',(w*2,h*2),0); d=ImageDraw.Draw(im)
    for _ in range(n):
        x,y,l,t=R.uniform(-.1,1)*w,R.uniform(y0,y1)*h,R.uniform(.12,.42)*w,R.uniform(.006,.016)*h+1
        for q in range(R.randint(2,5)): xx=x+R.uniform(-.3,.3)*l; yy=y+q*t*1.7; ll=l*R.uniform(.35,1); d.rounded_rectangle([xx*2,yy*2,(xx+ll)*2,(yy+t)*2],radius=t,fill=255)
    m=np.asarray(im.resize((w,h),Image.LANCZOS)).astype(np.float32)/255*k; return b*(1-m[...,None])+hexc(col)*m[...,None]
def palm(b,x,y,H,seed=0,col='#1c0b42',lean=.12,k=1,crown=1):
    """a palm as a dark shape: x,y foot, H height"""
    h,w=b.shape[:2]; S=3; R=np.random.RandomState(seed); im=Image.new('L',(w*S,h*S),0); d=ImageDraw.Draw(im); L_,R_=[],[]
    for i in range(61):
        t=i/60; px=x+lean*H*(t**1.7); py=y-H*t; r=H*(.017-.008*t+.012*max(0,.08-t)*6)*(1+.09*(i%3==0)); L_.append(((px-r)*S,py*S)); R_.append(((px+r)*S,py*S)); top=(px,py)
    d.polygon(L_+R_[::-1],fill=255); N=15
    for f in range(N):
        a=np.radians(-28+236*f/(N-1))+R.uniform(-.06,.06); L=H*R.uniform(.34,.44)*crown*(1 if np.sin(a)<.85 else .85); vx,vy=np.cos(a),-np.sin(a); pts=[(top[0]+vx*L*t*(1-.10*t), top[1]+vy*L*t*.80+L*(.16+.50*abs(vx)+.22*max(0,-vy))*t*t) for t in np.linspace(0,1,34)]
        for i in range(33): d.line([pts[i][0]*S,pts[i][1]*S,pts[i+1][0]*S,pts[i+1][1]*S],fill=255,width=max(1,int(H*.0085*(1-i/36)*S)))
        for i in range(4,34):
            t=i/33; q=pts[i]; p=pts[i-1]; ux,uy=q[0]-p[0],q[1]-p[1]; l=np.hypot(ux,uy)+1e-6; ux/=l; uy/=l; ll=L*.25*np.sin(np.pi*min(1,.14+.82*t))**.8*R.uniform(.85,1.1)
            for s in(-1,1):
                gx,gy=ux*.70-uy*s*.62,uy*.70+ux*s*.62+.55; v=np.hypot(gx,gy); W=L*.0075; d.polygon([((q[0]-ux*W)*S,(q[1]-uy*W)*S),((q[0]+ux*W)*S,(q[1]+uy*W)*S),((q[0]+gx/v*ll)*S,(q[1]+gy/v*ll)*S)],fill=255)
    m=np.asarray(im.resize((w,h),Image.LANCZOS)).astype(np.float32)/255*k; return b*(1-m[...,None])+hexc(col)*m[...,None]
def put(b,n,x,y,s,flip=False,ton=0,foot=False,shadow=0):
    """x,y: middle of the lower edge"""
    o,a=get(n); 
    if ton: o=tone(o,ton)
    H,W=a.shape
    if shadow:
        h,w=b.shape[:2]; Y,X=np.mgrid[0:h,0:w].astype(np.float32); e=((X-x)/(W*s*.50))**2+((Y-(y-H*s*.045))/(H*s*.085))**2; m=np.clip(1.25-e,0,1)**.8*shadow; b=b*(1-m[...,None])+hexc('#1a0a3c')*m[...,None]
    return over(b,o,a,x-W*s/2,y-H*s,s,flip)
def scene(b,n,x,y,s,ton=.75,flip=False,fade=None,**k):
    o,a=get(n); o=tone(o,ton,**k); 
    if fade is not None: # towards the ground colour at the foot
        h=a.shape[0]; t=sm(fade[0],fade[1],np.linspace(0,1,h,dtype=np.float32))[:,None,None]; o=o*(1-t)+hexc(fade[2])*t
    return over(b,o,a,x,y,s,flip)
def road(b,y,c0='#5a2a96',c1='#1d0b45',line=True):
    h,w=b.shape[:2]; y=int(y); b[y:]=grad(h-y,w,[(0,c0),(1,c1)]); return b
SK={'pink':[(0,'#5a2fc4'),(.42,'#c64bd0'),(.72,'#ff6aa2'),(1,'#ffc6de')],'violet':[(0,'#2f1a86'),(.45,'#7d49e6'),(.8,'#e07be0'),(1,'#ffc9e6')],'hot':[(0,'#8b2fc0'),(.4,'#ff4f8b'),(.8,'#ff9fc4'),(1,'#ffe1ee')],'night':[(0,'#160a3a'),(.5,'#40208f'),(.85,'#a843c0'),(1,'#ff6fa8')]}
def person(n,w,h,sky,s=.72,dx=0,flip=False,seed=1,sx=.68,sy=.30,sr=.24,bg='sky1',bgx=-.5,y=1.0):
    b=grad(h,w,SK[sky]); b=sun(b,w*sx,h*sy,w*sr); b=clouds(b,seed,.12,.5); o,a=get(bg); z=h*.42/a.shape[0]*1.15; b=scene(b,bg,w*bgx,h*.44,z,.82,fade=(.55,.8,'#7a2f9c')); b=palm(b,w*(.02 if sx>.5 else .98),h*.98,h*.80,seed,lean=.10 if sx>.5 else -.10); b=put(b,'b_'+n,w*(.5+dx),h*y,s,flip); return b
