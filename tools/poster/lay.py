# puts the shots of photo.cjs together and writes assets/ui: python3 lay.py shotdir [preview.jpg]. Natural colours: only a little more light and contrast, and what lies behind a person slightly out of focus
import sys,cv2,numpy as np
D=sys.argv[1]; F=np.float32
def rd(n): return cv2.imread(f'{D}/{n}.png').astype(F)/255
def grade(i,g=.86,c=1.10): i=np.clip(i,0,1)**g; i=np.clip(.46+(i-.46)*c,0,1); return i
def soft(i,k): return cv2.GaussianBlur(i,(0,0),k) if k else i
def cut(n):
    """a person: colour times alpha, and alpha"""
    b,w=rd('p_'+n+'_0'),rd('p_'+n+'_1'); a=np.clip(1-(w-b).mean(2),0,1); a[a<.02]=0; return b,a
def put(bg,n,x,y,h):
    """x: middle, y: upper edge, h: height, all in parts of the height of the picture"""
    H,W=bg.shape[:2]; c,a=cut(n); s=h*H/c.shape[0]; c,a=[cv2.resize(i,None,fx=s,fy=s,interpolation=cv2.INTER_AREA) for i in (c,a)]; hh,ww=a.shape; X,Y=int(x*H-ww/2),int(y*H); x0,x1,y0,y1=max(0,X),min(W,X+ww),max(0,Y),min(H,Y+hh); q=np.s_[y0-Y:y1-Y,x0-X:x1-X]; o=bg.copy(); o[y0:y1,x0:x1]=bg[y0:y1,x0:x1]*(1-a[q][...,None])+grade(c[q]/np.maximum(a[q][...,None],1e-3),.92,1.04)*a[q][...,None]; return o
def save(n,i,w,h,q=82):
    i=cv2.resize(i,(w,h),interpolation=cv2.INTER_AREA); i=i+(i-cv2.GaussianBlur(i,(0,0),1.0))*.25; i=(np.clip(i,0,1)*255+.5).astype(np.uint8); cv2.imwrite(f'assets/ui/{n}.webp',i,[cv2.IMWRITE_WEBP_QUALITY,q]); return i
def fill(i,w,h):
    s=max(w/i.shape[1],h/i.shape[0]); i=cv2.resize(i,(round(i.shape[1]*s),round(i.shape[0]*s)),interpolation=cv2.INTER_AREA); x,y=(i.shape[1]-w)//2,(i.shape[0]-h)//2; return i[y:y+h,x:x+w]
O={}
import re,os
WHO=re.findall(r"\['(\w+)', '\w+', ",open('src/who.js').read()); B='arjun riya veer maya sunny tina'.split()
for i,n in enumerate(WHO): O[n]=save('../people/card_'+n,put(soft(grade(rd('b_'+B[i%6])),5),n,.255,.015,1.02),400,783,78)
L=fill(grade(rd('b_load')),3280,1534); H=1534; L=put(soft(L,2.2),'arjun',.27,.02,1.02); L=put(L,'riya',1640*2/H-.27,.02,1.02); O['load']=save('load',L,1640,767,82)
C=soft(grade(rd('continue')),2.5); O['continue']=save('continue',put(C,'arjun',.80,.06,1.10),920,702)
O['new']=save('new',grade(rd('new')),920,702)
for n in ('roam','races','jobs'): O[n]=save(n,grade(rd(n)),900,396)
if len(sys.argv)>2:
    r=lambda n,h: cv2.resize(O[n],(round(O[n].shape[1]*h/O[n].shape[0]),h),interpolation=cv2.INTER_AREA); rows=[np.hstack([r(n,240) for n in WHO]),np.hstack([r(n,440) for n in ('load','continue')]),np.hstack([r(n,300) for n in ('new','roam','races')]),r('jobs',300)]; w=max(i.shape[1] for i in rows); cv2.imwrite(sys.argv[2],np.vstack([cv2.copyMakeBorder(i,2,2,0,w-i.shape[1],cv2.BORDER_CONSTANT) for i in rows]),[1,92])
