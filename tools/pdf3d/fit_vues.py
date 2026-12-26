# vue de départ = orientation du dessin du TD : ajustement affine site -> dessin (O et images de trois vecteurs), puis vue orthographique la plus proche
import json, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, PIL.Image as I
from build_td import figures, T, RENOMME
S3=3**.5; F=figures('dessin')   # ancien repère des dessins (voir RENOMME)
X,Y,Z=np.eye(3); A1,A2=X,np.array([-.5,S3/2,0])   # convention d'Olivier pour ses dessins : x vers soi, y vers la droite, z en haut   # mailles hexagonales : modèle mis en miroir (y -> -y) pour retrouver le dessin du TD (atome B en 1/3, 2/3, 1/2)
# (origine écran, [(vecteur site, image écran), x3]) en pixels des images grille_* (y vers le bas)
C={'ex3a':((25,290),[(X,(275,0)),(.644*Z,(0,-210)),(Y,(100,-62))]),
   'ex3b':((16,314),[(X,(256,0)),(Z,(0,-246)),(Y,(88,-52))]),
   'ex3c':((25,560),[(X,(262,0)),(1.966*Z,(0,-492)),(Y,(89,-50))]),
   'ex3d':((18,342),[(X,(267,0)),(Z,(0,-264)),(Y,(122,-63))]),
   'ex3e':((20,348),[(X,(275,0)),(Z,(0,-263)),(Y,(120,-67))]),
   'ex3hc1':((108,322),[(A1,(-90,83)),(A2,(124,6)),(1.633*Z,(0,-308))]),
   'ex3hc2':((150,388),[(A1,(-88,74)),(A2,(124,0)),(1.633*Z,(0,-305))]),
   'ex4':((200,485),[(X,(-103,52)),(Y,(327,0)),(Z,(0,-325))]),
   'ex9':((60,255),[(X,(160,0)),(Z,(0,-155)),(Y,(50,-52))]),
   'ex14':((208,340),[(A1,(-88,55)),(A2,(245,0)),(1.633*Z,(0,-320))]),
}
def ajuste(fid):
    o,c=C[fid]; V=np.array([v for v,_ in c]).T; Sc=np.array([s for _,s in c],float).T
    M=Sc@np.linalg.inv(V)                   # 2x3 : site -> écran (y vers le bas)
    r1=M[0]; r2=-M[1]                        # droite, haut
    n=np.cross(r1,r2); n/=np.linalg.norm(n); up=r2-r2@n*n; up/=np.linalg.norm(up)
    return M,np.array(o,float),n,up
if __name__=='__main__':
    out={}; ids=list(C); fig,axs=plt.subplots(len(ids),3,figsize=(12,4*len(ids)))
    for i,fid in enumerate(ids):
        M,o,n,up=ajuste(fid); nn,uu=(RENOMME[fid]@n,RENOMME[fid]@up) if fid in RENOMME else (n,up); out[fid]={'n':nn.round(4).tolist(),'up':uu.round(4).tolist()}; S=F[fid]
        im=I.open(f'grille_{fid}.png'); ax=axs[i,0]; ax.imshow(im); ax.set_title(fid+' : site projeté sur le dessin'); ax.axis('off')
        for at in S['atomes']:
            p=M@np.array(at[1:4])+o; e=S['especes'][at[0]]; ax.plot(*p,'o',ms=7,mfc='none',mec=T.TEINTES[e['teinte']],mew=2)
        ax=axs[i,1]; ax.imshow(im); ax.axis('off'); ax.set_title('dessin')
        ax=axs[i,2]; ax.set_aspect('equal'); ax.axis('off'); ax.set_title('3D, vue de départ')
        z=-n; y=up; x=np.cross(y,z); items=[]
        for t in S['traits']:
            p,q=np.array(t[0:3]),np.array(t[3:6]); items.append(((p+q)/2@z,'t',p,q,t[6]))
        for at in S['atomes']: items.append((np.array(at[1:4])@z,'a',np.array(at[1:4]),S['especes'][at[0]]))
        for it in sorted(items,key=lambda k:-k[0]):
            if it[1]=='t': c_,rr=T.TRAITS[it[4]]; ax.plot([it[2]@x,it[3]@x],[it[2]@y,it[3]@y],color=c_,lw=max(.6,rr*250))
            else: ax.add_patch(plt.Circle((it[2]@x,it[2]@y),it[3]['r'],fc=T.TEINTES[it[3]['teinte']],ec='k',lw=.4))
        ax.autoscale_view()
    plt.tight_layout(); plt.savefig('fit.png',dpi=45)
    import sys; json.dump(out,open('vues_dessin.json','w'),indent=0)
