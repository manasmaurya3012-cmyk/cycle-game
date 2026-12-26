# part of the posters of assets/ui: run from the repository, in the order given in PROGRESS.md; works in a folder art/ that is not kept
from mk import *
W,H=460,900
Z=dict(arjun=('pink',.70,.00,0,1),riya=('violet',.74,-.04,1,2),veer=('hot',.70,-.02,1,3),maya=('pink',.72,.02,0,4),sunny=('violet',.70,.03,0,5),tina=('hot',.76,-.02,1,6))
if __name__=='__main__':
    R=[]
    for n,(k,s,dx,f,sd) in Z.items():
        i=person(n,W,H,k,s=s,dx=dx,flip=bool(f),seed=sd,sx=.74 if sd%2 else .26,bgx=-.35-.5*(sd%3),y=1.02); save(f'art/o/{n}.png',i); save('assets/ui/'+n+'.webp',cv2.resize(i,(400,783),interpolation=cv2.INTER_AREA),80); R.append(i)
    save('art/s.jpg',np.hstack(R))
