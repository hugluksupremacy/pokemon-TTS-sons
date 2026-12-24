// Interface facon Let's Go, version noire (24/12) : node gen.js
const{chromium}=require('playwright');const fs=require('fs');
const Z=JSON.parse(fs.readFileSync(__dirname+'/tailles.json'));const L={};
const svg=(w,h,x)=>`<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}">${x}</svg>`;
// pilule blanche (teintee ensuite par le jeu)
const bouton=(w,h,lip)=>{const r=(h-lip)/2;return svg(w,h,`<rect width="${w}" height="${h}" y="0" rx="${h/2}" fill="#a6a6a6"/><rect width="${w}" height="${h-lip}" rx="${r}" fill="#fff"/>`)};
const fenetre=(w,h)=>{const r=Math.min(30,h/2-1.25);return svg(w,h,`<defs><pattern id="p" width="140" height="140" patternUnits="userSpaceOnUse" patternTransform="rotate(28)"><rect width="140" height="140" fill="#18181B"/><rect width="70" height="140" fill="#1C1C20"/></pattern></defs><rect x="1.25" y="1.25" width="${w-2.5}" height="${h-2.5}" rx="${r}" fill="${h<140||w<400?'#1B1B1E':'url(#p)'}" fill-opacity=".97" stroke="#3A3A3F" stroke-width="1.8"/>`)};
for(const s of Z.b){const[w,h]=s.split('x').map(Number);L['bouton_'+s]=[w,h,bouton(w,h,h<34?2:h<48?3:5)]}
for(const s of Z.f){const[w,h]=s.split('x').map(Number);L['fenetre_'+s]=[w,h,fenetre(w,h)]}
const I={
pioche:c=>`<rect x="5" y="3" width="11" height="15" rx="2" transform="rotate(-8 10 10)"/><rect x="9" y="6" width="11" height="15" rx="2" stroke="${c}" stroke-width="1.6"/>`,
sac:c=>`<path d="M8 8V6.5a4 4 0 0 1 8 0V8" fill="none" stroke="#fff" stroke-width="2.2"/><path d="M4 9.5Q4 8 5.5 8h13Q20 8 20 9.5V18q0 3-3 3H7q-3 0-3-3Z"/><rect x="9" y="12.5" width="6" height="3.4" rx="1.2" fill="${c}"/>`,
shop:c=>`<path d="M3 9l2-5h14l2 5a3 3 0 0 1-6 0 3 3 0 0 1-6 0 3 3 0 0 1-6 0Z"/><path d="M5 13h14v8H5Z"/><rect x="9.5" y="15" width="5" height="6" fill="${c}"/>`,
ball:c=>`<circle cx="12" cy="12" r="9"/><path d="M3 12h18" stroke="${c}" stroke-width="2.2"/><circle cx="12" cy="12" r="3.6" fill="#fff" stroke="${c}" stroke-width="2.2"/>`,
feu:c=>`<path d="M12 2c1 4 6 6 6 12a6 6 0 0 1-12 0c0-2 1-3.5 2-4.5 0 2 1 3 2 3 1-3-1-6 2-10.5Z"/>`,
fuite:c=>`<path d="M13 4l8 8-8 8v-5H3V9h10Z"/>`,
retour:c=>`<path d="M11 4l-8 8 8 8v-5h10V9H11Z"/>`,
badge:c=>`<path d="M12 2l3 6 6.500 1-4.700 4.600 1.100 6.400L12 17l-5.900 3 1.100-6.400L2.500 9 9 8Z"/>`,
eclair:c=>`<path d="M14 2L5 13h6l-2 9 10-12h-6Z"/>`,
horloge:c=>`<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3.5 2" fill="none" stroke="${c}" stroke-width="2.4" stroke-linecap="round"/>`,
histo:c=>`<path d="M5 3h14v18H5Z"/><path d="M8 8h8M8 12h8M8 16h5" stroke="${c}" stroke-width="2" stroke-linecap="round"/>`,
gear:c=>`<circle cx="12" cy="12" r="6.5"/><path d="M12 2.5v19M2.5 12h19M5.3 5.3l13.4 13.4M18.7 5.3L5.3 18.7" stroke="#fff" stroke-width="3.6" stroke-linecap="round"/><circle cx="12" cy="12" r="3" fill="${c}"/>`,
bulle:c=>`<path d="M4 4h16q2 0 2 2v9q0 2-2 2h-8l-5 5v-5H4q-2 0-2-2V6q0-2 2-2Z"/><path d="M7 8.500h10M7 12.500h6" stroke="${c}" stroke-width="2" stroke-linecap="round"/>`,
passer:c=>`<path d="M4 5l8 7-8 7ZM12 5l8 7-8 7Z"/>`,
piece:c=>`<circle cx="12" cy="12" r="9.500"/><path d="M9.500 17.500V6.800h3.700a3.100 3.100 0 0 1 0 6.200H8M8 15.500h5" fill="none" stroke="${c}" stroke-width="2.200" stroke-linecap="round" stroke-linejoin="round"/>`};
const rond=(n,c,s)=>svg(s,s,`<circle cx="${s/2}" cy="${s/2}" r="${s/2-.5}" fill="${c}"/><g transform="translate(${s*.19} ${s*.19}) scale(${s*.62/24})" fill="#fff">${I[n](c)}</g>`);
// icones a poser sur une pilule de couleur : rond sombre translucide + dessin blanc
const surPilule=(n,s)=>svg(s,s,`<circle cx="${s/2}" cy="${s/2}" r="${s/2-.5}" fill="#000" fill-opacity=".2"/><g transform="translate(${s*.19} ${s*.19}) scale(${s*.62/24})" fill="#fff">${I[n]('#8a8a8a')}</g>`);
const C={v:'#3DB86B',j:'#F5B51B',r:'#EE4B4B',b:'#2F9BE8',m:'#8C62D8',g:'#7A869C'};
for(const x of['horloge_j','histo_m','piece_v','badge_j','ball_b','fuite_r','eclair_m'])L['icr_'+x]=[52,52,rond(x.split('_')[0],C[x.split('_')[1]],52)];
for(const x of['ball_r','sac_v','eclair_m','badge_j','retour_g','shop_j'])L['icr_'+x]=[120,120,rond(x.split('_')[0],C[x.split('_')[1]],120)];
for(const n of['pioche','ball','feu','fuite','retour','eclair','bulle','passer','sac','badge','shop'])L['icp_'+n]=[52,52,surPilule(n,52)];
L.lg_engrenage=[48,48,svg(48,48,`<g transform="translate(9 8)scale(1.25)" fill="#fff">${I.gear('#7A869C')}</g>`)];
L.lg_rond=[120,120,svg(120,120,'<circle cx="60" cy="60" r="59.500" fill="#fff"/>')];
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
(async()=>{const b=await chromium.launch();const p=await b.newPage({deviceScaleFactor:2});for(const k in L){const[w,h,x]=L[k];await p.setViewportSize({width:w,height:h});await p.setContent('<body style="margin:0;background:transparent"><div style="line-height:0">'+x+'</div>');await p.screenshot({path:k+'.png',omitBackground:true})}
fs.writeFileSync('liste.json',JSON.stringify(Object.keys(L)));console.log(Object.keys(L).length);await b.close()})()
