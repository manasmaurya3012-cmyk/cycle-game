# part of the posters of assets/ui: run from the repository, in the order given in PROGRESS.md; works in a folder art/ that is not kept
import cv2,numpy as np
D=np.array
INK=D([36,16,79],np.float32)/255   # rgb deep purple
def pair(p,big=True):
    k=cv2.imread(p+'_0.png')[:,:,::-1].astype(np.float32)/255; w=cv2.imread(p+'_1.png')[:,:,::-1].astype(np.float32)/255
    a=np.clip(1-(w-k).mean(2)*1.02,0,1); a[a<.08]=0
    c=k/np.maximum(a,.15)[...,None]; c=np.clip(c,0,1)
    if big:
        n,l,s,_=cv2.connectedComponentsWithStats((a>.3).astype(np.uint8),connectivity=8); m=l==(1+np.argmax(s[1:,4])); m=cv2.dilate(m.astype(np.uint8),np.ones((5,5)))>0; a=a*m
    return c,a
def crop(c,a,pad=6):
    y,x=np.where(a>.2); y0,y1,x0,x1=max(0,y.min()-pad),y.max()+pad,max(0,x.min()-pad),x.max()+pad
    return c[y0:y1,x0:x1],a[y0:y1,x0:x1]
def sm(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def toon(c,a=None,n=6,it=5,line=1.0,shade=.45,sat=1.25,gam=.85,sig=1.0,rim=0,rimc=(1,.45,.68),tint=(1,.86,.95),th=.012):
    """flat painted areas, a purple shade, ink lines"""
    g=(np.clip(c,0,1)*255).astype(np.uint8)
    if a is not None: # so that the lines do not see the background
        bgd=cv2.blur((c*a[...,None]).astype(np.float32),(61,61))/np.maximum(cv2.blur(a.astype(np.float32),(61,61)),.02)[...,None]; g=(np.clip(c*a[...,None]+bgd*(1-a[...,None]),0,1)*255).astype(np.uint8)
    for _ in range(it): g=cv2.bilateralFilter(g,9,26,5)
    f=g.astype(np.float32)/255; lab=cv2.cvtColor(f,cv2.COLOR_RGB2LAB); L=np.clip(lab[...,0]/100,0,1)**gam
    q=np.round(L*n)/n; e=(L-q)*n; Lq=q+np.tanh(e*7)*.5/n/np.tanh(3.5); Lq=np.clip(Lq,0,1); lab[...,0]=Lq*100; lab[...,1:]*=sat
    o=np.clip(cv2.cvtColor(lab,cv2.COLOR_LAB2RGB),0,1)
    s=(1-sm(.05,.62,Lq))[...,None]*shade; o=o*(1-s)+ (D([.23,.10,.48])*(.55+1.1*Lq[...,None]))*s; h=sm(.55,.95,Lq)[...,None]; o=o*(1-h+h*D(tint))
    # ink
    G=cv2.cvtColor(g,cv2.COLOR_RGB2GRAY).astype(np.float32)/255; d=cv2.GaussianBlur(G,(0,0),sig)-cv2.GaussianBlur(G,(0,0),sig*1.7); ln=sm(th*.5,th*2.0,-d)*line
    o=o*(1-ln[...,None])+INK*.75*ln[...,None]
    if a is not None:
        A=a.astype(np.float32); ed=A-cv2.erode(A,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5))); ed=cv2.GaussianBlur(ed,(0,0),.8)*.85*min(1,line*1.2); o=o*(1-ed[...,None])+INK*.75*ed[...,None]
        if rim:
            w=abs(rim); M=np.float32([[1,0,rim],[0,1,w*.55]]); sh=cv2.warpAffine(cv2.GaussianBlur(A,(0,0),1.2),M,(A.shape[1],A.shape[0])); r=np.clip(A-sh,0,1)*A; r=sm(.35,.75,cv2.GaussianBlur(r,(0,0),1))*(.4+.6*sm(.1,.5,Lq)); o=o*(1-r[...,None]*.9)+D(rimc)*r[...,None]*.9
    return np.clip(o,0,1).astype(np.float32)
def grad(h,w,stops,ang=0):
    y,x=np.mgrid[0:h,0:w].astype(np.float32); t=(y/h*np.cos(ang)+x/w*np.sin(ang)); t=(t-t.min())/(t.max()-t.min()); ps=[s[0] for s in stops]; return np.stack([np.interp(t,ps,[int(s[1][i:i+2],16)/255 for s in stops]) for i in (1,3,5)],2).astype(np.float32)
def over(bg,c,a,x,y,scale=1,flip=False):
    if flip: c,a=c[:,::-1],a[:,::-1]
    h,w=a.shape; s=(int(w*scale),int(h*scale)); it=cv2.INTER_AREA if scale<1 else cv2.INTER_CUBIC; c=cv2.resize(np.ascontiguousarray(c*a[...,None]).astype(np.float32),s,interpolation=it); a=np.clip(cv2.resize(np.ascontiguousarray(a).astype(np.float32),s,interpolation=it),0,1); c=np.clip(c,0,1); H,W=bg.shape[:2]; x,y=int(x),int(y); x0,y0,x1,y1=max(0,x),max(0,y),min(W,x+s[0]),min(H,y+s[1])
    if x1<=x0 or y1<=y0: return bg
    A=a[y0-y:y1-y,x0-x:x1-x,None]; bg[y0:y1,x0:x1]=bg[y0:y1,x0:x1]*(1-A)+c[y0-y:y1-y,x0-x:x1-x]; return bg
def save(p,i,q=88): cv2.imwrite(p,(np.clip(i,0,1)*255+.5).astype(np.uint8)[:,:,::-1],[cv2.IMWRITE_WEBP_QUALITY,q] if p.endswith('webp') else [cv2.IMWRITE_JPEG_QUALITY,92])
