"""Figures 3D du fascicule de TD refaites à partir des modèles du site td3d-cristallographie (figures.js) :
mêmes atomes, rayons, couleurs et traits que le site, vue de départ « libre » du site, outil Toupie par défaut.
Les noms des objets 3D ne révèlent rien (seulement les étiquettes de l'énoncé : Ti, O, A, B...).
Usage : python3 build_td.py <PDF source> <PDF sortie>"""
import sys, os, json, math, subprocess, importlib.util, numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import idtf
from idtf import A
from swap import annotation, N_
from pypdf import PdfWriter, PdfReader
from pypdf.generic import ArrayObject, FloatObject

SITE = '/home/claude/td3d-cristallographie'
spec = importlib.util.spec_from_file_location('tdar', SITE + '/tools/build-ar.py'); T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)

def figures():
    js = ("const vm=require('vm'),fs=require('fs');const c={window:{}};vm.createContext(c);"
          "vm.runInContext(fs.readFileSync(process.argv[1],'utf8'),c);console.log(JSON.stringify(c.window.TD3D_FIGURES));")
    return {f['id']: f for f in json.loads(subprocess.run(['node', '-e', js, SITE + '/figures.js'], capture_output=True, text=True, check=True).stdout)}

NOMS_TRAITS = {'maille': 'Aretes de la maille', 'maille2': 'Aretes de la seconde maille', 'fin': 'Traits fins', 'liaison': 'Liaisons'}
MIROIR = {'ex3hc1', 'ex3hc2', 'ex14'}   # dessins du TD en miroir du site (atome B en 1/3, 2/3, 1/2) : modèle retourné y -> -y
def objets(S):
    m = np.array([1, -1, 1.]) if S['id'] in MIROIR else np.ones(3)
    S = dict(S, atomes=[[a[0]] + list(np.array(a[1:4]) * m) for a in S['atomes']], traits=[list(np.array(t[0:3]) * m) + list(np.array(t[3:6]) * m) + [t[6]] for t in S['traits']])
    at = [(a[0], np.array(a[1:4], float)) for a in S['atomes']]
    pts = [p for _, p in at] + [np.array(t[0:3], float) for t in S['traits']] + [np.array(t[3:6], float) for t in S['traits']]
    c = (np.min(pts, 0) + np.max(pts, 0)) / 2; P = lambda p: (np.asarray(p, float) - c) * A
    out = []
    for sp, e in S['especes'].items():
        m = [T.sphere(P(p), e['r'] * A, 20) for s, p in at if s == sp]
        if m: out.append(('Atomes ' + idtf.propre(e['nom']), T.rgb(T.TEINTES[e['teinte']]), *T.fusion(m)))
    for k, (coul, r) in T.TRAITS.items():
        m = [T.cylindre(P(t[0:3]), P(t[3:6]), r * A, 8 if r < .01 else 16) for t in S['traits'] if t[6] == k and np.linalg.norm(np.subtract(t[0:3], t[3:6])) > 1e-6]
        if m: out.append((NOMS_TRAITS[k], T.rgb(coul), *T.fusion(m)))
    return out

# annotations du TD (sans nom) repérées par page et coin bas gauche du cadre (points PDF, arrondis)
PLAN = {(2, 462, 118): 'ex3hc2', (2, 371, 117): 'ex3hc1', (2, 111, 414): 'ex3a', (2, 279, 410): 'ex3b', (2, 423, 307): 'ex3c',
        (2, 104, 280): 'ex3e', (2, 263, 281): 'ex3d', (3, 320, 212): 'ex4', (5, 320, 414): 'ex9', (7, 235, 49): 'ex13', (8, 101, 218): 'ex14'}

VUES = json.load(open(os.path.join(ICI, 'vues_dessin.json')))   # vue de départ = orientation du dessin du TD (fit_vues.py)

if __name__ == '__main__':
    src, dst = sys.argv[1], sys.argv[2]
    F = figures(); os.makedirs(ICI + '/u3d', exist_ok=True)
    env = dict(os.environ, LD_LIBRARY_PATH='/home/claude/ext/u3d-inst/lib', U3D_LIBDIR='/home/claude/ext/u3d-inst/lib', LC_ALL='en_US.UTF-8')
    modeles = {}
    for fid in sorted(set(PLAN.values())):
        o = objets(F[fid]); base = f'{ICI}/u3d/{fid}'
        idtf.ecrire(o, base + '.idtf')
        r = subprocess.run([idtf.CONV, '-i', base + '.idtf', '-o', base + '.u3d'], capture_output=True, text=True, env=env)
        R = float(max(np.linalg.norm(x[2], axis=1).max() for x in o))
        V = VUES.get(fid, {'n': F[fid]['libre'][0], 'up': F[fid]['libre'][1]}); modeles[fid] = (base + '.u3d', R, V['n'], V['up'])
        print(fid, os.path.getsize(base + '.u3d') // 1024, 'ko', 'R=', round(R))
    w = PdfWriter(clone_from=src)
    for pi, page in enumerate(w.pages):
        annots = page['/Annots'].get_object() if '/Annots' in page else None
        if not annots: continue
        for idx in range(len(annots)):
            old = annots[idx].get_object()
            if old.get('/Subtype') != '/3D': continue
            rect = [float(x) for x in old['/Rect']]; k = (pi + 1, round(rect[0]), round(rect[1]))
            fid = PLAN[k]; f, R, n, up = modeles[fid]
            annots[idx] = annotation(w, page, old['/Rect'], f, R, n, up, fid, old['/AP'])   # même image avant le clic que l'original
            print('remplacé', k, fid)
    import io
    t = io.BytesIO(); w.write(t); t.seek(0); w2 = PdfWriter(); w2.append(PdfReader(t)); w2.write(dst)
    print(dst, os.path.getsize(dst) // 1024, 'ko')
