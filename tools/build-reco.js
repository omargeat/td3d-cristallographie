/* Prépare reco-data.js : les points de repère des pages du TD qui portent des figures, pour la reconnaissance par caméra.
   Usage : node tools/build-reco.js <dossier des pages en PNG, 72 points par pouce : p-01.png, p-02.png…>
   (pages obtenues avec : pdftoppm -r 72 -gray -png poly.pdf dossier/p)
   NREF règle le nombre de points de repère par page (1200 par défaut). */
const sharp=require(process.env.SHARP||'sharp'), fs=require('fs'), path=require('path'), R=require('../reco.js');
// Pages du TD qui portent des figures 3D, avec le rectangle de chaque figure en points (page A4 de 595 × 842, origine en haut à gauche).
// Ces rectangles sont ceux des zones 3D activables du PDF.
const PAGES={
  2:[{id:'ex3a',x0:111,y0:324,x1:253,y1:428},{id:'ex3b',x0:279,y0:319,x1:406,y1:432},{id:'ex3c',x0:423,y0:326,x1:557,y1:535},
     {id:'ex3e',x0:104,y0:435,x1:251,y1:562},{id:'ex3d',x0:263,y0:436,x1:407,y1:561},
     {id:'ex3hc1',x0:371,y0:583,x1:455,y1:725},{id:'ex3hc2',x0:462,y0:563,x1:565,y1:724}],
  3:[{id:'ex4',x0:320,y0:423,x1:534,y1:630}],
  5:[{id:'ex9',x0:320,y0:315,x1:465,y1:428}],
  7:[{id:'ex13',x0:235,y0:645,x1:377,y1:793}],
  8:[{id:'ex14',x0:101,y0:471,x1:277,y1:624}]
};
// nombre de points de repère par page, quand il diffère du réglage général : 2400 pour les pages à figures, 3600 pour la page 2
// (figures redessinées au trait : moins de points saillants qu'avec les images scannées ; 66/66 vues simulées reconnues),
// plus sûr pour les figures en traits fins et pour distinguer les sept figures serrées de la page 2
const NPTS={2:3600,3:2400,5:2400,7:2400,8:2400};
(async()=>{const dir=process.argv[2], out=[];
  for(const p of Object.keys(PAGES)){
    const {data,info}=await sharp(path.join(dir,'p-'+String(p).padStart(2,'0')+'.png')).greyscale().raw().toBuffer({resolveWithObject:true});
    const f=R.extract(new Uint8Array(data),info.width,info.height,NPTS[p]||+(process.env.NREF||1200)), r=R.pack(f); r.page=+p; r.w=info.width; r.h=info.height; r.zones=PAGES[p]; out.push(r);
    if(process.env.VERBOSE) console.log('page',p,info.width+'x'+info.height,f.n,'points');}
  fs.writeFileSync(path.join(__dirname,'..','reco-data.js'),'/* Fichier produit par tools/build-reco.js : ne pas modifier à la main. */\nself.TD3D_RECO_DATA='+JSON.stringify(out)+';\n');
})();
