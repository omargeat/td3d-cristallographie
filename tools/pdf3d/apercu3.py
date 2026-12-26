# aperçu de la vue de départ (projection orthographique, approximation du rendu Acrobat) à côté de la figure du TD
import json, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Circle
import pymupdf as fitz
from build_td import figures, PLAN, T
F=figures(); doc=fitz.open('td.pdf')
fig,axs=plt.subplots(4,6,figsize=(18,12)); axs=axs.ravel(); k=0
for (pg,x0,y0),fid in PLAN.items():
    S=F[fid]
    if fid in ('ex3hc1','ex3hc2','ex14'): S=dict(S,atomes=[[a[0],a[1],-a[2],a[3]] for a in S['atomes']],traits=[[t[0],-t[1],t[2],t[3],-t[4],t[5],t[6]] for t in S['traits']])
    V=json.load(open('vues_dessin.json'))[fid]; n,up=np.array(V['n']),np.array(V['up']); n=n/np.linalg.norm(n); z=-n; y=up-up@z*z; y/=np.linalg.norm(y); x=np.cross(y,n)   # droite de l'écran (droite × haut = vers l'observateur)
    a=doc[pg-1]; r=[an for an in a.annots() if round(an.rect.x0)==x0 and round(842-an.rect.y1)==y0]
    rect=[an.rect for an in a.annots() if abs(an.rect.x0-x0)<1 and abs((842-an.rect.y1)-y0)<1][0]
    pm=a.get_pixmap(matrix=fitz.Matrix(2,2),clip=rect,annots=True)
    import PIL.Image as I; im=I.frombytes('RGB',(pm.width,pm.height),pm.samples)
    axs[k].imshow(im); axs[k].set_title(fid+' (poly)'); axs[k].axis('off'); k+=1
    ax=axs[k]; k+=1; ax.set_aspect('equal'); ax.axis('off'); ax.set_title(fid+' (3D, vue de départ)')
    items=[]
    for t in S['traits']:
        p,q=np.array(t[0:3]),np.array(t[3:6]); items.append(((p+q)/2@z,'t',p,q,t[6]))
    for at in S['atomes']:
        p=np.array(at[1:4]); e=S['especes'][at[0]]; items.append((p@z,'a',p,e))
    for it in sorted(items,key=lambda i:-i[0]):
        if it[1]=='t':
            _,_,p,q,kind=it; c,rr=T.TRAITS[kind]; ax.plot([p@x,q@x],[p@y,q@y],color=c,lw=max(.6,rr*250),solid_capstyle='round')
        else:
            _,_,p,e=it; ax.add_patch(Circle((p@x,p@y),e['r'],fc=T.TEINTES[e['teinte']],ec='k',lw=.4))
    ax.autoscale_view()
for a in axs[k:]: a.axis('off')
plt.tight_layout(); plt.savefig('apercu_dessin3.png',dpi=70)
