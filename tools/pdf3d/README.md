# PDF 3D du fascicule de TD : mode d'emploi

Ces outils refont les 11 figures 3D du fascicule (`pdf/Enonces_TD3D.pdf`), celles qu'on active d'un clic
dans Acrobat Reader sur ordinateur, à partir des **mêmes modèles que le site** (`figures.js`).

Ce qui est fait, pour chaque figure 3D du PDF d'origine :

- le modèle 3D (U3D) est refait à partir de `figures.js` : mêmes atomes, rayons, couleurs et traits que le site ;
- la vue de départ est l'orientation du dessin du fascicule (convention des dessins : x vers soi, y vers la droite,
  z en haut), avec l'axe vertical du dessin exactement vertical : sinon l'outil Toupie d'Acrobat fait « sauter » la vue
  au premier geste ;
- l'outil par défaut est la **Toupie** ;
- les figures sont **redessinées au trait** (vectoriel) et posées dans la page, sous les zones 3D, à l'identique des images
  d'origine (JPEG, souvent issus de scans, flous dans l'aperçu du Mac) ; la zone 3D a une image transparente avant le clic.
  Le scanner du site a été refait sur ces nouvelles pages (`tools/build-reco.js`) ;
- les noms des objets 3D (visibles dans l'arborescence d'Acrobat) ne donnent que les étiquettes de l'énoncé (Ti, O, A, B…) ;
- le symbole 3D de chaque figure est un lien vers sa page du site, pour qui n'a pas Acrobat
  (page 2 : un lien vers les figures (a) à (e), un vers le hc).

## Fichiers

- `build_td.py` : le programme principal. Tables à modifier si la mise en page change :
  - `PLAN` : chaque zone 3D du PDF (page, coin bas gauche du cadre en points) → figure du site (`ex3a`…) ;
  - `LIENS` : position des symboles 3D sur les pages → page du site.
- `vues_dessin.json` : la vue de départ de chaque figure (direction d'observation `n`, haut de l'écran `up`).
  Le site s'en sert aussi (`tools/build_figures.py`), pour que la 3D en ligne démarre comme le dessin.
- `fit_vues.py`, `score.py` : calcul de ces vues à partir des dessins (sommets de la maille repérés sur le dessin,
  vérification de la position des atomes de chaque espèce). `apercu3.py` dessine un aperçu des vues à côté des dessins.
- `idtf.py`, `swap.py`, `icone_3d.png` : communs avec le cours (écriture IDTF, création des annotations 3D).
- `vecto/vec_<id>.pdf` : les 11 figures redessinées (une page de la taille exacte du cadre 3D), posées par `build_td.py`.
- `figures_td/` : leur fabrication. `tdfigs.py` décrit chaque figure (atomes, traits, étiquettes) à partir de l'image
  d'origine `ref_<id>.png` (cadre 3D recadré à 3 fois la taille) : centres des atomes détectés ou modèle du site projeté
  puis recalé dessus, traits recalés sur ceux de l'original. `python3 tdfigs.py [id…]` refait `vec_<id>.pdf` (à copier
  dans `vecto/`) et une image de contrôle `cmp_<id>.png` : original, redessin, superposition (rouge : original seul).
  `geo.py`, `vecto.py` : outils communs ; `fonts/` : Bookman (étiquettes de l'exercice 3) en TrueType pour l'incorporation.

## Installer une fois

1. Python 3 avec `pip install numpy pypdf pymupdf opencv-python matplotlib scikit-image`, et node (pour lire `figures.js`).
   Pour refaire les dessins : les polices Liberation (Serif, Sans) et DejaVu, déjà présentes sur la plupart des Linux.
2. Le convertisseur IDTF → U3D, à compiler à partir de <https://github.com/ningfei/u3d> :
   ```sh
   git clone https://github.com/ningfei/u3d && cd u3d && mkdir build && cd build
   cmake .. -DCMAKE_INSTALL_PREFIX=$HOME/u3d-inst -DCMAKE_CXX_FLAGS="-std=gnu++98 -w"   # Linux : installer libjpeg-dev avant
   make -j4 install
   ```
   Il exige la locale `en_US.UTF-8` (Linux : `locale-gen en_US.UTF-8`).

## Refaire le PDF

```sh
export IDTF_CONVERTER=$HOME/u3d-inst/bin/IDTFConverter U3D_LIBDIR=$HOME/u3d-inst/lib
mkdir -p /tmp/td3d && cd /tmp/td3d          # les modèles intermédiaires vont dans tools/pdf3d/u3d/
python3 <dépôt>/tools/pdf3d/build_td.py <PDF du fascicule d'origine> Enonces_TD3D.pdf
```

Le PDF d'origine est celui d'Olivier, avec ses figures 3D Acrobat : seules les annotations 3D sont refaites et les figures
redessinées posées sous elles, le reste du document n'est pas touché.

## Cas courants

- **Une figure change sur le site** (`figures.js`, via `tools/build_figures.py`) : relancer la commande ci-dessus.
- **Une page du fascicule bouge** (texte ajouté, figure déplacée) : mettre à jour `PLAN` et `LIENS` avec les nouvelles
  positions, puis relancer. Le scanner du site doit alors être refait (`tools/build-reco.js`, voir le README du dépôt),
  car il repère les figures par leur place sur la page.
- **Corriger un dessin** (trait, étiquette, atome) : modifier sa fonction dans `figures_td/tdfigs.py`, relancer
  `python3 tdfigs.py <id>`, contrôler `cmp_<id>.png`, copier `vec_<id>.pdf` dans `vecto/`, relancer `build_td.py`,
  puis refaire le scanner du site (`pdftoppm -r 72 -gray -png Enonces_TD3D.pdf pages/p` puis
  `node tools/build-reco.js pages`, et monter le numéro `?v=` des pages).
- **Une figure est redessinée par Olivier** : refaire sa vue avec `fit_vues.py` (repérer sur le dessin l'origine et les images de
  trois vecteurs de la maille), vérifier avec `apercu3.py`, puis relancer `tools/build_figures.py` (site) et `build_td.py` (PDF).
- **Vérifier** : ouvrir le PDF dans Acrobat Reader, cliquer chaque figure, la faire tourner (elle ne doit pas sauter),
  et cliquer chaque symbole 3D dans un autre lecteur (aperçu du Mac) : il doit ouvrir la bonne page du site.
