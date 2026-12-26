import numpy as np, cv2, itertools, json, PIL.Image as I
import fit_vues as FV
import pymupdf as fitz
from build_td import PLAN
doc=fitz.open('td.pdf')
def poster(fid):
    (pg,x0,y0)=[k for k,v in PLAN.items() if v==fid][0]; a=doc[pg-1]
    rect=[an.rect for an in a.annots() if abs(an.rect.x0-x0)<1 and abs((842-an.rect.y1)-y0)<1][0]
    pm=a.get_pixmap(matrix=fitz.Matrix(3,3),clip=rect,annots=True); return np.array(I.frombytes('RGB',(pm.width,pm.height),pm.samples).convert('L'))
def cercles(g,rmin,rmax):
    c=cv2.HoughCircles(cv2.GaussianBlur(g,(3,3),0),cv2.HOUGH_GRADIENT,1,minDist=rmin*1.5,param1=120,param2=14,minRadius=rmin,maxRadius=rmax)
    return np.zeros((0,3)) if c is None else c[0]
def rotations():
    out=[]
    for p in itertools.permutations(range(3)):
        for s in itertools.product((1,-1),repeat=3):
            R=np.zeros((3,3)); 
            for i in range(3): R[i,p[i]]=s[i]
            if np.linalg.det(R)>0: out.append(R)
    return out
def score(fid,R,ctr,circ):
    M,o,_,_=FV.ajuste(fid); P=np.array([R@(np.array(a[1:4])-ctr)+ctr for a in FV.F[fid]['atomes']]); S=(M@P.T).T+o
    d=np.sqrt(((S[:,None,:]-circ[None,:,:2])**2).sum(-1)).min(1); return float(np.median(d)), float(np.mean(d<12))
if __name__=='__main__':
    import sys
    for fid in sys.argv[1:]:
        g=poster(fid); circ=cercles(g,7,22); S=FV.F[fid]; P=np.array([a[1:4] for a in S['atomes']]); ctr=(P.min(0)+P.max(0))/2
        res=[]
        for R in rotations():
            Pr=np.array([R@(p-ctr)+ctr for p in P])
            if not np.allclose(np.sort(np.round(Pr,3),axis=0),np.sort(np.round(P,3),axis=0),atol=1e-2) and not np.allclose(Pr.min(0),P.min(0),atol=1e-2): continue
            if not (np.allclose(Pr.min(0),P.min(0),atol=1e-2) and np.allclose(Pr.max(0),P.max(0),atol=1e-2)): continue   # garde la boîte
            md,fr=score(fid,R,ctr,circ)
            # contraste entre espèces : intensité moyenne du dessin au centre projeté de chaque atome
            M,o,_,_=FV.ajuste(fid); moy={}
            for a,p in zip(S['atomes'],Pr):
                x,y=(M@p+o).round().astype(int); x=min(max(x,3),g.shape[1]-4); y=min(max(y,3),g.shape[0]-4)
                moy.setdefault(a[0],[]).append(g[y-3:y+4,x-3:x+4].mean())
            v=[np.mean(l) for l in moy.values()]; ct=float(np.std(v)) if len(v)>1 else 0
            res.append((md,fr,R,ct))
        res.sort(key=lambda r:(-round(r[1],2),round(r[0]),-r[3]))
        print(fid,'meilleurs (médiane, part, contraste):',[(round(r[0],1),round(r[1],2),round(r[3])) for r in res[:6]],' identité:',[(round(r[0],1),round(r[1],2),round(r[3])) for r in res if np.allclose(r[2],np.eye(3))])
        np.save(f'R_{fid}.npy',res[0][2])
