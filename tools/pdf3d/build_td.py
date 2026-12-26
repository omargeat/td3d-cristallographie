"""Figures 3D du fascicule de TD refaites à partir des modèles du site td3d-cristallographie (figures.js) :
mêmes atomes, rayons, couleurs et traits que le site, vue de départ « libre » du site, outil Toupie par défaut.
Les noms des objets 3D ne révèlent rien (seulement les étiquettes de l'énoncé : Ti, O, A, B...).
Usage : python3 build_td.py <PDF source> <PDF sortie>"""
import sys, os, json, math, subprocess, importlib.util, numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import idtf
from idtf import A
from swap import annotation, apparence_vide, N_
from pypdf import PdfWriter, PdfReader
from pypdf.generic import ArrayObject, FloatObject

SITE = '/home/claude/td3d-cristallographie'
spec = importlib.util.spec_from_file_location('tdar', SITE + '/tools/build-ar.py'); T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)

RZ = np.array([[0, -1, 0], [1, 0, 0], [0, 0, 1.]]); RY2 = np.diag([-1, 1, -1.]); RZ2 = np.diag([-1, -1, 1.])
RENOMME = {'ex3b': RZ, 'ex3d': RZ, 'ex3e': RZ, 'ex9': RZ, 'ex3c': RY2 @ RZ, 'ex13': RZ2}   # axes renommés sur le site (tools/build_figures.py) : x vers soi, y à droite, z en haut
def cadre_dessin(f):
    """Figure du site ramenée à l'ancien repère (celui de fit_vues.py et figures_td/) : rotation inverse autour du centre de la maille."""
    if f['id'] not in RENOMME: return f
    G = RENOMME[f['id']]; ax = f['axes']; C = np.array(ax[0][:3]) + sum(np.array(e[3:]) for e in ax) / 2
    Q = lambda p: list(C + G.T @ (np.array(p, float) - C))
    return dict(f, atomes=[[a[0]] + Q(a[1:4]) for a in f['atomes']], traits=[Q(t[0:3]) + Q(t[3:6]) + [t[6]] for t in f['traits']])

def figures(cadre='site'):
    js = ("const vm=require('vm'),fs=require('fs');const c={window:{}};vm.createContext(c);"
          "vm.runInContext(fs.readFileSync(process.argv[1],'utf8'),c);console.log(JSON.stringify(c.window.TD3D_FIGURES));")
    F = {f['id']: f for f in json.loads(subprocess.run(['node', '-e', js, SITE + '/figures.js'], capture_output=True, text=True, check=True).stdout)}
    return {k: cadre_dessin(f) for k, f in F.items()} if cadre == 'dessin' else F

NOMS_TRAITS = {'maille': 'Aretes de la maille', 'maille2': 'Aretes de la seconde maille', 'fin': 'Traits fins', 'liaison': 'Liaisons'}
MIROIR = set()   # (plus de miroir : avec la convention x vers soi, y à droite, les dessins du TD et le site concordent)   # dessins du TD en miroir du site (atome B en 1/3, 2/3, 1/2) : modèle retourné y -> -y
def redresser(n, up):
    """L'outil Toupie d'Acrobat garde l'axe z du modèle vertical à l'écran : si le haut du dessin est un autre axe du cristal,
    la figure « saute » au premier geste. On tourne donc le modèle (rotation Q du cube) pour que l'axe du cristal vertical
    sur le dessin devienne z, et la vue de départ a pour haut exactement z."""
    import itertools
    up = np.asarray(up, float); k = int(np.argmax(abs(up))); e = np.zeros(3); e[k] = np.sign(up[k])
    for p in itertools.permutations(range(3)):
        for sg in itertools.product((1, -1), repeat=3):
            Q = np.zeros((3, 3))
            for i in range(3): Q[i, p[i]] = sg[i]
            if np.linalg.det(Q) > 0 and np.allclose(Q @ e, [0, 0, 1]): return Q, Q @ np.asarray(n, float)
def objets(S, Q=np.eye(3)):
    m = np.array([1, -1, 1.]) if S['id'] in MIROIR else np.ones(3)
    tr = lambda p: Q @ (np.asarray(p, float) * m)
    S = dict(S, atomes=[[a[0]] + list(tr(a[1:4])) for a in S['atomes']], traits=[list(tr(t[0:3])) + list(tr(t[3:6])) + [t[6]] for t in S['traits']])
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

# cadre 3D réduit (dx0, dy0, dx1, dy1 en points) pour que le symbole 3D voisin reste hors de la 3D, visible et cliquable une fois la 3D activée
RECADRE = {(3, 320, 212): (0, 4, 0, 0)}
SITE_URL = 'https://omargeat.github.io/td3d-cristallographie/'
# symboles 3D de la page (cadre en points, origine en haut à gauche) -> page du site ; page 2 : un symbole pour les figures (a) à (e), un pour le hc
LIENS = [(2, (59, 424, 85, 450), 'index.html#ex3a'), (2, (446, 726, 471, 751), 'index.html#ex3hc1'), (3, (416, 629, 442, 655), 'ex4.html'),
         (5, (492, 398, 518, 424), 'ex9.html'), (7, (413, 713, 439, 739), 'ex13.html'), (8, (279, 597, 305, 623), 'ex14.html')]
VUES = json.load(open(os.path.join(ICI, 'vues_dessin.json')))   # vue de départ = orientation du dessin du TD (fit_vues.py)

if __name__ == '__main__':
    src, dst = sys.argv[1], sys.argv[2]
    F = figures(); os.makedirs(ICI + '/u3d', exist_ok=True)
    env = dict(os.environ, LD_LIBRARY_PATH='/home/claude/ext/u3d-inst/lib', U3D_LIBDIR='/home/claude/ext/u3d-inst/lib', LC_ALL='en_US.UTF-8')
    modeles = {}
    for fid in sorted(set(PLAN.values())):
        V = VUES.get(fid, {'n': F[fid]['libre'][0], 'up': F[fid]['libre'][1]}); Q, n = redresser(V['n'], V['up'])
        o = objets(F[fid], Q); base = f'{ICI}/u3d/{fid}'
        idtf.ecrire(o, base + '.idtf')
        r = subprocess.run([idtf.CONV, '-i', base + '.idtf', '-o', base + '.u3d'], capture_output=True, text=True, env=env)
        R = float(max(np.linalg.norm(x[2], axis=1).max() for x in o))
        modeles[fid] = (base + '.u3d', R, tuple(n), (0, 0, 1))
        print(fid, os.path.getsize(base + '.u3d') // 1024, 'ko', 'R=', round(R))
    # figures redessinées au trait (vecto/vec_<id>.pdf, tdfigs.py) posées dans la page, sous les zones 3D :
    # elles remplacent les images d'origine (JPEG flous dans Aperçu) ; la zone 3D a une apparence transparente avant le clic
    import pymupdf
    d = pymupdf.open(src)
    for pn in range(len(d)):
        for a in d[pn].annots() or []:
            if a.type[1] != '3D': continue
            r = a.rect; H = d[pn].rect.height; k = (pn + 1, round(r.x0), round(H - r.y1))
            d[pn].show_pdf_page(r, pymupdf.open(os.path.join(ICI, 'vecto', f'vec_{PLAN[k]}.pdf')), 0)
    tmp = dst + '.tmp.pdf'; d.save(tmp, garbage=3, deflate=True); d.close()
    w = PdfWriter(clone_from=tmp)
    for pi, page in enumerate(w.pages):
        annots = page['/Annots'].get_object() if '/Annots' in page else None
        if not annots: continue
        for idx in range(len(annots)):
            old = annots[idx].get_object()
            if old.get('/Subtype') != '/3D': continue
            rect = [float(x) for x in old['/Rect']]; k = (pi + 1, round(rect[0]), round(rect[1]))
            fid = PLAN[k]; f, R, n, up = modeles[fid]
            cadre = old['/Rect']
            if k in RECADRE: cadre = ArrayObject(FloatObject(a + b) for a, b in zip(rect, RECADRE[k]))
            cr = [float(x) for x in cadre]
            annots[idx] = annotation(w, page, cadre, f, R, n, up, fid, apparence_vide(w, cr))   # transparente : on voit la figure de la page
            print('remplacé', k, fid)
    # symbole 3D cliquable : ouvre la figure sur le site (pour qui n'a pas Acrobat : aperçu du Mac, navigateur, Ametice)
    from pypdf.generic import DictionaryObject, NameObject as Nm, NumberObject, TextStringObject
    for pg, (x0, y0, x1, y1), url in LIENS:
        page = w.pages[pg - 1]
        if '/Annots' not in page: page[Nm('/Annots')] = ArrayObject()
        H = float(page.mediabox.height)
        lien = DictionaryObject({Nm('/Type'): Nm('/Annot'), Nm('/Subtype'): Nm('/Link'), Nm('/Rect'): ArrayObject(FloatObject(v) for v in (x0, H - y1, x1, H - y0)),
                                 Nm('/Border'): ArrayObject([NumberObject(0)] * 3), Nm('/H'): Nm('/I'),
                                 Nm('/A'): DictionaryObject({Nm('/S'): Nm('/URI'), Nm('/URI'): TextStringObject(SITE_URL + url)})})
        page['/Annots'].get_object().append(w._add_object(lien)); print('lien', pg, url)
    import io
    t = io.BytesIO(); w.write(t); t.seek(0); w2 = PdfWriter(); w2.append(PdfReader(t)); w2.write(dst)
    os.remove(tmp); print(dst, os.path.getsize(dst) // 1024, 'ko')
