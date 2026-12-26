/* TD3D Cristallographie : page scanner. La caméra envoie des images au module de reconnaissance (reco.js, dans un worker).
   Deux façons de montrer la figure reconnue (deux reconnaissances de suite sont demandées) :
   - page 2 du TD (exercice 3) : ses sept figures sont serrées, on garde la caméra en fond pour vérifier qu'on vise la bonne,
     et viser la figure voisine la remplace (le centre de l'image doit être franchement dans la nouvelle) ;
   - autres pages, une figure chacune : sa page s'ouvre, comme si on l'avait choisie dans la liste, et la caméra s'éteint.
     Le bouton retour du téléphone ramène au scanner. */
(function(){
'use strict';
var EN_FOND={}; ['ex3a','ex3b','ex3c','ex3d','ex3e','ex3hc1','ex3hc2'].forEach(function(id){EN_FOND[id]=1;});   // figures de la page 2
var video=document.getElementById('video'), msg=document.getElementById('msg'), mesure=document.getElementById('mesure'),
    start=document.getElementById('start'), etat=document.getElementById('etat'), viseur=document.getElementById('viseur'), accueil=document.querySelector('.app');
var NOMS={}; (window.TD3D_FIGURES||[]).forEach(function(s){NOMS[s.id]=s.titre;});
var canvas=document.createElement('canvas'), ctx=canvas.getContext('2d',{willReadFrequently:true}), worker=null, busy=false, timer=null;
var vue=null, courant=null, candidat=null, suite=0, debut=0, parti=false;   // figure affichée en fond de caméra, reconnaissance en cours

function fail(text){start.hidden=false; start.firstElementChild.innerHTML='<p></p><a class="lien" href="index.html">Choisir dans la liste</a>'; start.querySelector('p').textContent=text; etat.hidden=true; viseur.hidden=true;}
function next(ms){clearTimeout(timer); timer=setTimeout(tick,ms);}

function tick(){
  if(parti) return;
  // pas d'analyse sans image, ni pendant que les doigts manipulent la figure
  if(busy||!video.videoWidth||(vue&&vue.touching())||document.hidden){next(300); return;}
  // image réduite : petit côté de 480 pixels, grand côté limité à 1040 (recadré au centre)
  var vw=video.videoWidth, vh=video.videoHeight, k=480/Math.min(vw,vh), w=Math.round(Math.min(vw*k,1040)), h=Math.round(Math.min(vh*k,1040));
  canvas.width=w; canvas.height=h; ctx.drawImage(video,(vw-w/k)/2,(vh-h/k)/2,w/k,h/k,0,0,w,h);
  var d=ctx.getImageData(0,0,w,h); busy=true; worker.postMessage({rgba:d.data,w:w,h:h},[d.data.buffer]);
}
function arreter(){var st=video.srcObject; if(st) st.getTracks().forEach(function(t){t.stop();}); video.srcObject=null; clearTimeout(timer); lance=false;}
function ouvrir(id){ // figure seule sur sa page : on ouvre sa page, après avoir éteint la caméra
  parti=true; if(!vue){msg.className='msg ok'; msg.textContent=NOMS[id]||id;}
  arreter(); setTimeout(function(){location.href=id+'.html';},350);
}
function show(id){ // figure de la page 2 : dessinée par-dessus la caméra ; la précédente, s'il y en a une, est retirée ensuite
  var v=window.TD3D&&window.TD3D.open(id,{video:video,avantAR:couper,apresAR:function(){setTimeout(reprendre,300);}}); if(!v){location.href=id+'.html'; return;}
  if(vue) vue.close(); else accueil.remove();
  vue=v; courant=id; var p=video.play(); if(p&&p.catch) p.catch(function(){});
}
function onResult(e){var r=e.data; busy=false; if(parti) return;
  // une figure déjà affichée n'est remplacée que si le centre de l'image est à l'intérieur de la nouvelle (r.dz = 0)
  var id=(vue&&r.id&&r.id!==courant&&r.dz>0)?null:r.id;
  if(id&&id===candidat) suite++; else {candidat=id; suite=id?1:0;}
  if(!vue){mesure.textContent=''; msg.className='msg'; if(!debut) debut=Date.now();
    // sans résultat au bout de quelques secondes, le plus souvent le téléphone est trop près de la feuille
    msg.textContent=r.id?'Figure repérée, ne bougez plus…':(r.page&&r.inliers>=16?'Page reconnue : placez la figure au centre du cadre':(Date.now()-debut>5000?'Reculez un peu : une bonne partie de la page doit être visible':'Recherche d\'une figure…'));}
  if(candidat&&candidat!==courant&&suite>=2&&!(vue&&vue.touching())){
    if(!EN_FOND[candidat]){ouvrir(candidat); return;}
    if(!vue){msg.className='msg ok'; msg.textContent=NOMS[candidat]||candidat;}
    show(candidat); candidat=null; suite=0;}
  next(vue&&!candidat?450:150);   // environ deux analyses par seconde une fois la figure affichée, plus vite pendant une confirmation
}
var lance=false;
function run(){
  if(lance) return; lance=true; parti=false;
  if(!navigator.mediaDevices||!navigator.mediaDevices.getUserMedia){fail('Ce navigateur ne donne pas accès à la caméra.'); return;}
  navigator.mediaDevices.getUserMedia({audio:false,video:{facingMode:{ideal:'environment'},width:{ideal:1280},height:{ideal:720}}}).then(function(stream){
    video.srcObject=stream; start.hidden=true; etat.hidden=false; viseur.hidden=false;
    if(!worker){worker=new Worker('reco.js?v=12'); worker.onmessage=onResult; worker.onerror=function(){ if(!vue) fail('La reconnaissance n\'a pas pu démarrer.');};}
    var p=video.play(); if(p&&p.catch) p.catch(function(){});
    busy=false; next(0);
  }).catch(function(){lance=false; fail('La caméra n\'est pas accessible. Autorisez-la dans le navigateur, ou choisissez la figure dans la liste.');});
}
// réalité augmentée lancée depuis une figure en fond de caméra : elle a besoin de la caméra, on la libère, puis on la reprend au retour
var coupe=false, reprise=null;
function couper(){arreter(); coupe=true;
  if(vue&&!reprise){reprise=document.createElement('button'); reprise.className='reprise'; reprise.type='button'; reprise.textContent='Reprendre le scanner';
    reprise.addEventListener('pointerdown',function(e){e.stopPropagation();}); reprise.addEventListener('click',reprendre);
    vue.stage.appendChild(reprise);}}
function reprendre(){ if(!coupe) return; coupe=false; if(reprise){reprise.remove(); reprise=null;} run();}
document.addEventListener('visibilitychange',function(){ if(!document.hidden) setTimeout(reprendre,300);});
document.getElementById('go').addEventListener('click',run);
// caméra déjà autorisée : on démarre sans redemander, après avoir laissé le temps de lire le message
function auto(){ if(navigator.permissions&&navigator.permissions.query) navigator.permissions.query({name:'camera'}).then(function(s){ if(s.state==='granted') setTimeout(run,1500);}).catch(function(){});}
auto();
// retour au scanner par le bouton retour du téléphone : la page peut revenir de la mémoire, caméra éteinte
window.addEventListener('pageshow',function(e){ if(!e.persisted) return;
  if(vue){coupe=true; reprendre(); return;}
  lance=false; parti=false; start.hidden=false; etat.hidden=true; viseur.hidden=true; auto();});
})();
