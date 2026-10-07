# TD3D Cristallographie

Les figures 3D du TD de cristallochimie de L2 (Aix-Marseille Université), à manipuler dans le navigateur d'un téléphone,
d'une tablette ou d'un ordinateur, sans installation. Site jumeau de `poly3d-cristallochimie`, qui couvre le cours.

Site : https://omargeat.github.io/td3d-cristallographie/

## Mode exercice

Les pages ne donnent ni nom, ni formule, ni décompte d'atomes : seulement le numéro de l'exercice et les étiquettes
de l'énoncé (Ti et O, A et B…). La 3D aide à compter et à voir, sans donner la réponse.

## Organisation

- `figures.js` : la description des onze figures, produite par `tools/build_figures.py`. Ne pas modifier à la main.
- `sources/` : le résumé des exports Jmol d'origine (atomes, liaisons, arêtes de maille) pour huit figures.
  MgO, le graphite et la maille simple du hc sont construits directement dans `tools/build_figures.py`.
- `td3d.js` : la visionneuse (dessin, vues, gestes). Aucune bibliothèque externe.
- `td3d.css` : la mise en page.
- `index.html` : la page d'accueil. `<id>.html` : une page par figure.

## Scanner une figure du TD

- `scanner.html` et `scanner.js` : la page qui ouvre la caméra.
- `reco.js` : la reconnaissance de la page visée, puis de la figure la plus proche du centre de l'image.
- `reco-data.js` : les points de repère des pages 2, 3, 5, 7 et 8 du TD, produits par `tools/build-reco.js`.
  Les rectangles des figures y sont ceux des zones 3D du PDF. Si la mise en page du TD change, il faut les refaire.

## Numéro de version des fichiers

Les pages appellent leurs fichiers avec un numéro (`td3d.js?v=2`). Il faut l'augmenter partout à chaque modification,
sinon un téléphone peut garder une ancienne version en mémoire et afficher une page à moitié à jour.
