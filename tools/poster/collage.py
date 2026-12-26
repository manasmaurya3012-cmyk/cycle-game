# part of the posters of assets/ui: run from the repository, in the order given in PROGRESS.md; works in a folder art/ that is not kept
from mk import *
from cards import *
from people import *
W,H=1840,860; SL=-.17; G=9
out=np.ones((H,W,3),np.float32)*hexc('#1a0b3d')
def quad(x0,x1,y0=-40,y1=H+40,t=.05):
    """a slanted panel: x at half height, y at the middle; the cross gaps lean too"""
    X=lambda x,y:x+SL*(y-H/2); f=lambda x,y:(X(x,y+t*(x-W/2)),y+t*(x-W/2)); return [f(x0,y0),f(x1,y0),f(x1,y1),f(x0,y1)]
def panel(img,q,line=2.2):
    m=poly_a(H,W,q); xs=[p[0] for p in q]; ys=[p[1] for p in q]; global out
    out=out*(1-m[...,None])+img*m[...,None]
    im=Image.new('L',(W*2,H*2),0); ImageDraw.Draw(im).line([(x*2,y*2) for x,y in q+[q[0]]],fill=255,width=int(line*2)); l=np.asarray(im.resize((W,H),Image.LANCZOS)).astype(np.float32)/255*.92; out=out*(1-l[...,None])+l[...,None]
def fit(img,x0,y0,w,h):
    """lays a picture on the sheet so that it fills x0,y0,w,h"""
    s=max(w/img.shape[1],h/img.shape[0]); i=cv2.resize(img,(int(img.shape[1]*s)+1,int(img.shape[0]*s)+1),interpolation=cv2.INTER_AREA); c=np.zeros((H,W,3),np.float32); dx,dy=int(x0-(i.shape[1]-w)/2),int(y0-(i.shape[0]-h)/2); a0,b0=max(0,dy),max(0,dx); a1,b1=min(H,dy+i.shape[0]),min(W,dx+i.shape[1]); c[a0:a1,b0:b1]=i[a0-dy:a1-dy,b0-dx:b1-dx]; return c
X=[-200,470,880,1330,2060]; g=G
def who(n,w,h,**k): s=Z[n]; return person(n,w,h,k.get('sky',s[0]),s=k.get('s',.8),dx=k.get('dx',0),flip=k.get('flip',bool(s[3])),seed=s[4],bgx=-.4,y=k.get('y',1.0),sx=k.get('sx',.7),sy=k.get('sy',.3))
panel(fit(who('arjun',640,900,s=.74,dx=.02,flip=False,y=1.0),-60,0,640,H),quad(X[0],X[1]-g))
panel(fit(who('maya',520,480,s=.54,dx=.05,sky='violet',y=1.2,sx=.2),420,0,520,450),quad(X[1]+g,X[2]-g,-60,430-g))
panel(fit(new(900,860),400,410,520,480),quad(X[1]+g,X[2]-g,430+g,H+60))
panel(fit(roam(1100,560),820,-20,560,330),quad(X[2]+g,X[3]-g,-60,300-g))
panel(fit(races(1000,470),800,540,560,330),quad(X[2]+g,X[3]-g,560+g,H+60))
c=grad(420,760,SK['pink']); c=sun(c,430,170,120); c=clouds(c,4,.05,.5); c=scene(c,'sky1',-60,-40,.55,.7,fade=(.55,.8,'#6a2a98')); panel(fit(c,860,300,500,270),quad(X[2]+g,X[3]-g,300+g,560-g))
panel(fit(who('riya',620,560,s=.64,dx=.0,flip=True,sky='hot',y=1.16,sx=.8),1250,0,620,560),quad(X[3]+g,X[4],-60,470-g))
b=grad(480,900,SK['pink']); b=sun(b,500,150,110); b=clouds(b,3,.05,.5); b=scene(b,'sky1',-160,-160,.75,.75,fade=(.45,.62,'#6a2a98')); b=road(b,300,'#6a2a98','#1d0b45'); b=palm(b,800,440,380,5,lean=-.1); b=put(b,'shola',430,440,.66,shadow=.7)
panel(fit(b,1190,440,760,440),quad(X[3]+g,X[4],470+g,H+60))
# a purple shade under the name and at the foot
Y,XX=np.mgrid[0:H,0:W].astype(np.float32); m=np.exp(-(((XX-W/2)/520)**2+((Y-H*.47)/190)**2)**1.3)*.80; out=out*(1-m[...,None])+hexc('#1d0b45')*m[...,None]; m=sm(H*.66,H*1.02,Y)*.88; out=out*(1-m[...,None])+hexc('#1a0b3d')*m[...,None]
save('art/o/load.png',out); save('art/s.jpg',out)

save('assets/ui/load.webp',cv2.resize(out,(1640,767),interpolation=cv2.INTER_AREA),80)
