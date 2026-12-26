// Interface facon Let's Go, version noire (24/12) : node gen.js
const{chromium}=require('playwright');const fs=require('fs');
const Z=JSON.parse(fs.readFileSync(__dirname+'/tailles.json'));const L={};
const svg=(w,h,x)=>`<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}">${x}</svg>`;
// pilule blanche (teintee ensuite par le jeu)
const bouton=(w,h,lip)=>{const r=(h-lip)/2;return svg(w,h,`<rect width="${w}" height="${h}" y="0" rx="${h/2}" fill="#a6a6a6"/><rect width="${w}" height="${h-lip}" rx="${r}" fill="#fff"/>`)};
const fenetre=(w,h)=>{const r=Math.min(30,h/2-1.25);return svg(w,h,`<defs><pattern id="p" width="140" height="140" patternUnits="userSpaceOnUse" patternTransform="rotate(28)"><rect width="140" height="140" fill="#18181B"/><rect width="70" height="140" fill="#1C1C20"/></pattern></defs><rect x="1.25" y="1.25" width="${w-2.5}" height="${h-2.5}" rx="${r}" fill="${h<140||w<400?'#1B1B1E':'url(#p)'}" fill-opacity=".97" stroke="#3A3A3F" stroke-width="1.8"/>`)};
for(const s of Z.b){const[w,h]=s.split('x').map(Number);L['bouton_'+s]=[w,h,bouton(w,h,h<34?2:h<48?3:5)]}
for(const s of Z.f){const[w,h]=s.split('x').map(Number);L['fenetre_'+s]=[w,h,fenetre(w,h)]}
// Dessins Phosphor (MIT), plus doux que les anciens (Habib, 25/12)
const G=(n,m='')=>`<g transform="${m}scale(.09375)">`+fs.readFileSync(__dirname+'/glyphes/'+n+'-fill.svg','utf8').match(/<path[^>]*>/g).join('')+'</g>';
const I={
pioche:c=>`<rect x="4.200" y="3" width="11.500" height="15.500" rx="2.600" transform="rotate(-9 10 10.700)" fill-opacity=".72"/><rect x="8.600" y="5.600" width="12" height="16" rx="2.800" stroke="${c}" stroke-width="1.700"/>`,
sac:c=>`<path d="M8.200 9V6.800a3.800 3.800 0 0 1 7.600 0V9" fill="none" stroke="#fff" stroke-width="1.900" stroke-linecap="round"/><path d="M6.300 8h11.400a2 2 0 0 1 2 1.800l1.100 8.900a2.700 2.700 0 0 1-2.700 3H5.900a2.700 2.700 0 0 1-2.700-3l1.100-8.900a2 2 0 0 1 2-1.800Z"/><path d="M4 13.300c4.500 2.200 11.500 2.200 16 0" fill="none" stroke="${c}" stroke-width="1.300"/><rect x="10" y="12.700" width="4" height="4" rx="1.400" fill="#fff" stroke="${c}" stroke-width="1.300"/>`,
shop:c=>G('storefront'),
ball:c=>`<circle cx="12" cy="12" r="9"/><path d="M3 12h18" stroke="${c}" stroke-width="2.2"/><circle cx="12" cy="12" r="3.6" fill="#fff" stroke="${c}" stroke-width="2.2"/>`,
feu:c=>G('fire'),
fuite:c=>G('arrow-fat-left','translate(24 0) scale(-1 1) '),
retour:c=>G('arrow-fat-left'),
badge:c=>G('star'),
eclair:c=>G('lightning'),
horloge:c=>G('clock'),
histo:c=>`<rect x="4.500" y="2.500" width="15" height="19" rx="3"/><path d="M8.300 8h7.400M8.300 12h7.400M8.300 16h4.400" stroke="${c}" stroke-width="1.800" stroke-linecap="round"/>`,
gear:c=>`<circle cx="12" cy="12" r="6.5"/><path d="M12 2.5v19M2.5 12h19M5.3 5.3l13.4 13.4M18.7 5.3L5.3 18.7" stroke="#fff" stroke-width="3.6" stroke-linecap="round"/><circle cx="12" cy="12" r="3" fill="${c}"/>`,
bulle:c=>`<path d="M4 4h16q2 0 2 2v9q0 2-2 2h-8l-5 5v-5H4q-2 0-2-2V6q0-2 2-2Z"/><path d="M7 8.500h10M7 12.500h6" stroke="${c}" stroke-width="2" stroke-linecap="round"/>`,
passer:c=>G('fast-forward'),
piece:c=>`<circle cx="12" cy="12" r="9.500"/><path d="M9.500 17.500V6.800h3.700a3.100 3.100 0 0 1 0 6.200H8M8 15.500h5" fill="none" stroke="${c}" stroke-width="2.200" stroke-linecap="round" stroke-linejoin="round"/>`};
Object.assign(I,{ // logos du combat (24/12) : courir et sacados = Material Design Icons (Apache 2.0), mains = Phosphor (MIT)
courir:c=>`<path d="M16.5,5.5A2,2 0 0,0 18.5,3.5A2,2 0 0,0 16.5,1.5A2,2 0 0,0 14.5,3.5A2,2 0 0,0 16.5,5.5M12.9,19.4L13.9,15L16,17V23H18V15.5L15.9,13.5L16.5,10.5C17.89,12.09 19.89,13 22,13V11C20.24,11.03 18.6,10.11 17.7,8.6L16.7,7C16.34,6.4 15.7,6 15,6C14.7,6 14.5,6.1 14.2,6.1L9,8.3V13H11V9.6L12.8,8.9L11.2,17L6.3,16L5.9,18L12.9,19.4M4,9A1,1 0 0,1 3,8A1,1 0 0,1 4,7H7V9H4M5,5A1,1 0 0,1 4,4A1,1 0 0,1 5,3H10V5H5M3,13A1,1 0 0,1 2,12A1,1 0 0,1 3,11H7V13H3Z"/>`,
sacados:c=>`<path d="M16,5V4A2,2 0 0,0 14,2H10A2,2 0 0,0 8,4V5A4,4 0 0,0 4,9V20A2,2 0 0,0 6,22H18A2,2 0 0,0 20,20V9A4,4 0 0,0 16,5M10,4H14V5H10V4M12,9L14,11L12,13L10,11L12,9M18,16H9V18H8V16H6V15H18V16Z"/>`,
mains:c=>`<g transform="translate(-1.8 -1.8) scale(.108)"><path d="M254.3,107.91,228.78,56.85a16,16,0,0,0-21.47-7.15L182.44,62.13,130.05,48.27a8.14,8.14,0,0,0-4.1,0L73.56,62.13,48.69,49.7a16,16,0,0,0-21.47,7.15L1.7,107.9a16,16,0,0,0,7.15,21.47l27,13.51,55.49,39.63a8.06,8.06,0,0,0,2.71,1.25l64,16a8,8,0,0,0,7.6-2.1l40-40,15.08-15.08,26.42-13.21a16,16,0,0,0,7.15-21.46Zm-54.89,33.37L165,113.72a8,8,0,0,0-10.68.61C136.51,132.27,116.66,130,104,122L147.24,80h31.81l27.21,54.41Zm-41.87,41.86L99.42,168.61l-49.2-35.14,28-56L128,64.28l9.8,2.59-45,43.68-.08.09a16,16,0,0,0,2.72,24.81c20.56,13.13,45.37,11,64.91-5L188,152.66Zm-25.72,34.8a8,8,0,0,1-7.75,6.06,8.13,8.13,0,0,1-1.95-.24L80.41,213.33a7.89,7.89,0,0,1-2.71-1.25L51.35,193.26a8,8,0,0,1,9.3-13l25.11,17.94L126,208.24A8,8,0,0,1,131.82,217.94Z"/></g>`,
info:c=>`<path d="M10.300 9.500h3.400V20h-3.400z"/><circle cx="12" cy="5.300" r="2.200"/>`,
potion:c=>`<path d="M13 4H11L10 2H14L13 4M14 8V6H15V5H9V6H10V8C7.24 8 5 10.24 5 13V22H19V13C19 10.24 16.76 8 14 8M16 17H13V20H11V17H8V15H11V12H13V15H16V17Z"/>`,
impact:c=>{const e=(R,r,n,d)=>'<path d="M'+Array.from({length:n*2},(_,i)=>{const a=Math.PI*i/n+d,q=i%2?r:R*(i%4?.84:1);return (12+q*Math.sin(a)).toFixed(2)+' '+(12-q*Math.cos(a)).toFixed(2)}).join('L')+'Z"';return e(12.4,6.6,8,.12)+'/>'+e(6.2,3,8,.12)+` fill="${c}"/>`},
objet:c=>`<g transform="rotate(40 12 12)"><rect x="9" y="0" width="6" height="3" rx="1.2"/><path d="M8.600 4h6.800v2.200q2.600 1.200 2.600 4V20q0 3-3 3H9q-3 0-3-3V10.200q0-2.800 2.600-4Z"/><path d="M6 11.500h12M6 17.500h12" stroke="${c}" stroke-width="1.900"/></g>`});
const rond=(n,c,s)=>svg(s,s,`<circle cx="${s/2}" cy="${s/2}" r="${s/2-.5}" fill="${c}"/><g transform="translate(${s*.19} ${s*.19}) scale(${s*.62/24})" fill="#fff">${I[n](c)}</g>`);
// icones a poser sur une pilule de couleur : rond sombre translucide + dessin blanc
const surPilule=(n,s)=>svg(s,s,`<circle cx="${s/2}" cy="${s/2}" r="${s/2-.5}" fill="#000" fill-opacity=".2"/><g transform="translate(${s*.19} ${s*.19}) scale(${s*.62/24})" fill="#fff">${I[n]('#8a8a8a')}</g>`);
const C={v:'#3DB86B',j:'#F5B51B',r:'#EE4B4B',b:'#2F9BE8',m:'#8C62D8',g:'#7A869C',o:'#F2803A',p:'#E8609A'};
for(const x of['horloge_j','histo_m','piece_v','badge_j','ball_b','fuite_r','eclair_m'])L['icr_'+x]=[52,52,rond(x.split('_')[0],C[x.split('_')[1]],52)];
for(const x of['ball_r','sac_v','eclair_m','badge_j','retour_g','shop_j'])L['icr_'+x]=[120,120,rond(x.split('_')[0],C[x.split('_')[1]],120)];
for(const x of['pioche_b','feu_r','badge_p','impact_r','courir_b','sacados_v','mains_p','objet_o','passer_g','potion_j','info_b','piece_j','eclair_o'])L['icr_'+x]=[120,120,rond(x.split('_')[0],C[x.split('_')[1]],120)];
for(const n of['pioche','ball','feu','fuite','retour','eclair','bulle','passer','sac','badge','shop'])L['icp_'+n]=[52,52,surPilule(n,52)];
L.lg_engrenage=[48,48,svg(48,48,`<g transform="translate(9 8)scale(1.25)" fill="#fff">${I.gear('#7A869C')}</g>`)];
L.lg_pointe=[16,28,svg(16,28,'<path d="M0 2L14 14L0 26Z" fill="#1B1B1E"/><path d="M1 1.500L14.500 14L1 26.500" fill="none" stroke="#3A3A3F" stroke-width="1.800"/>')];
// bannieres : bandeau a rayures (teinte par le jeu), lisere blanc compris, Pokeball en filigrane
L.lg_ban=[1920,260,svg(1920,260,'<defs><pattern id="p" width="140" height="140" patternUnits="userSpaceOnUse" patternTransform="rotate(28)"><rect width="140" height="140" fill="#fff"/><rect width="70" height="140" fill="#e9e9e9"/></pattern></defs><rect width="1920" height="260" fill="url(#p)"/>')];
L.lg_ban_ball=[520,244,svg(520,244,`<g transform="translate(0 -138) scale(21.667)" fill="#fff" fill-opacity=".17"><path d="M3 10.900A9 9 0 0 1 21 10.900H16.600A4.700 4.700 0 0 0 7.400 10.900ZM3 13.100A9 9 0 0 0 21 13.100H16.600A4.700 4.700 0 0 1 7.400 13.100Z"/><circle cx="12" cy="12" r="2.800"/></g>`)];
for(const l of[280,400,520,680,840,1000])for(const h of[50,88])L[`lg_pil_${l}x${h}`]=[l,h,svg(l,h,`<rect width="${l}" height="${h}" rx="25" fill="#fff"/>`)];
L.lg_rond=[120,120,svg(120,120,'<circle cx="60" cy="60" r="59.500" fill="#fff"/>')];
// fond du sprite sauvage : le logo du bouton « Capturer », en grand, cyan et un peu transparent (déjà coloré)
L.lg_ball=[120,120,svg(120,120,`<defs><mask id="m"><rect width="120" height="120" fill="#000"/><g transform="translate(60 60) scale(5.111) translate(-12 -12)" fill="#fff"><circle cx="12" cy="12" r="9"/><path d="M2 12h20" stroke="#000" stroke-width="2.2"/><circle cx="12" cy="12" r="3.6" stroke="#000" stroke-width="2.2"/></g></mask></defs><circle cx="60" cy="60" r="59.5" fill="#2BC4EA" fill-opacity="0.8"/><rect width="120" height="120" fill="#fff" fill-opacity="0.75" mask="url(#m)"/>`)];
L.lg_anneau=[140,140,svg(140,140,'<circle cx="70" cy="70" r="65" fill="none" stroke="#fff" stroke-width="7"/>')];
L.lg_cadre_carte=[340,509,svg(340,509,'<rect width="340" height="509" rx="20" fill="#fff"/>')];
L.lg_carte_dresseur=[300,450,svg(300,450,'<rect width="300" height="450" rx="34" fill="#fff"/>')];
L.lg_bandeau_dresseur=[300,64,svg(300,64,'<rect width="300" height="64" fill="#fff"/>')];
L.lg_jauge=[600,40,svg(600,40,'<rect width="600" height="40" rx="20" fill="#fff"/>')];
L.lg_jauge_bout=[20,40,svg(20,40,'<path d="M20 0A20 20 0 0 0 20 40Z" fill="#fff"/>')];
L.lg_inventaire=[1400,800,svg(1400,800,`<defs><clipPath id="c"><rect x="1" y="1" width="1398" height="798" rx="40"/></clipPath><pattern id="p" width="140" height="140" patternUnits="userSpaceOnUse" patternTransform="rotate(28)"><rect width="140" height="140" fill="#1A1A1D"/><rect width="70" height="140" fill="#1F1F23"/></pattern></defs><g clip-path="url(#c)"><rect width="1400" height="800" fill="url(#p)"/><rect width="1400" height="96" fill="#111113"/></g><rect x="1" y="1" width="1398" height="798" rx="40" fill="none" stroke="#3A3A3F" stroke-width="2"/>`)];
L.lg_fond=[1920,1080,svg(1920,1080,`<defs><pattern id="p" width="140" height="140" patternUnits="userSpaceOnUse" patternTransform="rotate(28)"><rect width="140" height="140" fill="#1A1A1D"/><rect width="70" height="140" fill="#1F1F23"/></pattern></defs><rect width="1920" height="1080" fill="url(#p)"/>`)];
L.lg_carte_haut=[365,400,svg(365,400,'<path d="M0 400V40A40 40 0 0 1 40 0H325A40 40 0 0 1 365 40V400Z" fill="#fff"/>')];
L.lg_carte_bas=[365,84,svg(365,84,'<path d="M0 0H365V44A40 40 0 0 1 325 84H40A40 40 0 0 1 0 44Z" fill="#fff"/>')];
L.lg_anneau_dresseur=[385,580,svg(385,580,'<rect width="385" height="580" rx="50" fill="#fff"/>')];
L.lg_bulle_bord=[12,150,svg(12,150,'<path d="M12 2Q2 14 2 32V118Q2 136 12 148Z" fill="#fff"/>')];
const pt={1:[[0,0]],2:[[-1,-1],[1,1]],3:[[-1,-1],[0,0],[1,1]],4:[[-1,-1],[1,-1],[-1,1],[1,1]],5:[[-1,-1],[1,-1],[0,0],[-1,1],[1,1]],6:[[-1,-1],[1,-1],[-1,0],[1,0],[-1,1],[1,1]]};
for(const n in pt)L['de_'+n]=[150,150,svg(150,150,`<rect x="4" y="8" width="142" height="138" rx="30" fill="#B9BCC6"/><rect x="4" y="3" width="142" height="134" rx="30" fill="#fff"/>`+pt[n].map(([x,y])=>`<circle cx="${75+x*38}" cy="${70+y*36}" r="${n==1?20:13}" fill="${n==1?'#EE4B4B':'#26262B'}"/>`).join(''))];
const piece=x=>svg(150,150,`<circle cx="75" cy="78" r="70" fill="#B47A0A"/><circle cx="75" cy="73" r="70" fill="#F5B51B"/><circle cx="75" cy="73" r="58" fill="#FFD75E" stroke="#D6950A" stroke-width="4"/>${x}`);
L.piece_face=[150,150,piece('<circle cx="75" cy="73" r="36" fill="#fff"/><path d="M39 73A36 36 0 0 1 111 73Z" fill="#EE4B4B"/><path d="M39 73H111" stroke="#7A4E00" stroke-width="7"/><circle cx="75" cy="73" r="36" fill="none" stroke="#7A4E00" stroke-width="6"/><circle cx="75" cy="73" r="11" fill="#fff" stroke="#7A4E00" stroke-width="6"/>')];
L.piece_pile=[150,150,piece('<g fill="none" stroke="#B47A0A" stroke-width="11" stroke-linecap="round" stroke-linejoin="round"><path d="M62 108V40H82A19 19 0 0 1 82 78H50M50 93H84"/></g>')];
// Un bouton affiche son logo en 48 : une image de 240 px était trop réduite par le jeu (bords en escalier).
for(const k in L)if(k.startsWith('icr_')){const[n,c]=k.slice(4).split('_');L[k]=[60,60,rond(n,C[c],60)]}
L.icg_retour_g=[120,120,rond('retour',C.g,120)];
const inv=require('./inventaire.js');for(const[n,k,i]of[['objets','potion',0],['incident','fantome',0],['rares','rares',1]])L['spi_'+n]=[196,196,inv.rond(inv.D[k][i],inv.C[k],196)];
// Marge transparente de 1 px : sans elle, le contour est coupé net au bord de l'image.
for(const k in L)if(/^(bouton_|fenetre_|ic[rpg]_|lg_rond$|lg_ball$|lg_anneau$)/.test(k)){const[w,h,x]=L[k];L[k]=[w,h,x.replace(/^<svg ([^>]*)>/,`<svg $1 viewBox="${-w/(w-2)} ${-h/(h-2)} ${w*w/(w-2)} ${h*h/(h-2)}" preserveAspectRatio="none">`)]}
(async()=>{const b=await chromium.launch();const p=await b.newPage({deviceScaleFactor:2});for(const k in L){if(process.argv[2]&&!new RegExp(process.argv[2]).test(k))continue;const[w,h,x]=L[k];await p.setViewportSize({width:w,height:h});await p.setContent('<body style="margin:0;background:transparent"><div style="line-height:0">'+x+'</div>');await p.screenshot({path:k+'.png',omitBackground:true})}
fs.writeFileSync('liste.json',JSON.stringify(Object.keys(L)));console.log(Object.keys(L).length);await b.close()})()
