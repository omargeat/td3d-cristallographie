"""Figures du fascicule de TD redessinées au trait, à l'identique des originaux (ref_<id>.png, cadres 3D recadrés à 3x).
Positions des atomes : centres détectés sur l'original (ou modèle 3D du site projeté puis recalé dessus), le reste aligné sur eux.
Rien n'est ajouté ni retiré par rapport à l'énoncé : mêmes atomes, mêmes traits, mêmes étiquettes.
Usage : python3 tdfigs.py [id ...]  -> vec_<id>.pdf (une page de la taille exacte du cadre 3D), à copier dans ../vecto/ ;
cmp_<id>.png : original | redessin | superposition (rouge : original seul, bleu-vert : redessin seul)."""
import sys, os, numpy as np
from geo import Fig, TIRETS, POINTILLE, BOOK, cercles, ajuste, compare, recale, recale_seg, trace, trace2, releve, glouton, ICI

import itertools
sys.path.insert(0, os.path.dirname(ICI)); import fit_vues as FV   # tools/pdf3d

class Scene:
    """Projection 3D -> image recalée sur les atomes détectés de l'original ; points nommés par leurs coordonnées."""
    def __init__(self, fid, atomes, rmin, rmax, M=None, o=None, tol=10, p2=16):
        self.fid = fid
        if M is None: M, o, *_ = FV.ajuste(fid)
        self.det = cercles(fid, rmin, rmax, p2=p2)
        P = np.array([a for a in atomes], float); self.M, self.o, self.res = ajuste(P, M, o, self.det, tol=tol)
    def __call__(self, p): return np.asarray(p, float) @ self.M.T + self.o
    def colle(self, p, tol=5):
        q = self(p); d = np.linalg.norm(self.det[:, :2] - q, axis=1)
        return self.det[d.argmin(), :2] if len(d) and d.min() < tol else q
    def traits(self, F, aretes, lw, ls='-', rayon=0, recal=True):
        cle = lambda p: tuple(np.round(p, 4)); P = {}
        for a, b in aretes: P[cle(a)] = self.colle(a); P[cle(b)] = self.colle(b)
        E = [(cle(a), cle(b)) for a, b in aretes]
        for a, b in E:
            A, B = (recale_seg(self.fid, P[a], P[b], rayon, rayon, amp=recal if recal is not True else 6) if recal else (P[a], P[b]))
            F.trait(A, B, lw, ls)
        return P

COINS = [np.array(c, float) for c in itertools.product((0, 1), repeat=3)]
def aretes_cube(L=(1, 1, 1)):
    L = np.array(L, float); return [(a * L, b * L) for a, b in itertools.combinations(COINS, 2) if np.abs(a - b).sum() == 1]

FIGS = {}
def fig(f): FIGS[f.__name__] = f; return f

# ---------------- exercice 3 (a) : rutile TiO2 ----------------
@fig
def ex3a():
    F = Fig('ex3a')
    P = {3: (30, 82), 6: (27, 291), 10: (298, 86), 11: (299, 293), 14: (129, 19), 7: (397, 19), 12: (123, 224), 4: (399, 226), 15: (209, 155),
         13: (173, 35), 2: (251, 65), 8: (107, 173), 1: (313, 140), 5: (169, 241), 9: (254, 268)}
    E = [(3, 10), (10, 11), (11, 6), (6, 3), (14, 7), (7, 4), (4, 12), (12, 14), (3, 14), (10, 7), (11, 4), (6, 12),
         (14, 13), (13, 15), (2, 10), (2, 15), (3, 8), (8, 15), (8, 6), (7, 1), (1, 15), (1, 4), (12, 5), (5, 15), (15, 9), (9, 11)]
    for a, b in E: F.trait(*recale_seg('ex3a', P[a], P[b], 13, 13), 3.2)
    for k in (3, 6, 10, 11, 14, 7, 12, 4, 15): F.atome(P[k], 12.8, 'bandes', 3)
    for k in (13, 2, 8, 1, 5, 9): F.atome(P[k], 12.5, 'points', 3)
    F.etiq((34, 66), 'Ti', 12.5); F.etiq((76, 195), 'O', 12.5); F.txt((392, 294), '(a)', 12.5)
    return F

# ---------------- exercice 3 (b) : KNbO3 pérovskite ----------------
@fig
def ex3b():
    F = Fig('ex3b')
    Nb = COINS; O = [c for c in itertools.product((0, .5, 1), repeat=3) if sorted(c).count(.5) == 1]; K = [(.5, .5, .5)]
    S = Scene('ex3b', list(Nb) + O + K, 7, 16)
    S.traits(F, aretes_cube(), 3.2, rayon=10)
    S.traits(F, [((0, 0, 1), (1, 1, 0)), ((0, 1, 1), (1, 0, 0))], 3.0, TIRETS, rayon=10)
    for p in Nb: F.atome(S.colle(p), 10.5, 'croix', 3)
    for p in O: F.atome(S.colle(p), 11.5, 'points', 3)
    F.atome(S.colle(K[0]), 11, 'blanc', 3)
    F.etiq((30, 191), 'O', 12.5); F.etiq((219, 187), 'K', 12.5); F.etiq((139, 263), 'Nb', 12.5); F.txt((356, 320), '(b)', 12.5)
    return F

from base import F as SITE
def site(fid, esp=None): return [np.array(a[1:4], float) for a in SITE[fid]['atomes'] if esp is None or a[0] == esp]
def liaisons(fid, k='liaison'): return [(np.array(t[0:3], float), np.array(t[3:6], float)) for t in SITE[fid]['traits'] if t[6] == k]

# ---------------- exercice 3 (c) : chalcopyrite CuFeS2 ----------------
@fig
def ex3c():
    F = Fig('ex3c'); det = cercles('ex3c', 7, 15, p2=16)
    Cu = [2, 3, 4, 7, 8, 11, 18, 20, 23, 24, 27, 28, 33]; Fe = [0, 10, 12, 14, 16, 19, 22, 26, 29, 30]; Su = [5, 9, 13, 15, 17, 21, 25, 31]
    ids = Cu + Fe + Su; P = {i: det[i, :2] for i in ids}; R = {i: (11 if i in Cu else 10 if i in Fe else 9.5) for i in ids}
    maille = [(28, 27), (8, 18), (28, 8), (27, 18), (20, 24), (3, 11), (20, 3), (24, 11), (8, 20), (18, 24), (28, 3), (27, 11)]
    for a, b in maille: F.trait(*recale_seg('ex3c', P[a], P[b], R[a], R[b]), 3.2)
    L = trace('ex3c', [P[i] for i in ids], [R[i] for i in ids], 30, 140, .75, exclus={(ids.index(24), ids.index(31))})
    L = [(ids[i], ids[j]) for i, j in L if {ids[i], ids[j]} not in [set(m) for m in maille] and (ids[i] in Su or ids[j] in Su)]
    for a, b in L: F.trait(*recale_seg('ex3c', P[a], P[b], R[a], R[b]), 3.0)
    for a, b in [(16, 30), (30, 26), (26, 29), (29, 16)]: F.trait(*recale_seg('ex3c', P[a], P[b], R[a], R[b], amp=3), 3.0, TIRETS)
    for i in Cu: F.atome(P[i], 11, 'noir', 3)
    for i in Fe: F.atome(P[i], 10, 'gris', 3)
    for i in Su: F.atome(P[i], 9.5, 'ombre', 3)
    F.etiq((225, 45), 'Fe', 12.5); F.etiq((300, 72), 'Cu', 12.5); F.etiq((150, 105), 'S', 12.5); F.txt((163, 605), '(c)', 12.5)
    print(' liaisons', len(L), L)
    return F

def grille_mi():
    """Segments d'une demi-arête entre les points {0, 1/2, 1}^3 qui ne sont pas sur les arêtes de la maille."""
    G = [np.array(p, float) for p in itertools.product((0, .5, 1), repeat=3)]; out = []
    for a, b in itertools.combinations(G, 2):
        d = b - a
        if np.count_nonzero(d) == 1 and abs(d).sum() == .5:
            autres = [a[i] for i in range(3) if d[i] == 0]
            if not all(v in (0, 1) for v in autres): out.append((a, b))
    return out

# ---------------- exercice 3 (d) et (e) : A en sites tétraédriques d'un réseau cfc ----------------
GRILLE = [np.array(p, float) for p in itertools.product((0, .5, 1), repeat=3)]
TETRA = [np.array(p, float) for p in itertools.product((.25, .75), repeat=3)]
def cubique(fid, noeuds, rayons, styles, rmin, rmax, lw=(3.2, 2.6), textes=(), exclus=()):
    """Atomes aux nœuds (projection recalée), traits pleins et tiretés relevés sur l'original entre nœuds."""
    import vecto
    F = Fig(fid); S = Scene(fid, [p for p, r in zip(noeuds, rayons) if r], rmin, rmax)
    P = [S.colle(p) if r else S(p) for p, r in zip(noeuds, rayons)]
    M = vecto.masques(F.ax.figure and __import__('geo').ref(fid).shape, [(p[0], p[1], r) for p, r in zip(P, rayons) if r], textes)
    T = glouton(fid, P, rayons, M)
    for a, b, ls, i, j in T:
        if (i, j) in exclus: continue
        F.trait(a, b, lw[0] if ls == '-' else lw[1], '-' if ls == '-' else TIRETS)
    for p, r, st in zip(P, rayons, styles):
        if r: F.atome(p, r, st, 3)
    return F, T, P

def nom(t): return np.array([int(c) / 4 for c in t], float)
def liste(txt):
    """'000-400 002--402 ...' -> [(p, q, '-' ou '--')]"""
    out = []
    for m in txt.split():
        s = '--' if '--' in m else '-'; a, b = m.split(s); out.append((nom(a), nom(b), s))
    return out

def manuel(fid, atomes, lignes, rmin, rmax, lw=(3.2, 2.6), amp=4):
    """Atomes (p, r, style) et traits relevés à la main sur l'original (nœuds nommés en quarts de maille), recalés sur ses traits."""
    F = Fig(fid); S = Scene(fid, [p for p, r, s in atomes], rmin, rmax)
    R = {tuple(p): r for p, r, s in atomes}; pos = lambda p: S.colle(p) if tuple(p) in R else S(p)
    for p, q, s in lignes:
        a, b = recale_seg(fid, pos(p), pos(q), R.get(tuple(p), 0), R.get(tuple(q), 0), amp=amp)
        F.trait(a, b, lw[0] if s == '-' else lw[1], '-' if s == '-' else TIRETS)
    for p, r, st in atomes: F.atome(pos(p), r, st, 3)
    return F

ARETES = '000-400 004-404 044-444 040-440 000-004 400-404 440-444 040-044 000-040 400-440 004-044 404-444'
MILIEUX = '002--402 200--204 024--424 204--244 020--420 200--240 002--042 020--024 402--442 420--424 042--442 240--244 022--422 202--242 220--224'

@fig
def ex3d():
    A = ['111', '133', '313', '331']
    at = [(p, 10, 'points') for p in GRILLE] + [(nom(a), 11, 'noir') for a in A]
    L = liste(ARETES + ' ' + MILIEUX + ' 111-002 111-022 111-202 111-020 111-200 111-220 133--044 133--224 133--042 133--222 '
              '313-224 313-404 313-222 313-402 331--242 331--422 331--420 331--240')
    F = manuel('ex3d', at, L, 7, 15)
    F.etiq((110, 270), 'A', 12.5); F.etiq((225, 325), 'B', 12.5); F.txt((405, 352), '(d)', 12.5)
    return F

@fig
def ex3e():
    A = [p for p in GRILLE if sorted(p).count(.5) in (0, 2)]
    at = [(p, 12, 'noir') for p in A] + [(p, 10.5, 'points') for p in TETRA]
    L = liste(ARETES + ' ' + MILIEUX + ' 000-222 222--444 004-331 331--440 404-131 131--040 222-400 044--222 '
              '022-200 024-202 224-402 220-402 ' + EX3E_TIRETS)
    F = manuel('ex3e', at, L, 7, 16)
    F.etiq((205, 50), 'A', 12.5); F.etiq((330, 104), 'B', 12.5); F.txt((410, 355), '(e)', 12.5)
    return F
EX3E_TIRETS = '422--113 022--240 022--311 042--224 042--131 042--133 224--133 202--311 220--331 240--422 242--424 242--333 313--333 131--311 444--333'

# ---------------- exercice 3 : maille hexagonale (h.c.) simple et prisme ----------------
@fig
def ex3hc1():
    F = Fig('ex3hc1'); det = cercles('ex3hc1', 9, 16)
    P = {k: det[i, :2] for k, i in dict(HGA=0, HDA=3, HGB=6, HDB=8, BGA=2, BDA=5, BGB=7, BDB=4, I=1).items()}
    for a, b in [('HGA', 'HDA'), ('HGA', 'HGB'), ('HGB', 'HDB'), ('HDA', 'HDB'), ('BGA', 'BDA'), ('BGA', 'BGB'), ('BGB', 'BDB'), ('BDA', 'BDB'),
                 ('HGA', 'BGA'), ('HDA', 'BDA'), ('HGB', 'BGB'), ('HDB', 'BDB')]:
        F.trait(*recale_seg('ex3hc1', P[a], P[b], 12, 12, amp=4), 9.5, cap='round')
    F.trait((82, 45), (82, 421), 2.4, POINTILLE, z=1)
    for k, p in P.items():
        if k == 'I': F.ellipse(p, 10.5, 13)
        else: F.atome(p, 12.5, 'noir', 1)
    return F

@fig
def ex3hc2():
    F = Fig('ex3hc2'); d = cercles('ex3hc2', 9, 16)[:, :2]
    # sommets des hexagones (0 : gauche, 1 : arrière gauche, 2 : arrière droit, 3 : droite, 4 : avant droit, 5 : avant gauche) et centres
    B = {0: d[5], 1: d[3], 2: d[6], 3: d[13], 4: d[12], 5: d[7]}
    H = {0: d[8], 1: d[10], 2: d[9], 3: d[4]}
    H[5] = H[0] + (B[5] - B[0]); H[4] = H[3] + (B[4] - B[3]); Ch = d[11]
    v = np.mean([B[k] - H[k] for k in range(4)], 0); Cb = Ch + v
    fin, gros = 2.2, 9.5
    T = lambda p, q, lw, z=2: F.trait(*recale_seg('ex3hc2', p, q, 0, 0, amp=4), lw, z=z)
    for k in range(6):
        T(H[k], H[(k + 1) % 6], fin); T(B[k], B[(k + 1) % 6], fin); T(H[k], B[k], fin)
    for k in (0, 1, 2, 4): T(Ch, H[k], fin); T(Cb, B[k], fin)
    M = {k: (H[k] + B[k]) / 2 for k in range(6)}; Mc = (Ch + Cb) / 2
    for k in range(6): T(M[k], M[(k + 1) % 6], fin)
    for k in (1, 2, 4, 5): T(Mc, M[k], fin)
    T(M[0], M[3], fin)
    cell = [H[5], H[4], H[3], Ch]; cellb = [B[5], B[4], B[3], Cb]
    for k in range(4):
        T(cell[k], cell[(k + 1) % 4], gros, z=3); T(cellb[k], cellb[(k + 1) % 4], gros, z=3); T(cell[k], cellb[k], gros, z=3)
    for p in list(H.values()) + list(B.values()) + [Ch, Cb]: F.atome(p, 12.5, 'noir', 1)
    for i in (0, 1, 2): F.ellipse(d[i], 10.5, 12.5)
    return F

# ---------------- exercice 4 : maille rhomboédrique dans la maille cubique ----------------
from matplotlib.font_manager import FontProperties as _FP
SERIF_I = _FP(family='Liberation Serif', style='italic'); SANS = _FP(family='Liberation Sans')
@fig
def ex4():
    F = Fig('ex4'); S = Scene('ex4', site('ex4'), 8, 16)
    gris, fonce = '#8f8f8f', '#2b2b2b'
    O = S.colle((0, 0, 0))
    for a, b in liaisons('ex4', 'maille'): F.trait(*recale_seg('ex4', S.colle(a), S.colle(b), 14, 14, amp=3), 1.7, c=gris, z=1)
    for a, b in liaisons('ex4', 'maille2'):
        A, B = recale_seg('ex4', S.colle(a), S.colle(b), 14, 14, amp=3); k = {tuple(np.round(a, 2)), tuple(np.round(b, 2))}
        if k in ({(1, .5, .5), (1, 1, 1)}, {(1, .5, .5), (.5, .5, 0)}): F.trait(A, B, 1.7, c=gris, z=1)
        elif k in ({(0, .5, .5), (.5, 1, .5)}, {(0, .5, .5), (.5, .5, 1)}): F.trait(A, B, 1.6, POINTILLE, c='#444444', z=1.5)
        elif (0, .5, .5) in k: pass                                   # O -> b_R : flèche en pointillé ci-dessous
        else: F.trait(A, B, 2.3, c=fonce, z=1.5)
    # axes
    F.trait(O, (198, 20), 1.7, c=gris, z=1); F.trait(O, (632, 484), 1.7, c=gris, z=1); F.trait(O, (16, 575), 1.7, c=gris, z=1)
    # vecteurs de base
    for p in ((0, 0, 1), (1, 0, 0), (0, 1, 0), (.5, 0, .5), (.5, .5, 0)):
        q = S.colle(p); u = (q - O) / np.linalg.norm(q - O); F.fleche(O, q - u * 14, 3.3, ms=9)
    q = S.colle((0, .5, .5)); u = (q - O) / np.linalg.norm(q - O); F.ax.add_patch(__import__('matplotlib').patches.FancyArrowPatch(O, q - u * 14,
        arrowstyle='-|>', mutation_scale=8, lw=F.L(3), ls=(0, (1, .9)), color='black', shrinkA=0, shrinkB=0, zorder=4))
    for p, r in zip(site('ex4'), [0] * 14):
        q = S.colle(p); noir = np.allclose(p, np.round(p))
        F.atome(q, 13.5, 'noir' if noir else 'gris', 2)
    def vec(p, t, sub, size, fl):
        F.ax.text(p[0], p[1], t, fontproperties=SERIF_I, fontsize=size, ha='left', va='baseline', zorder=9)
        F.ax.text(p[0] + size * 1.5, p[1] + size * .3, sub, fontproperties=SERIF_I, fontsize=size * .62, ha='left', va='baseline', zorder=9)
        F.fleche(fl[0], fl[1], 1.3, ms=5)
    vec((128, 160), 'c', 'C', 15, ((130, 113), (173, 113))); vec((46, 505), 'a', 'C', 15, ((45, 460), (96, 460))); vec((551, 470), 'b', 'C', 15, ((555, 421), (600, 421)))
    vec((124, 328), 'c', 'R', 10.5, ((126, 293), (157, 293))); vec((334, 528), 'a', 'R', 10.5, ((337, 494), (368, 494))); vec((362, 376), 'b', 'R', 10.5, ((365, 343), (396, 343)))
    for p, t in (((222, 22), 'Z'), ((610, 520), 'Y'), ((45, 597), 'X'), ((165, 484), 'O')):   # X remonté de 8 px : le bas du cadre (4 pt) reste hors de la 3D
        F.ax.text(p[0], p[1], t, fontproperties=SANS, fontsize=7, ha='center', va='center', zorder=9)
    return F

# ---------------- exercice 9 : MgO ----------------
SERIF = _FP(family='Liberation Serif')
@fig
def ex9():
    F = Fig('ex9'); S = Scene('ex9', site('ex9'), 4, 20)
    for a, b in aretes_cube(): F.trait(*recale_seg('ex9', S.colle(a), S.colle(b), 15, 15, amp=3), 2.4, z=1)
    for p in site('ex9', 'O'): F.atome(S.colle(p), 15.5, 'blanc', 2.2)
    for p in site('ex9', 'Mg'): F.atome(S.colle(p), 7.5, 'noir', 1)
    F.atome((337, 101), 18.5, 'blanc', 2.2); F.atome((337, 147), 9, 'noir', 1)
    t = lambda p, s, size: F.ax.text(p[0], p[1], s, fontproperties=SERIF, fontsize=size, ha='left', va='baseline', zorder=9)
    t((361, 114), 'O', 10.5); t((387, 103), '2-', 7); t((364, 151), 'Mg', 10.5); t((408, 142), '2+', 7)
    F.fleche((254, 272), (315, 216), 2.4, ms=6, deux=True); t((295, 258), 'a', 10.5)
    return F

# ---------------- exercice 13 : graphite ----------------
@fig
def ex13():
    F = Fig('ex13'); d = cercles('ex13', 7, 14)[:39, :2]
    vert, bleu, brun, violet = '#55b04a', '#3a8ee0', '#a04400', '#5e2198'
    for a, b in [(4, 15), (26, 29), (18, 33), (6, 21), (12, 8)]:
        F.trait(*recale_seg('ex13', d[a], d[b], 10, 10, amp=3), 2.6, (0, (3.3, 2.0)), c=vert, z=1)
    L = trace('ex13', list(d), [9.5] * len(d), 25, 75, .7, encre=215) + [(17, 12), (30, 8)]
    for i, j in L: F.trait(*recale_seg('ex13', d[i], d[j], 10, 10, amp=3), 1.9, c=bleu, z=2)
    for p in d: F.sphere(p, 10.3, '#000018', '#1c1cf0', ec='black', lw=1)
    F.fleche((307, 77), (307, 213), 2.2, ms=6, c=brun, deux=True); F.fleche((301, 249), (352, 245), 2.2, ms=6, c=brun, deux=True)
    gras = _FP(family='DejaVu Sans', weight='bold')
    F.ax.text(366, 131, '335 pm', fontproperties=gras, fontsize=9, color=violet, ha='center', va='center', zorder=9)
    F.ax.text(372, 273, '142 pm', fontproperties=gras, fontsize=9, color=violet, ha='center', va='center', zorder=9)
    print(' liaisons', len(L))
    return F

# ---------------- exercice 14 : glace (H2O) ----------------
@fig
def ex14():
    F = Fig('ex14')
    # colonnes verticales alignées et face du haut = face du bas translatée (l'original scanné penche par endroits)
    xg, xd, xb, xa, xc, dy = 118, 358, 452, 211, 235, 314
    O = dict(hbg=(xa, 336 - dy), hbd=(xb, 334 - dy), hag=(xg, 394 - dy), hc=(xc, 96), had=(xd, 394 - dy), mc=(xc, 234), mb=(xa, 267), mg=(xg, 294),
             md=(xd, 300), ld=(xb, 243), bd=(xb, 334), bc=(xa, 336), bag=(xg, 394), bad=(xd, 394))
    H = dict(h1=(178, 92), h2=(221, 61), h3=(293, 87), h4=(xc, 161), h5=(177, 263), h6=(293, 264), h7=(xa, 304), h8=(xg, 339), h9=(xd, 338), lh=(xb, 291))
    P = {**O, **H}; R = {**{k: 18.5 for k in O}, **{k: 12 for k in H}}
    plein = [('hag', 'hbg'), ('hbg', 'hbd'), ('hbd', 'had'), ('hag', 'had'), ('hag', 'h1'), ('h1', 'hc'), ('hc', 'h3'), ('h3', 'had'), ('hbg', 'h2'), ('h2', 'hc'),
             ('hc', 'h4'), ('h4', 'mc'), ('mc', 'h5'), ('h5', 'mg'), ('mc', 'h6'), ('h6', 'md'), ('mb', 'h7'), ('h7', 'bc'),
             ('hag', 'mg'), ('mg', 'h8'), ('h8', 'bag'), ('had', 'md'), ('md', 'h9'), ('h9', 'bad'), ('hbd', 'ld'), ('ld', 'lh'), ('lh', 'bd'),
             ('bag', 'bad'), ('bad', 'bd'), ('bc', 'bd'), ('bc', 'bag'), ('bc', 'bad'), ('hbg', 'mb'), ('hbg', 'had')]
    for a, b in plein: F.trait(P[a], P[b], 2.4)
    LONGS = (0, (9.3, 9)); F.trait((333.5, 43), (333.5, 352), 2.4, LONGS, z=1); F.trait((233.5, 231), (233.5, 361), 2.4, LONGS, z=1)
    for k, p in O.items(): F.atome(p, 18.5, 'noir', 1)
    for k, p in H.items(): F.atome(p, 12, 'points', 2.4)
    F.fleche((67, 80), (67, 388), 2.4, ms=7, deux=True); F.fleche((122, 443), (358, 443), 2.4, ms=7, deux=True)
    t = lambda p, s: F.ax.text(p[0], p[1], s, fontproperties=_FP(family='Liberation Serif', weight='bold'), fontsize=10, ha='center', va='center', zorder=9)
    t((46, 233), 'c'); t((218, 420), 'a'); t((508, 245), 'O'); t((510, 290), 'H'); t((510, 333), 'O')
    return F

if __name__ == '__main__':
    for fid in sys.argv[1:] or FIGS:
        F = FIGS[fid](); F.sauve(f'vec_{fid}.pdf'); compare(fid, f'vec_{fid}.pdf', f'cmp_{fid}.png'); print(fid)
