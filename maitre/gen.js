// Décor du Maître Pokémon : fond gris (teinté par le jeu), lumière + cadre doré, socle, motifs par type.
const{chromium}=require('playwright');const fs=require('fs');const out=process.argv[2];
const W=770,H=560;
let rays='';for(let i=0;i<24;i++){const a=i*15*Math.PI/180,b=(i*15+7.5)*Math.PI/180;rays+=`<path d="M385 250 L${385+900*Math.cos(a)} ${250+900*Math.sin(a)} L${385+900*Math.cos(b)} ${250+900*Math.sin(b)}Z" fill="#fff" opacity=".13"/>`}
const fond=`<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}"><defs><radialGradient id="g" cx=".5" cy=".42" r=".75"><stop offset="0" stop-color="#ffffff"/><stop offset=".45" stop-color="#c4c4c4"/><stop offset="1" stop-color="#3c3c3c"/></radialGradient><linearGradient id="s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8a8a8a"/><stop offset="1" stop-color="#2c2c2c"/></linearGradient><clipPath id="c"><rect width="${W}" height="${H}" rx="26"/></clipPath></defs><g clip-path="url(#c)"><rect width="${W}" height="${H}" fill="url(#g)"/>${rays}
<g fill="none" stroke="#fff" opacity=".22"><circle cx="385" cy="250" r="205" stroke-width="20"/><circle cx="385" cy="250" r="56" stroke-width="16"/><path d="M180 250H321M449 250H590" stroke-width="16"/></g>
<ellipse cx="385" cy="560" rx="640" ry="190" fill="url(#s)"/><ellipse cx="385" cy="560" rx="640" ry="190" fill="none" stroke="#fff" stroke-width="3" opacity=".5"/><ellipse cx="385" cy="575" rx="520" ry="150" fill="none" stroke="#fff" stroke-width="2" opacity=".25"/></g></svg>`;
const dessus=`<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}"><defs><radialGradient id="g" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#fff" stop-opacity=".6"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient><linearGradient id="o" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffe48a"/><stop offset=".5" stop-color="#d99a14"/><stop offset="1" stop-color="#ffe48a"/></linearGradient><linearGradient id="h" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0c0c12" stop-opacity=".85"/><stop offset="1" stop-color="#0c0c12" stop-opacity="0"/></linearGradient><clipPath id="c"><rect width="${W}" height="${H}" rx="26"/></clipPath></defs><g clip-path="url(#c)"><ellipse cx="385" cy="260" rx="230" ry="190" fill="url(#g)"/><rect width="${W}" height="130" fill="url(#h)"/></g><rect x="4" y="4" width="${W-8}" height="${H-8}" rx="23" fill="none" stroke="url(#o)" stroke-width="7"/><rect x="11" y="11" width="${W-22}" height="${H-22}" rx="17" fill="none" stroke="#fff" stroke-opacity=".35" stroke-width="1.5"/></svg>`;
const socle=`<svg xmlns="http://www.w3.org/2000/svg" width="200" height="60"><defs><radialGradient id="g"><stop offset="0" stop-color="#fff" stop-opacity=".95"/><stop offset=".7" stop-color="#fff" stop-opacity=".6"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient></defs><ellipse cx="100" cy="30" rx="98" ry="28" fill="url(#g)"/><ellipse cx="100" cy="30" rx="80" ry="21" fill="none" stroke="#fff" stroke-width="3"/></svg>`;
const S='fill="none" stroke="#fff" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"';
const M={ // motifs dans un carré 100x100
feu:'<path fill="#fff" d="M52 4C58 26 84 38 82 64 80 84 66 96 50 96 32 96 18 84 18 64 18 48 28 42 32 28 40 34 42 40 42 48 52 38 54 20 52 4Z"/>',
eau:'<path fill="#fff" d="M50 4C66 30 82 46 82 66A32 32 0 0 1 18 66C18 46 34 30 50 4Z"/>',
plante:'<path fill="#fff" d="M90 10C40 8 10 30 12 66 13 74 16 80 20 84 30 62 46 44 66 34 48 50 34 66 28 90 74 96 94 60 90 10Z"/>',
electrik:'<path fill="#fff" d="M62 2 18 56H46L34 98 82 38H54Z"/>',
psy:`<path ${S} d="M50 52C44 44 58 38 62 50 66 66 40 70 34 52 28 30 60 18 76 38 90 62 66 88 42 84"/>`,
combat:'<path fill="#fff" d="M50 4 61 32 90 18 72 44 98 56 68 60 74 92 50 70 26 92 32 60 2 56 28 44 10 18 39 32Z"/>',
sol:'<path fill="#fff" d="M4 86 34 30 48 54 62 22 96 86Z"/>',
roche:'<path fill="#fff" d="M30 14 70 10 94 44 78 88 26 90 6 52Z"/>',
poison:'<g fill="#fff"><circle cx="38" cy="62" r="30"/><circle cx="76" cy="34" r="16"/><circle cx="48" cy="14" r="9"/></g>',
insecte:`<path fill="#fff" d="M50 2 92 26V74L50 98 8 74V26Z"/>`,
vol:`<path ${S} d="M6 36H62C80 36 80 12 64 14M6 56H82C100 56 98 84 78 80M6 76H44"/>`,
normal:'<path fill="#fff" d="M50 4 63 37 97 39 70 60 80 94 50 74 20 94 30 60 3 39 37 37Z"/>',
glace:`<path ${S} d="M50 6V94M12 28 88 72M88 28 12 72M36 14 50 26 64 14M36 86 50 74 64 86"/>`,
spectre:'<path fill="#fff" d="M50 4C24 4 14 24 14 48V94L30 82 40 94 50 82 60 94 70 82 86 94V48C86 24 76 4 50 4ZM36 38A7 9 0 1 1 36 56 7 9 0 1 1 36 38ZM64 38A7 9 0 1 1 64 56 7 9 0 1 1 64 38Z" fill-rule="evenodd"/>',
dragon:'<path fill="#fff" d="M50 2 94 50 50 98 6 50ZM50 26 28 50 50 74 72 50Z" fill-rule="evenodd"/>'};
// même semis pour tous les types : [x,y,taille,rotation,opacité]
const P=[[62,150,62,-18,.5],[96,66,34,14,.35],[170,205,34,-8,.3],[600,205,34,12,.3],[674,66,34,-14,.35],[708,155,64,16,.5],[46,300,38,20,.35],[728,300,40,-20,.35],[125,290,26,0,.3],[645,290,26,8,.3],[60,440,54,-10,.28],[712,445,56,12,.28],[215,165,24,20,.3],[555,165,24,-20,.3]];
const motif=k=>`<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}">`+P.map(([x,y,s,r,o])=>`<g transform="translate(${x} ${y}) rotate(${r}) scale(${s/100}) translate(-50 -50)" opacity="${o}">${M[k]}</g>`).join('')+'</svg>';
(async()=>{const b=await chromium.launch();const go=async(n,svg,w,h,e)=>{const p=await b.newPage({viewport:{width:w,height:h},deviceScaleFactor:e});await p.setContent(`<style>body{margin:0}svg{display:block}</style>${svg}`);await p.screenshot({path:`${out}/${n}.png`,omitBackground:true});await p.close()};
await go('maitre_fond',fond,W,H,1.5);await go('maitre_dessus',dessus,W,H,1.5);await go('maitre_socle',socle,200,60,2);
for(const k in M)await go('maitre_'+k,motif(k),W,H,1);await b.close()})()
