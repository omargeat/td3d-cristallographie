#!/usr/bin/env python3
"""Fabrique les modèles 3D pour la réalité augmentée du téléphone, à partir des figures de figures.js.

  ar/<id>.glb   pour Android (WebXR dans Chrome, lib/ar-android.js)
  ar/<id>.usdz  pour iPhone et iPad (AR Quick Look)

Le modèle reprend le dessin du site : mêmes atomes et mêmes rayons, mêmes traits (arêtes de maille, liaisons…),
la vue 3D de départ de la figure (« libre ») tournée vers le téléphone. La variante éventuelle (feuillets étendus) n'est pas reprise.
L'arête a mesure ARETE mètres, la plus grande dimension au plus HAUTEUR_MAX ; le modèle repose sur le sol (y = 0).
Les fichiers ne portent que le numéro de la figure : rien ne révèle le nom de la structure.

Usage : python3 tools/build-ar.py ex3a [ex4 ...]    (sans argument : toutes les figures)
Il faut node (pour lire figures.js), numpy et usd-core (pip install usd-core).
"""
import json, math, os, struct, subprocess, sys
import numpy as np

ARETE = 0.20          # longueur du paramètre a dans le modèle, en mètres
HAUTEUR_MAX = 0.30    # plus grande dimension du modèle, en mètres
ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(ICI)
SORTIE = os.path.join(RACINE, 'ar')

# couleurs du thème clair de td3d.css
TEINTES = {'anion': '#2f9a4d', 'cation': '#7d4fd0', 'metal': '#4f7fb8', 'carbone': '#4d5661',
           'cuivre': '#c0703a', 'soufre': '#d2a81e', 'hydrogene': '#b9c3ce'}
# traits : couleur et rayon (en unités de a), comme les épaisseurs du dessin du site
TRAITS = {'maille': ('#33414f', .006), 'fin': ('#7a8692', .0035), 'liaison': ('#9aa6b3', .017), 'maille2': ('#e0862a', .011)}


def figures():
    js = ("const vm=require('vm'),fs=require('fs');const c={window:{}};vm.createContext(c);"
          "vm.runInContext(fs.readFileSync(process.argv[1],'utf8'),c);"
          "console.log(JSON.stringify(c.window.TD3D_FIGURES));")
    out = subprocess.run(['node', '-e', js, os.path.join(RACINE, 'figures.js')], capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


def rgb(hx):
    hx = hx.lstrip('#')
    return [int(hx[i:i + 2], 16) / 255 for i in (0, 2, 4)]


def lineaire(c):  # sRGB -> linéaire, pour les couleurs de matériau glTF
    return [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c]


# ---------- maillages ----------
def sphere(c, r, n=16):
    V, N, F = [], [], []
    for i in range(n + 1):
        t = math.pi * i / n
        for j in range(2 * n + 1):
            p = 2 * math.pi * j / (2 * n)
            d = [math.sin(t) * math.cos(p), math.cos(t), math.sin(t) * math.sin(p)]
            N.append(d); V.append([c[k] + r * d[k] for k in range(3)])
    w = 2 * n + 1
    for i in range(n):
        for j in range(2 * n):
            a, b = i * w + j, (i + 1) * w + j
            F += [[a, a + 1, b], [a + 1, b + 1, b]]
    return np.array(V), np.array(N), np.array(F)


def cylindre(A, B, r, n=16):
    A, B = np.asarray(A, float), np.asarray(B, float)
    d = B - A; L = np.linalg.norm(d); d /= L
    u = np.cross(d, [0, 1, 0] if abs(d[1]) < .9 else [1, 0, 0]); u /= np.linalg.norm(u); w = np.cross(d, u)
    V, N, F = [], [], []
    for j in range(n + 1):
        p = 2 * math.pi * j / n
        k = u * math.cos(p) + w * math.sin(p)
        V += [A + r * k, B + r * k]; N += [k, k]
    for j in range(n):
        a = 2 * j
        F += [[a, a + 2, a + 1], [a + 1, a + 2, a + 3]]
    return np.array(V), np.array(N), np.array(F)


def fusion(morceaux):
    V, N, F, o = [], [], [], 0
    for v, n, f in morceaux:
        V.append(v); N.append(n); F.append(f + o); o += len(v)
    return np.vstack(V), np.vstack(N), np.vstack(F)


def scene(S):
    """Liste de (nom, couleur, V, N, F) en mètres, axe y vers le haut, figure posée sur le sol."""
    atomes = [(a[0], np.array(a[1:4], float)) for a in S['atomes']]
    lo = np.min([p for _, p in atomes] + [np.array(t[0:3]) for t in S['traits']] + [np.array(t[3:6]) for t in S['traits']], axis=0)
    hi = np.max([p for _, p in atomes] + [np.array(t[0:3]) for t in S['traits']] + [np.array(t[3:6]) for t in S['traits']], axis=0)
    centre = (lo + hi) / 2
    # orientation de départ : la vue 3D du site (S['libre'] = [direction d'observation, haut]), ramenée à l'horizontale,
    # devient l'avant du modèle (+Z), qui fait face au téléphone
    n = S['libre'][0]
    th = -math.pi / 2 - math.atan2(n[1], n[0]); c, s_ = math.cos(th), math.sin(th)
    def pos(p):
        p = np.asarray(p, float) - centre
        x, y = c * p[0] - s_ * p[1], s_ * p[0] + c * p[1]
        return np.array([x, p[2], -y]) * ARETE
    objets = []
    for sp, e in S['especes'].items():
        m = [sphere(pos(p), e['r'] * ARETE) for s, p in atomes if s == sp]
        if m:
            objets.append(('atomes_' + sp, rgb(TEINTES[e['teinte']]), *fusion(m)))
    for k, (coul, r) in TRAITS.items():
        m = [cylindre(pos(t[0:3]), pos(t[3:6]), r * ARETE, 8 if r < .01 else 16) for t in S['traits'] if t[6] == k and np.linalg.norm(np.subtract(t[0:3], t[3:6])) > 1e-6]
        if m:
            objets.append(('traits_' + k, rgb(coul), *fusion(m)))
    inconnus = {t[6] for t in S['traits']} - set(TRAITS)
    if inconnus: sys.exit('Type de trait inconnu : ' + ', '.join(inconnus))
    tout = np.vstack([o[2] for o in objets]); k = min(1, HAUTEUR_MAX / (tout.max(axis=0) - tout.min(axis=0)).max())
    bas = tout[:, 1].min() * k
    return [(nom, coul, V * k - [0, bas, 0], N, F) for nom, coul, V, N, F in objets]


# ---------- GLB (Android) ----------
def ecrire_glb(objets, chemin, titre):
    bin_, vues, acc, maillages, noeuds, mats = bytearray(), [], [], [], [], []
    def ajout(tab, cible, type_, comp):
        nonlocal bin_
        while len(bin_) % 4: bin_.append(0)
        data = tab.tobytes()
        vues.append({'buffer': 0, 'byteOffset': len(bin_), 'byteLength': len(data), 'target': cible})
        bin_ += data
        a = {'bufferView': len(vues) - 1, 'componentType': comp, 'count': len(tab) if type_ != 'SCALAR' else tab.size, 'type': type_}
        if type_ == 'VEC3' and cible == 34962:
            a['min'] = tab.min(axis=0).tolist(); a['max'] = tab.max(axis=0).tolist()
        acc.append(a); return len(acc) - 1
    for nom, coul, V, N, F in objets:
        p = ajout(V.astype(np.float32), 34962, 'VEC3', 5126)
        n = ajout(N.astype(np.float32), 34962, 'VEC3', 5126)
        i = ajout(F.astype(np.uint32).ravel(), 34963, 'SCALAR', 5125)
        mats.append({'name': nom, 'pbrMetallicRoughness': {'baseColorFactor': lineaire(coul) + [1], 'metallicFactor': 0, 'roughnessFactor': .45}})
        maillages.append({'name': nom, 'primitives': [{'attributes': {'POSITION': p, 'NORMAL': n}, 'indices': i, 'material': len(mats) - 1}]})
        noeuds.append({'name': nom, 'mesh': len(maillages) - 1})
    while len(bin_) % 4: bin_.append(0)
    gltf = {'asset': {'version': '2.0', 'generator': 'Poly3D build-ar.py', 'extras': {'title': titre}},
            'scene': 0, 'scenes': [{'nodes': list(range(len(noeuds)))}], 'nodes': noeuds, 'meshes': maillages,
            'materials': mats, 'accessors': acc, 'bufferViews': vues, 'buffers': [{'byteLength': len(bin_)}]}
    js = json.dumps(gltf, separators=(',', ':')).encode()
    js += b' ' * ((4 - len(js) % 4) % 4)
    with open(chemin, 'wb') as f:
        f.write(struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(bin_)))
        f.write(struct.pack('<II', len(js), 0x4E4F534A)); f.write(js)
        f.write(struct.pack('<II', len(bin_), 0x004E4942)); f.write(bin_)


# ---------- USDZ (iPhone, iPad) ----------
def ecrire_usdz(objets, chemin):
    from pxr import Usd, UsdGeom, UsdShade, Sdf, Gf, Vt, UsdUtils
    tmp = chemin[:-5] + '.usdc'
    st = Usd.Stage.CreateNew(tmp)
    UsdGeom.SetStageUpAxis(st, UsdGeom.Tokens.y); UsdGeom.SetStageMetersPerUnit(st, 1)
    racine = UsdGeom.Xform.Define(st, '/Maille'); st.SetDefaultPrim(racine.GetPrim())
    for nom, coul, V, N, F in objets:
        mat = UsdShade.Material.Define(st, '/Maille/Materiaux/' + nom)
        sh = UsdShade.Shader.Define(st, '/Maille/Materiaux/' + nom + '/Surface')
        sh.CreateIdAttr('UsdPreviewSurface')
        sh.CreateInput('diffuseColor', Sdf.ValueTypeNames.Color3f).Set(Gf.Vec3f(*coul))
        sh.CreateInput('roughness', Sdf.ValueTypeNames.Float).Set(.45)
        sh.CreateInput('metallic', Sdf.ValueTypeNames.Float).Set(0.)
        mat.CreateSurfaceOutput().ConnectToSource(sh.ConnectableAPI(), 'surface')
        m = UsdGeom.Mesh.Define(st, '/Maille/' + nom)
        m.CreatePointsAttr(Vt.Vec3fArray.FromNumpy(V.astype(np.float32)))
        m.CreateNormalsAttr(Vt.Vec3fArray.FromNumpy(N.astype(np.float32))); m.SetNormalsInterpolation(UsdGeom.Tokens.vertex)
        m.CreateFaceVertexCountsAttr(Vt.IntArray([3] * len(F)))
        m.CreateFaceVertexIndicesAttr(Vt.IntArray(F.astype(np.int32).ravel().tolist()))
        m.CreateSubdivisionSchemeAttr(UsdGeom.Tokens.none)
        m.CreateExtentAttr([Gf.Vec3f(*V.min(axis=0).tolist()), Gf.Vec3f(*V.max(axis=0).tolist())])
        UsdShade.MaterialBindingAPI.Apply(m.GetPrim()).Bind(mat)
    st.GetRootLayer().Save()
    if os.path.exists(chemin): os.remove(chemin)
    ok = UsdUtils.CreateNewARKitUsdzPackage(Sdf.AssetPath(tmp), chemin)
    os.remove(tmp)
    if not ok: raise RuntimeError('échec de la création de ' + chemin)


def main():
    F_all = figures()
    ids = sys.argv[1:] or [f['id'] for f in F_all]
    os.makedirs(SORTIE, exist_ok=True)
    for id_ in ids:
        S = next((f for f in F_all if f['id'] == id_), None)
        if not S: sys.exit('Figure inconnue : ' + id_)
        objets = scene(S)
        ecrire_glb(objets, os.path.join(SORTIE, id_ + '.glb'), S['titre'])
        ecrire_usdz(objets, os.path.join(SORTIE, id_ + '.usdz'))
        taille = sum(os.path.getsize(os.path.join(SORTIE, id_ + x)) for x in ('.glb', '.usdz'))
        print(f"{id_} : {sum(len(o[4]) for o in objets)} triangles, {taille // 1024} ko au total")


if __name__ == '__main__':
    main()
