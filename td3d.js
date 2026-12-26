/* TD3D Cristallographie : visionneuse des figures 3D du TD.
   Lit la figure désignée par <body data-figure="...">, construit la page et la dessine. Le scanner l'appelle aussi
   avec TD3D.open(id,{video:...}) pour dessiner la figure par-dessus l'image de la caméra.
   Mode « exercice » : la page ne donne ni nom, ni formule, ni décompte ; seulement les étiquettes de l'énoncé.
   Aucune bibliothèque externe : le dessin est fait sur un canvas 2D, les objets triés du plus loin au plus proche. */
(function(){
'use strict';
var ALL=window.TD3D_FIGURES||[];
var AR_VERSION=7;   // à augmenter quand on refabrique les fichiers du dossier ar/ (tools/build-ar.py)

function viewer(S,opt){
opt=opt||{};
var VIEWS={free:{n:S.libre[0],up:S.libre[1]}}; S.vues.forEach(function(v){VIEWS[v[0]]={n:v[1],up:v[2]};});
var state={view:'free',persp:true,zoom:1,variante:false};
var DIST=5;

/* ---------- Construction de la page ---------- */
if(!opt.video) document.title='TD3D '+S.titre;
function h(tag,attrs,html){var e=document.createElement(tag); for(var k in attrs) e.setAttribute(k,attrs[k]); if(html!=null) e.innerHTML=html; return e;}
var app=h('div',{'class':'app'});
var header=h('header',{},'<a class="back" href="index.html">← Retour au menu</a><i class="hbreak"></i><h1></h1><p class="sub"></p>');
header.querySelector('h1').textContent=S.titre;
header.querySelector('.sub').textContent=S.chapitre+(opt.video?'. Visez une autre figure pour en changer.':'');
var stage=h('div',{'class':'stage'},'<canvas aria-label="Figure en trois dimensions"></canvas><div class="labels"></div><div class="legend"></div><div class="caption"></div>');
var canvas=stage.querySelector('canvas'), ctx=canvas.getContext('2d'), labelsEl=stage.querySelector('.labels'), captionEl=stage.querySelector('.caption');
var especes=Object.keys(S.especes);
if(especes.length>1) especes.forEach(function(sp){var e=S.especes[sp], d=h('div',{},'<i></i><span></span>');   // légende : les étiquettes de l'énoncé, sans rien de plus
  d.querySelector('i').style.background='var(--'+e.teinte+')'; d.children[1].textContent=e.nom; stage.querySelector('.legend').appendChild(d);});
else stage.querySelector('.legend').hidden=true;
var panel=h('section',{'class':'panel','aria-label':'Commandes'},
  '<div class="row"><span>Vue</span><div class="seg" id="views">'+
    '<button id="v-free" data-view="free">3D</button>'+S.vues.map(function(v){return '<button id="v-'+v[0]+'" class="idx" data-view="'+v[0]+'">['+v[0]+']</button>';}).join('')+'</div></div>'+
  '<div class="row"><span>Afficher</span><div class="opts" id="opts"><button id="o-persp">Perspective</button></div></div>'+
  '<p class="help">Glisser pour tourner, molette ou pincement pour zoomer, pivoter deux doigts pour tourner dans le plan de l\'écran. Les boutons [uvw] alignent la vue sur cette rangée, sans perspective.</p>');
if(S.variante) panel.querySelector('#opts').appendChild(h('button',{id:'o-var'})).textContent=S.variante.nom;
if(opt.video){ // figure dessinée par-dessus l'image de la caméra
  stage.classList.add('ar'); stage.insertBefore(opt.video,canvas);
  panel.insertBefore(h('p',{'class':'facts'},'<a href="'+S.id+'.html">Ouvrir la figure seule, sans la caméra</a>'),panel.querySelector('.help'));
}
/* ---------- Réalité augmentée du téléphone : la figure est posée devant soi, on tourne autour ----------
   iPhone et iPad : AR Quick Look (ar/<id>.usdz) ; Android : WebXR dans Chrome (lib/ar-android.js, three.js, licence MIT ; ar/<id>.glb).
   Fichiers produits par tools/build-ar.py. Le bouton n'apparaît que sur téléphone et tablette. */
var AR=(function(){var a=document.createElement('a');
  if(a.relList&&a.relList.supports&&a.relList.supports('ar')) return 'ios';   // Safari sur iPhone et iPad
  // Chrome et les autres navigateurs d'iPhone et d'iPad (l'iPad se présente comme un Mac, mais tactile) : le fichier .usdz s'ouvre dans AR Quick Look
  var ua=navigator.userAgent; if(/iPad|iPhone|iPod/.test(ua)||(/Macintosh/.test(ua)&&navigator.maxTouchPoints>1)) return 'ios-lien';
  return /android/i.test(ua)?'android':null;})();
var arModule=null;
function chargerAR(){ if(!arModule) arModule=import('./lib/ar-android.js?v='+AR_VERSION); return arModule;}
if(AR){var arb=h('button',{'class':'arbtn',type:'button'},'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2 3 7v10l9 5 9-5V7l-9-5Zm0 2.3 6.6 3.7L12 11.7 5.4 8 12 4.3ZM5 9.7l6 3.4v6.6l-6-3.4V9.7Zm8 10v-6.6l6-3.4v6.6l-6 3.4Z"/></svg>Voir en réalité augmentée');
  arb.addEventListener('click',function(){
    if(opt.avantAR) opt.avantAR();   // le scanner libère la caméra, dont la réalité augmentée a besoin
    var url=new URL('ar/'+S.id+(AR==='android'?'.glb':'.usdz')+'?v='+AR_VERSION,location.href).href;
    if(AR==='ios-lien'){location.href=url; return;}
    if(AR==='ios'){var a=document.createElement('a'); a.setAttribute('rel','ar'); a.href=url; a.appendChild(document.createElement('img')); a.click(); return;}
    chargerAR().then(function(m){return m.lancer(url,opt.apresAR);}).catch(function(){
      if(opt.apresAR) opt.apresAR();
      if(!panel.querySelector('.alerte')) panel.insertBefore(h('p',{'class':'facts alerte'},'La réalité augmentée n\'a pas pu démarrer sur cet appareil. Dans Chrome, il faut « Services Google Play pour la RA », que Chrome propose d\'installer s\'il manque.'),panel.firstChild);});});
  header.insertBefore(arb,header.querySelector('.hbreak'));   // sur la ligne de « Retour au menu », hors de la planche
  if(AR==='android') setTimeout(chargerAR,800);   // chargé à l'avance : la réalité augmentée doit démarrer dans le geste du doigt
}
app.appendChild(header); app.appendChild(stage); app.appendChild(panel); document.body.appendChild(app);

/* ---------- Vecteurs, quaternions ---------- */
function sub(a,b){return [a[0]-b[0],a[1]-b[1],a[2]-b[2]];}
function dot(a,b){return a[0]*b[0]+a[1]*b[1]+a[2]*b[2];}
function cross(a,b){return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];}
function len(a){return Math.sqrt(dot(a,a));}
function norm(a){var l=len(a);return [a[0]/l,a[1]/l,a[2]/l];}
function lerp(a,b,t){return [a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,a[2]+(b[2]-a[2])*t];}
function qMul(a,b){return [a[3]*b[0]+a[0]*b[3]+a[1]*b[2]-a[2]*b[1], a[3]*b[1]-a[0]*b[2]+a[1]*b[3]+a[2]*b[0],
  a[3]*b[2]+a[0]*b[1]-a[1]*b[0]+a[2]*b[3], a[3]*b[3]-a[0]*b[0]-a[1]*b[1]-a[2]*b[2]];}
function qNorm(q){var l=Math.sqrt(q[0]*q[0]+q[1]*q[1]+q[2]*q[2]+q[3]*q[3]);return [q[0]/l,q[1]/l,q[2]/l,q[3]/l];}
function qSlerp(a,b,t){var c=a[0]*b[0]+a[1]*b[1]+a[2]*b[2]+a[3]*b[3]; if(c<0){b=[-b[0],-b[1],-b[2],-b[3]];c=-c;}
  if(c>.9995) return qNorm([a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,a[2]+(b[2]-a[2])*t,a[3]+(b[3]-a[3])*t]);
  var th=Math.acos(c), s=Math.sin(th), u=Math.sin((1-t)*th)/s, v=Math.sin(t*th)/s;
  return [a[0]*u+b[0]*v,a[1]*u+b[1]*v,a[2]*u+b[2]*v,a[3]*u+b[3]*v];}
function mFromQ(q){var x=q[0],y=q[1],z=q[2],w=q[3];
  return [1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w), 2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w), 2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)];}
function qFromM(m){var t=m[0]+m[4]+m[8],s;
  if(t>0){s=Math.sqrt(t+1)*2;return [(m[7]-m[5])/s,(m[2]-m[6])/s,(m[3]-m[1])/s,s/4];}
  if(m[0]>m[4]&&m[0]>m[8]){s=Math.sqrt(1+m[0]-m[4]-m[8])*2;return [s/4,(m[1]+m[3])/s,(m[2]+m[6])/s,(m[7]-m[5])/s];}
  if(m[4]>m[8]){s=Math.sqrt(1+m[4]-m[0]-m[8])*2;return [(m[1]+m[3])/s,s/4,(m[5]+m[7])/s,(m[2]-m[6])/s];}
  s=Math.sqrt(1+m[8]-m[0]-m[4])*2;return [(m[2]+m[6])/s,(m[5]+m[7])/s,s/4,(m[3]-m[1])/s];}
// orientation qui amène la direction n face à l'observateur, « up » vers le haut de l'écran
function quatFor(view){var v=VIEWS[view], n=norm(v.n), up=v.up, k=dot(up,n);
  up=norm([up[0]-n[0]*k,up[1]-n[1]*k,up[2]-n[2]*k]); var r=cross(up,n);
  return qNorm(qFromM([r[0],r[1],r[2],up[0],up[1],up[2],n[0],n[1],n[2]]));}

/* ---------- Géométrie : tout est donné par la fiche, on centre seulement le dessin ---------- */
var atoms, traits, axes, FIT, axisEls=[0,1,2].map(function(i){var el=h('div',{'class':'axis'}); el.textContent='xyz'[i]; return labelsEl.appendChild(el);});
function build(){
var G=state.variante?S.variante:S;            // le dessin courant : celui de la fiche, ou sa variante
var lo=[1e9,1e9,1e9], hi=[-1e9,-1e9,-1e9];
function borne(p){for(var i=0;i<3;i++){lo[i]=Math.min(lo[i],p[i]); hi[i]=Math.max(hi[i],p[i]);}}
G.atomes.forEach(function(a){borne([a[1],a[2],a[3]]);}); G.traits.forEach(function(t){borne([t[0],t[1],t[2]]); borne([t[3],t[4],t[5]]);});
var O=[(lo[0]+hi[0])/2,(lo[1]+hi[1])/2,(lo[2]+hi[2])/2];
atoms=G.atomes.map(function(a){return {sp:a[0],p:sub([a[1],a[2],a[3]],O),r:S.especes[a[0]].r};});
// traits : arêtes de maille, liaisons… avec les atomes posés dessus, pour interrompre le trait à leur surface
traits=G.traits.map(function(t){var A=sub([t[0],t[1],t[2]],O), B=sub([t[3],t[4],t[5]],O), d=sub(B,A), L=len(d), on=[];
  atoms.forEach(function(a){var w=sub(a.p,A), u=dot(w,d)/(L*L); if(u<-1e-4||u>1+1e-4) return;
    if(len(sub(w,[d[0]*u,d[1]*u,d[2]*u]))<2e-3) on.push({t:u,r:a.r/L});});
  return {a:A,b:B,L:L,on:on,k:t[6]};});
axes=S.axes.map(function(x,i){var v=[x[3],x[4],x[5]], u=norm(v), s=sub([x[0]+v[0],x[1]+v[1],x[2]+v[2]],O);
  var at=atoms.filter(function(a){return len(sub(a.p,s))<2e-3;})[0];
  return {s:s,e:[s[0]+u[0]*.3,s[1]+u[1]*.3,s[2]+u[2]*.3],r:at?at.r:0,el:axisEls[i]};});
var Rgeo=0, rmax=0; atoms.forEach(function(a){Rgeo=Math.max(Rgeo,len(a.p)); rmax=Math.max(rmax,a.r);}); traits.forEach(function(t){Rgeo=Math.max(Rgeo,len(t.a),len(t.b));});
FIT=(Rgeo+rmax+.3)*1.04;   // demi-largeur à faire tenir dans la vue (avec la place des flèches d'axes)
if(window.td3d){window.td3d.atoms=atoms; window.td3d.traits=traits;}
}
build();

/* ---------- Couleurs du thème ---------- */
var col={};
function css(n){return getComputedStyle(stage).getPropertyValue(n).trim();}
function rgb(hx){hx=hx.replace('#','');return [parseInt(hx.substr(0,2),16),parseInt(hx.substr(2,2),16),parseInt(hx.substr(4,2),16)];}
function mix(c,t,k){return 'rgb('+c.map(function(v,i){return Math.round(v+(t[i]-v)*k);}).join(',')+')';}
function applyTheme(){especes.forEach(function(sp){var c=rgb(css('--'+S.especes[sp].teinte));
    col[sp]={hi:mix(c,[255,255,255],.62),mid:mix(c,[0,0,0],0),lo:mix(c,[0,0,0],.38),rim:mix(c,[0,0,0],.55)};});
  col.maille=css('--edge'); col.fin=css('--edge'); col.liaison=css('--bond'); col.maille2=css('--poly'); draw();}

/* ---------- Projection : orthographique exacte, ou perspective en vue libre ---------- */
var q=quatFor('free'), W=1, H=1, dpr=1, anim=null;
function projector(){var M=mFromQ(q), pers=state.view==='free'&&state.persp, s=Math.min(W,H)/2/FIT*state.zoom, cx=W/2, cy=H/2;
  return function(p){var z=M[6]*p[0]+M[7]*p[1]+M[8]*p[2], f=(pers?DIST*FIT/(DIST*FIT-z):1)*s;
    return {x:cx+(M[0]*p[0]+M[1]*p[1]+M[2]*p[2])*f, y:cy-(M[3]*p[0]+M[4]*p[1]+M[5]*p[2])*f, z:z, f:f};};}

function render(){
  ctx.setTransform(dpr,0,0,dpr,0,0); ctx.clearRect(0,0,W,H);
  var proj=projector(), items=[];
  // trait de a à b entre les paramètres t0 et t1, découpé en petits morceaux pour un tri en profondeur correct
  function seg(a,b,t0,t1,L,kind){ if((t1-t0)*L<1e-3) return null; var n=Math.max(1,Math.ceil((t1-t0)*L/.25)), last=null;
    for(var i=0;i<n;i++){var A=proj(lerp(a,b,t0+(t1-t0)*i/n)), B=proj(lerp(a,b,t0+(t1-t0)*(i+1)/n));
      last={k:kind,A:A,B:B,z:(A.z+B.z)/2}; items.push(last);} return last;}
  atoms.forEach(function(at){var s=proj(at.p); items.push({k:'atom',sp:at.sp,x:s.x,y:s.y,z:s.z,r:at.r*s.f});});
  traits.forEach(function(e){var cuts=e.on.map(function(o){return [o.t-o.r,o.t+o.r];}).sort(function(a,b){return a[0]-b[0];}), t=0;
    cuts.concat([[1,1]]).forEach(function(c){ if(c[0]>t+1e-3) seg(e.a,e.b,t,Math.min(1,c[0]),e.L,e.k); t=Math.max(t,c[1]);});});
  axes.forEach(function(ax){var it=seg(ax.s,ax.e,ax.r/.3,1,.3,'maille'); if(it) it.arrow=true;});
  items.sort(function(a,b){return a.z-b.z;});
  items.forEach(function(it){
    if(it.k==='atom'){var c=col[it.sp], g=ctx.createRadialGradient(it.x-it.r*.35,it.y-it.r*.4,it.r*.05,it.x,it.y,it.r);
      g.addColorStop(0,c.hi); g.addColorStop(.55,c.mid); g.addColorStop(1,c.lo);
      ctx.beginPath(); ctx.arc(it.x,it.y,it.r,0,6.2832); ctx.fillStyle=g; ctx.fill();
      ctx.lineWidth=.8; ctx.strokeStyle=c.rim; ctx.stroke();}
    else{ctx.beginPath(); ctx.moveTo(it.A.x,it.A.y); ctx.lineTo(it.B.x,it.B.y);
      ctx.lineWidth=it.k==='liaison'?Math.max(1.5,.02*(it.A.f+it.B.f)/2):it.k==='maille2'?2.6:it.k==='fin'?.8:1.3;
      ctx.globalAlpha=it.k==='fin'?.6:1; ctx.strokeStyle=col[it.k]; ctx.lineCap=it.k==='liaison'?'butt':'round'; ctx.stroke(); ctx.globalAlpha=1;
      if(it.arrow){var dx=it.B.x-it.A.x, dy=it.B.y-it.A.y, L=Math.hypot(dx,dy); if(L>3){dx/=L;dy/=L;
        ctx.beginPath(); ctx.moveTo(it.B.x+dx*7,it.B.y+dy*7); ctx.lineTo(it.B.x-dy*3.2,it.B.y+dx*3.2); ctx.lineTo(it.B.x+dy*3.2,it.B.y-dx*3.2);
        ctx.closePath(); ctx.fillStyle=col.maille; ctx.fill();}}}
  });
  axes.forEach(function(ax){var a=proj(ax.s), b=proj(ax.e), dx=b.x-a.x, dy=b.y-a.y, L=Math.hypot(dx,dy);
    ax.el.hidden=L<12; if(L>=12){ax.el.style.left=(b.x+dx/L*17)+'px'; ax.el.style.top=(b.y+dy/L*17)+'px';}});
  captionEl.innerHTML=state.view==='free'?(state.persp?'Vue libre en perspective':'Vue libre sans perspective'):'Vue selon <b>['+state.view+']</b>, sans perspective';
}

var pending=false;
function draw(){ if(pending) return; pending=true; requestAnimationFrame(function(){pending=false; render();});}
function resize(){W=stage.clientWidth||1; H=stage.clientHeight||1; dpr=Math.min(window.devicePixelRatio||1,3);
  canvas.width=Math.round(W*dpr); canvas.height=Math.round(H*dpr); draw();}

/* ---------- Changement de vue ---------- */
var reduce=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;
function goTo(view){var q1=quatFor(view); if(reduce){q=q1;anim=null;draw();return;}
  anim={q0:q,q1:q1,t0:performance.now()}; requestAnimationFrame(tick);}
function tick(now){ if(!anim) return; var t=Math.min(1,(now-anim.t0)/420), e=t*t*(3-2*t);
  q=qSlerp(anim.q0,anim.q1,e); if(t>=1){q=anim.q1;anim=null;} else requestAnimationFrame(tick); draw();}

/* ---------- Commandes ---------- */
function press(el,on){el.setAttribute('aria-pressed',on?'true':'false');}
function sync(){
  panel.querySelectorAll('#views button').forEach(function(b){press(b,b.getAttribute('data-view')===state.view);});
  var op=panel.querySelector('#o-persp'); press(op,state.persp&&state.view==='free'); op.disabled=state.view!=='free';
  var ov=panel.querySelector('#o-var'); if(ov) press(ov,state.variante); draw();}
panel.addEventListener('click',function(e){var b=e.target.closest('button'); if(!b||b.disabled) return;
  if(b.hasAttribute('data-view')){state.view=b.getAttribute('data-view'); if(state.view==='free') state.persp=true; goTo(state.view);}
  else if(b.id==='o-persp') state.persp=!state.persp;
  else if(b.id==='o-var'){state.variante=!state.variante; build();}
  sync();});

/* ---------- Gestes : glisser = tourner, pincer ou molette = zoomer, pivoter deux doigts = tourner dans le plan ---------- */
var pts={}, pinch=0, twist=0;
function count(){return Object.keys(pts).length;}
function spread(){var k=Object.keys(pts);return Math.hypot(pts[k[0]].x-pts[k[1]].x,pts[k[0]].y-pts[k[1]].y);}
function slant(){var k=Object.keys(pts);return Math.atan2(pts[k[1]].y-pts[k[0]].y,pts[k[1]].x-pts[k[0]].x);}
stage.addEventListener('pointerdown',function(e){pts[e.pointerId]={x:e.clientX,y:e.clientY};
  try{stage.setPointerCapture(e.pointerId);}catch(_){ } stage.classList.add('dragging'); if(count()===2){pinch=spread(); twist=slant();}});
stage.addEventListener('pointermove',function(e){var p=pts[e.pointerId]; if(!p) return;
  var dx=e.clientX-p.x, dy=e.clientY-p.y; p.x=e.clientX; p.y=e.clientY;
  if(count()===2){var s=spread(), a=slant(), da=a-twist; if(da>Math.PI) da-=2*Math.PI; else if(da<-Math.PI) da+=2*Math.PI;
    if(pinch>0){anim=null; q=qNorm(qMul([0,0,Math.sin(-da/2),Math.cos(-da/2)],q)); setZoom(state.zoom*s/pinch);}
    pinch=s; twist=a; return;}
  if(count()!==1||(!dx&&!dy)) return;
  if(state.view!=='free'){state.view='free';state.persp=false;sync();} // on quitte l'axe en restant sans perspective
  anim=null; var l=Math.hypot(dx,dy), hf=l*.004, sn=Math.sin(hf)/l;
  q=qNorm(qMul([dy*sn,dx*sn,0,Math.cos(hf)],q)); draw();});
function up(e){delete pts[e.pointerId]; pinch=0; if(!count()) stage.classList.remove('dragging');}
stage.addEventListener('pointerup',up); stage.addEventListener('pointercancel',up);
stage.addEventListener('wheel',function(e){e.preventDefault(); setZoom(state.zoom*Math.exp(-e.deltaY*.0015));},{passive:false});
function setZoom(z){state.zoom=Math.max(.5,Math.min(5,z)); draw();}

/* ---------- Démarrage ---------- */
var ro=null; if(window.ResizeObserver){ro=new ResizeObserver(resize); ro.observe(stage);} else window.addEventListener('resize',resize);
if(window.matchMedia) matchMedia('(prefers-color-scheme: dark)').addEventListener('change',applyTheme);
resize(); applyTheme(); sync();
window.td3d={state:state,atoms:atoms,traits:traits,project:function(p){return projector()(p);}}; // pour les contrôles
return {el:app,stage:stage,touching:function(){return count()>0;},close:function(){ if(ro) ro.disconnect(); app.remove();}};
}

/* ---------- Démarrage selon la page ---------- */
function find(id){return ALL.filter(function(s){return s.id===id;})[0];}
window.TD3D={open:function(id,opt){var S=find(id); return S?viewer(S,opt):null;}};
var id=document.body.getAttribute('data-figure'), liste=document.getElementById('liste');
if(id){ if(!window.TD3D.open(id)) document.body.textContent='Figure inconnue : '+id; }
else if(liste){ // page d'accueil : une rubrique par chapitre, dans l'ordre du TD
  var chap=null, ul=null;
  ALL.forEach(function(s){
    if(s.chapitre!==chap){chap=s.chapitre; var h2=document.createElement('h2'); h2.textContent=chap; liste.appendChild(h2); ul=document.createElement('ul'); liste.appendChild(ul);}
    var li=document.createElement('li'), a=document.createElement('a'); li.id=s.id; a.href=s.id+'.html'; a.textContent=s.titre; li.appendChild(a); ul.appendChild(li);});
}
})();
