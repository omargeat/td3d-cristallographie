# Lit un export Jmol (.obj) : sphères = atomes (ou embouts de liaison), cylindres = liaisons, arêtes de maille, axes.
import numpy as np, collections, sys, json, glob, os
def parse(f):
    V=[]; objs=[]; cur=None
    for line in open(f,errors='replace'):
        if line.startswith('v '): V.append([float(x) for x in line.split()[1:4]])
        elif line.startswith('g '): cur={'name':line[2:].strip(),'vi':[],'mat':None}; objs.append(cur)
        elif line.startswith('usemtl') and cur is not None and cur['mat'] is None: cur['mat']=line.split(None,1)[1].strip()
        elif line.startswith('f ') and cur is not None: cur['vi']+= [int(t.split('/')[0]) for t in line.split()[1:]]
    V=np.array(V); out=[]
    for o in objs:
        if not o['vi']: continue
        idx=np.unique(np.array(o['vi']))-1; P=V[idx]; ext=P.max(0)-P.min(0)
        o2={'name':o['name'],'mat':o['mat'],'n':len(idx),'c':P.mean(0),'ext':ext}
        if len(idx)==72 or len(idx)==37:   # cylindre : ses deux extrémités = centres des deux couronnes de sommets
            # axe principal par ACP
            Q=P-P.mean(0); u=np.linalg.svd(Q,full_matrices=False)[2][0]; t=Q@u
            o2['a']=P[t<0].mean(0); o2['b']=P[t>0].mean(0); o2['kind']='cyl'; o2['r']=float(np.median(np.linalg.norm(Q-np.outer(t,u),axis=1)))
        else: o2['kind']='sph'; o2['r']=float(ext.mean()/2)
        out.append(o2)
    return out
if __name__=='__main__':
    U='/root/.claude/uploads/601221ac-7ecb-5679-9fc0-cc3c8b9306db/'
    for f in sorted(glob.glob(U+'*.obj')):
        O=parse(f); name=os.path.basename(f).split('-',1)[1]
        print('\n==',name)
        sph=collections.Counter((o['name'],o['mat'],round(o['r'],2)) for o in O if o['kind']=='sph')
        cyl=collections.Counter((o['name'],o['mat'],round(o['r'],2),round(float(np.linalg.norm(o['b']-o['a'])),2)) for o in O if o['kind']=='cyl')
        print('  sphères :',dict(sph)); print('  cylindres :',dict(list(cyl.items())[:14]))
        A=np.array([o['c'] for o in O if o['kind']=='sph']); print('  étendue des sphères :',np.round(A.min(0),2),np.round(A.max(0),2))
