# Fabrique figures.js : la description de chaque figure 3D du TD (atomes, traits, axes, vues).
# Huit figures viennent des exports Jmol résumés dans sources/*.json ; trois sont construites ici (MgO, graphite, hc maille simple).
# Usage : python3 tools/build_figures.py
import json, numpy as np, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S3 = np.sqrt(3)

def unit(v):
    v = np.array(v, float); return v / np.linalg.norm(v)

def vues(kind, a, b, c):
    """Rangées regardées de face, selon le système : [nom, direction de visée, direction du haut de l'écran]."""
    a, b, c = np.array(a, float), np.array(b, float), np.array(c, float)
    if kind == 'cub':
        return {'libre': [unit(a) + .5 * unit(b) + .4 * unit(c), c],
                'axes': [['001', c, -a], ['110', a + b, c], ['111', a + b + c, c]]}
    if kind == 'quad':
        return {'libre': [unit(a) + .5 * unit(b) + .4 * unit(c), c],
                'axes': [['001', c, -a], ['100', a, c], ['110', a + b, c]]}
    if kind == 'hex':
        return {'libre': [np.array([.866, .5, .4]), c],   # comme le site du cours : x vers soi un peu à gauche, y (à 120° de x) vers la droite
                'axes': [['001', c, np.array([0, 1, 0.])], ['100', a, c], ['120', a + 2 * b, c]]}

def boite(o, a, b, c):
    """Les 12 arêtes de la maille construite sur a, b, c à partir de o."""
    o, a, b, c = [np.array(v, float) for v in (o, a, b, c)]; T = []
    for u in (0, 1):
        for v in (0, 1):
            T.append([o + u * b + v * c, o + a + u * b + v * c, 'maille'])
            T.append([o + u * a + v * c, o + b + u * a + v * c, 'maille'])
            T.append([o + u * a + v * b, o + c + u * a + v * b, 'maille'])
    return T

def depuis_jmol(nom, especes, kind, traits_gris=None):
    """especes : {nom de l'atome dans le fichier : étiquette affichée}."""
    O = json.load(open(os.path.join(ROOT, 'sources', nom + '.json')))
    atomes, traits, aretes = [], [], []
    for o in O:
        if o['type'] == 'sph':
            cle = o['nom'].replace('_Atom', '')
            if o['nom'].endswith('_Atom') and cle.rstrip('0123456789') in especes:
                atomes.append([especes[cle.rstrip('0123456789')], np.array(o['c']), o['r']])
            continue
        A, B = np.array(o['a']), np.array(o['b']); L = np.linalg.norm(B - A)
        if L < .5 or o['nom'].startswith('Circle'): continue
        if o['mat'] in ('kffffff', 'k0000ff', 'k008000', 'kff0000'):      # arêtes de maille (trois sont colorées : les axes de Jmol)
            aretes.append([A, B]); traits.append([A, B, 'maille'])
        else:
            traits.append([A, B, traits_gris or 'liaison'])
    # vecteurs de base : les trois arêtes qui partent du sommet le plus proche de l'origine
    if aretes:
        pts = [p for e in aretes for p in e]; o = min(pts, key=lambda p: np.linalg.norm(p))
        vec = []
        for A, B in aretes:
            if np.linalg.norm(A - o) < 1e-3: vec.append(B - o)
            elif np.linalg.norm(B - o) < 1e-3: vec.append(A - o)
        vec.sort(key=lambda v: (round(abs(v[2]), 3), -v[0]))                # c en dernier, a le long de x
        a, b, c = vec[0], vec[1], vec[2]
    else:
        o = a = b = c = None
    return atomes, traits, o, a, b, c

def fiche(id, titre, chap, especes, atomes, traits, o, a, b, c, kind, variante=None):
    L = float(np.linalg.norm(a))                                            # unité de longueur : le paramètre a
    rmax = max(r for _, _, r in atomes) / L
    k = .088 / rmax if rmax < .06 else 1                                     # atomes trop petits pour un téléphone : on les grossit
    rayons = {}
    for sp, _, r in atomes: rayons[sp] = round(r / L * k, 4)
    V = vues(kind, a, b, c); R = lambda v: [round(float(x), 4) for x in v]
    f = {'id': id, 'titre': titre, 'chapitre': chap,
            'especes': {sp: {'nom': e[0], 'teinte': e[1], 'r': rayons[sp]} for sp, e in especes.items() if sp in rayons},
            'atomes': [[sp] + R(p / L) for sp, p, _ in atomes],
            'traits': [R(A / L) + R(B / L) + [t] for A, B, t in traits],
            'axes': [R(o / L) + R(v / L) for v in (a, b, c)],
            'libre': [R(unit(V['libre'][0])), R(unit(V['libre'][1]))],
            'vues': [[n, R(unit(d)), R(unit(u))] for n, d, u in V['axes']]}
    if variante:   # autre dessin de la même figure, proposé par un bouton
        f['variante'] = {'nom': variante[0], 'atomes': [[sp] + R(p / L) for sp, p, _ in variante[1]], 'traits': [R(A / L) + R(B / L) + [k2] for A, B, k2 in variante[2]]}
    return f

F = []
CH1, CH3, CH4 = 'Chap. 1 : Systèmes cristallins', 'Chap. 3 : Cristaux ioniques', 'Chap. 4 : Cristaux covalents et moléculaires'

# --- Exercice 3, figures (a) à (e) : étiquettes de l'énoncé, rien d'autre
at, tr, o, a, b, c = depuis_jmol('TiO2', {'Ti': 'Ti', 'O': 'O'}, 'quad')
F.append(fiche('ex3a', 'Exercice 3 · figure (a)', CH1, {'Ti': ['Ti', 'cation'], 'O': ['O', 'anion']}, at, tr, o, a, b, c, 'quad'))
at, tr, o, a, b, c = depuis_jmol('KNbO3', {'K': 'K', 'Nb': 'Nb', 'O': 'O'}, 'cub')
F.append(fiche('ex3b', 'Exercice 3 · figure (b)', CH1, {'K': ['K', 'metal'], 'Nb': ['Nb', 'cation'], 'O': ['O', 'anion']}, at, tr, o, a, b, c, 'cub'))
at, tr, o, a, b, c = depuis_jmol('FeCuS2', {'Cu': 'Cu', 'Co': 'Fe', 'S': 'S'}, 'quad')   # dans le fichier, le fer est noté Co
F.append(fiche('ex3c', 'Exercice 3 · figure (c)', CH1, {'Cu': ['Cu', 'cuivre'], 'Fe': ['Fe', 'cation'], 'S': ['S', 'soufre']}, at, tr, o, a, b, c, 'quad'))
at, tr, o, a, b, c = depuis_jmol('af', {'Ca': 'A', 'Fe': 'B'}, 'cub')                     # A et B sont notés Ca et Fe dans les fichiers
F.append(fiche('ex3d', 'Exercice 3 · figure (d)', CH1, {'A': ['A', 'carbone'], 'B': ['B', 'anion']}, at, tr, o, a, b, c, 'cub'))
at, tr, o, a, b, c = depuis_jmol('caf2', {'Ca': 'A', 'Fe': 'B'}, 'cub')
F.append(fiche('ex3e', 'Exercice 3 · figure (e)', CH1, {'A': ['A', 'carbone'], 'B': ['B', 'anion']}, at, tr, o, a, b, c, 'cub'))

# --- Exercice 3, hexagonal compact : maille simple (construite ici) et maille multiple (fichier)
at2, tr2, _, _, _, _ = depuis_jmol('hcpfull', {'C': 'M'}, 'hex', 'maille')
ah = 3.0; ch = max(p[2] for _, p, _ in at2); a = np.array([ah, 0, 0]); b = np.array([-ah / 2, ah * S3 / 2, 0]); c = np.array([0, 0, ch]); o = np.zeros(3)
for t in tr2:                                                                 # les rayons du prisme (du centre vers les sommets) en trait fin
    if abs(t[0][2] - t[1][2]) < 1e-3 and min(np.linalg.norm(t[0][:2]), np.linalg.norm(t[1][:2])) < 1e-3: t[2] = 'fin'
r_hc = at2[0][2]
dedans = 2 / 3 * a + 1 / 3 * b + c / 2                                        # même position que dans la maille multiple
at1 = [['M', u * a + v * b + w * c, r_hc] for u in (0, 1) for v in (0, 1) for w in (0, 1)] + [['M', dedans, r_hc]]
tr1 = boite(o, a, b, c) + [[dedans - c / 2, dedans + c / 2, 'fin']]
F.append(fiche('ex3hc1', 'Exercice 3 · maille simple', CH1, {'M': ['atome', 'metal']}, at1, tr1, o, a, b, c, 'hex'))
F.append(fiche('ex3hc2', 'Exercice 3 · maille multiple', CH1, {'M': ['atome', 'metal']}, at2, tr2, o, a, b, c, 'hex'))

# --- Exercice 4 : cfc et maille M1 sur les premiers voisins
at, tr, o, a, b, c = depuis_jmol('cfcrhombo', {'C': 'N'}, 'cub', 'maille2')
F.append(fiche('ex4', 'Exercice 4', CH1, {'N': ['nœud', 'metal']}, at, tr, o, a, b, c, 'cub'))

# --- Exercice 9 : la maille de la figure, O aux sommets et centres de faces, Mg aux milieux d'arêtes et au centre
o = np.zeros(3); a, b, c = np.eye(3); at = []
for i in range(3):
    for j in range(3):
        for k in range(3):
            at.append(['O' if (i + j + k) % 2 == 0 else 'Mg', np.array([i, j, k]) / 2, .125 if (i + j + k) % 2 == 0 else .07])
F.append(fiche('ex9', 'Exercice 9', CH3, {'O': ['O²⁻', 'anion'], 'Mg': ['Mg²⁺', 'cation']}, at, boite(o, a, b, c), o, a, b, c, 'cub'))

# --- Exercice 13 : graphite. La maille seule, avec les 15 atomes de l'énoncé ; les feuillets étendus sont une variante (bouton)
ag, cg = 2.46, 6.69; a = np.array([ag, 0, 0]); b = np.array([-ag / 2, ag * S3 / 2, 0]); c = np.array([0, 0, cg]); o = np.zeros(3)
# maille tournée de 120° autour de c (symétrie du graphite : même cristal) pour que, dans la vue du dessin, x vienne vers soi un peu à gauche
R120 = np.array([[-.5, -S3 / 2, 0], [S3 / 2, -.5, 0], [0, 0, 1]]); a, b = R120 @ a, R120 @ b
def dans_hexagone(p, k):
    s = S3 / 2
    return all(abs(p[0] * n[0] + p[1] * n[1]) <= s * k * ag + 1e-6 for n in ([s, -.5], [s, .5], [0, -1]))
COUCHES = ((0, [(0, 0), (2 / 3, 1 / 3)]), (.5, [(0, 0), (1 / 3, 2 / 3)]), (1, [(0, 0), (2 / 3, 1 / 3)]))
def graphite(garde):
    at = []
    for z, motif in COUCHES:
        for (u, v) in motif:
            for i in range(-3, 4):
                for j in range(-3, 4):
                    if garde(u + i, v + j): at.append(['C', (u + i) * a + (v + j) * b + z * c, .2])
    tr = boite(o, a, b, c)
    for i, (_, p, _) in enumerate(at):
        for _, q, _ in at[i + 1:]:
            if abs(p[2] - q[2]) < 1e-6 and abs(np.linalg.norm(p - q) - ag / S3) < 1e-3: tr.append([p, q, 'liaison'])
    return at, tr
at, tr = graphite(lambda u, v: -1e-6 <= u <= 1 + 1e-6 and -1e-6 <= v <= 1 + 1e-6)
atE, trE = graphite(lambda u, v: dans_hexagone(u * a + v * b, 1.34))
assert len(at) == 15
F.append(fiche('ex13', 'Exercice 13', CH4, {'C': ['C', 'carbone']}, at, tr, o, a, b, c, 'hex', variante=('Feuillets étendus', atE, trE)))

# --- Exercice 14 : glace I ; le fichier ne contient pas les liaisons, on relie chaque H à ses deux O voisins
at, tr, o, a, b, c = depuis_jmol('glacewurtzite', {'O': 'O', 'H': 'H'}, 'hex')
for sp, p, _ in at:
    if sp != 'H': continue
    for q in sorted([q for s2, q, _ in at if s2 == 'O'], key=lambda q: np.linalg.norm(q - p))[:2]: tr.append([p, q, 'liaison'])
F.append(fiche('ex14', 'Exercice 14', CH4, {'O': ['O', 'anion'], 'H': ['H', 'hydrogene']}, at, tr, o, a, b, c, 'hex'))

# repère du site conforme à la convention des dessins d'Olivier (x vers soi, y vers la droite, z en haut) : pour les mailles
# dessinées avec une arête horizontale vers la droite, on renomme les axes (rotation de 90° autour de z, la maille reste en place) ;
# l'image ne change pas, seuls les noms des axes (et les coordonnées) changent. tools/pdf3d/build_td.py (RENOMME) sait revenir à l'ancien repère.
RZ = np.array([[0, -1, 0], [1, 0, 0], [0, 0, 1.]])                       # 90° autour de z
RY2 = np.diag([-1, 1, -1.]); RZ2 = np.diag([-1, -1, 1.])                    # 180° autour de y, autour de z
RENOMME = {'ex3b': RZ, 'ex3d': RZ, 'ex3e': RZ, 'ex9': RZ,
           'ex3c': RY2 @ RZ}       # (c) : la 3D est retournée pour coller au dessin ; on renomme aussi pour garder z en haut
for f in F:
    if f['id'] not in RENOMME: continue
    G = RENOMME[f['id']]; ax = f['axes']; o = np.array(ax[0][:3]); C = o + sum(np.array(e[3:]) for e in ax) / 2   # rotation autour du centre de la maille
    P = lambda p: [round(float(x), 4) for x in C + G @ (np.array(p, float) - C)]
    D = lambda d: [round(float(x), 4) for x in G @ np.array(d, float)]
    f['atomes'] = [[a[0]] + P(a[1:4]) for a in f['atomes']]
    f['traits'] = [P(t[0:3]) + P(t[3:6]) + [t[6]] for t in f['traits']]
    if 'variante' in f:
        v = f['variante']; v['atomes'] = [[a[0]] + P(a[1:4]) for a in v['atomes']]; v['traits'] = [P(t[0:3]) + P(t[3:6]) + [t[6]] for t in v['traits']]
    # mêmes vecteurs de base (au signe et à l'ordre près, la maille ne bouge pas) : on garde les axes le long des arêtes, à partir du coin d'origine
    f['axes'] = ax
    f['libre'] = [D(f['libre'][0]), D(f['libre'][1])]; f['vues'] = [[n, D(d), D(u)] for n, d, u in f['vues']]

# vue 3D de départ = orientation du dessin du TD (calculée par tools/pdf3d/fit_vues.py, comme pour le PDF 3D) ;
# le haut de l'écran est l'axe du cristal vertical sur le dessin (convention des dessins : x vers soi, y à droite, z en haut).
_VD = json.load(open(os.path.join(ROOT, 'tools', 'pdf3d', 'vues_dessin.json')))
for f in F:
    if f['id'] not in _VD: continue
    n, up = np.array(_VD[f['id']]['n'], float), np.array(_VD[f['id']]['up'], float)
    k = int(np.argmax(abs(up))); e = np.zeros(3); e[k] = np.sign(up[k])
    f['libre'] = [[round(float(x), 4) for x in n / np.linalg.norm(n)], [round(float(x), 4) for x in e]]

open(os.path.join(ROOT, 'figures.js'), 'w', encoding='utf8').write(
    '/* Fichier produit par tools/build_figures.py : ne pas modifier à la main. Longueurs en unités du paramètre a. */\n'
    'window.TD3D_FIGURES=' + json.dumps(F, ensure_ascii=False, separators=(',', ':')) + ';\n')
for f in F:
    import collections
    print(f['id'].ljust(8), f['titre'].ljust(30), dict(collections.Counter(x[0] for x in f['atomes'])), '| traits', dict(collections.Counter(t[6] for t in f['traits'])),
          '| rayons', {k: v['r'] for k, v in f['especes'].items()})
