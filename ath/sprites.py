# Icônes à sprites (24/12) : python3 sprites.py <dossier pokesprite-images/package> <dossier des sprites de Habib>
# Sprites d'objets : pokesprite-images (npm, 2.7.0). Sac : la carte « Sac » de Habib. Incidents : ses 3 sprites.
import sys,os
from PIL import Image,ImageDraw,ImageFilter,ImageChops
P,H=sys.argv[1]+'/items/',sys.argv[2]+'/'; ICI=os.path.dirname(os.path.abspath(__file__))+'/'
S=dict(corde='other-item/escape-rope',bottes='hold-item/heavy-duty-boots',epee='key-item/rusted-sword',ball='ball/poke',superball='ball/great',hyperball='ball/ultra',
 safariball='ball/safari',masterball='ball/master',attaque='battle-item/x-attack',defense='battle-item/x-defense',vitesse='battle-item/x-speed',special='battle-item/x-sp-atk',precision='battle-item/x-accuracy',
 lettre='key-item/letter',piece='hold-item/amulet-coin',caisse='key-item/coin-case',badge='key-item/surge-badge',couronne='hold-item/kings-rock',carton='hold-item/red-card',journal='key-item/journal',
 potion='medicine/potion',superpotion='medicine/super-potion',hyperpotion='medicine/hyper-potion',potionmax='medicine/max-potion',guerison='medicine/full-restore',rappel='medicine/revive',rappelmax='medicine/max-revive',
 repousse='other-item/repel',superrepousse='other-item/super-repel',maxrepousse='other-item/max-repel',bonbon='medicine/rare-candy',multiexp='key-item/exp-share',bicyclette='key-item/bicycle',
 cherchobjet='key-item/dowsing-machine',scope='key-item/silph-scope-gen3',canne='key-item/old-rod',supercanne='key-item/super-rod',megacanne='key-item/good-rod',pepite='valuable-item/nugget',pc='key-item/pokemon-box-link',
 kanto='key-item/town-map',pierrefeu='evo-item/fire-stone',pierreeau='evo-item/water-stone',pierrefoudre='evo-item/thunder-stone',pierreplante='evo-item/leaf-stone',pierrelune='evo-item/moon-stone')
def trouve(p):
    if os.path.exists(P+p+'.png'): return P+p+'.png'
    b=os.path.basename(p)+'.png'
    for d,_,f in os.walk(P):
        if b in f: return d+'/'+b
    raise SystemExit('absent '+p)
def objet(p):
    im=Image.open(p).convert('RGBA'); im=im.crop(im.getbbox()); n=Image.new('RGBA',(im.width+2,im.height+2)); n.paste(im,(1,1))
    a=n.getchannel('A').point(lambda v:255 if v>90 else 0); g=a
    for d in((1,0),(-1,0),(0,1),(0,-1)): g=ImageChops.lighter(g,ImageChops.offset(a,*d))
    o=Image.new('RGBA',n.size,(24,24,28,255)); o.putalpha(g); o.alpha_composite(n); return o
def sac():
    im=Image.open(ICI+'/../cartes_ui/cartes/Sac.jpg' if os.path.exists(ICI+'/../cartes_ui') else '/home/user/pokemon-tts-sons/cartes_ui/cartes/Sac.jpg').convert('RGB').crop((95,125,405,450))
    m=im.copy(); 
    for c in((0,0),(m.width-1,0),(0,m.height-1),(m.width-1,m.height-1),(m.width//2,2)): ImageDraw.floodfill(m,c,(255,0,255),thresh=70)
    a=Image.new('L',im.size,255); a.putdata([0 if (r>240 and g<30 and b>240) else 255 for r,g,b in m.getdata()])
    im=im.convert('RGBA'); im.putalpha(a.filter(ImageFilter.MinFilter(3))); return im.crop(im.getbbox())
def pose(sp,disque,T=160,part=.70,pixel=True):
    b=Image.new('RGBA',(T*2,T*2)); 
    if disque: ImageDraw.Draw(b).ellipse((2,2,T*2-3,T*2-3),fill=disque)
    b=b.resize((T,T),Image.LANCZOS); k=T*part/max(sp.size); 
    if pixel: g=sp.resize((sp.width*8,sp.height*8),0); sp=g.resize((round(sp.width*k),round(sp.height*k)),Image.LANCZOS)
    else: sp=sp.resize((round(sp.width*k),round(sp.height*k)),Image.LANCZOS)
    b.alpha_composite(sp,((T-sp.width)//2,(T-sp.height)//2)); return b
SP={k:objet(trouve(v)) for k,v in S.items()}; SP['sac']=sac()
for k in('Malediction','Interruption','Mesaventure'):
    im=Image.open(H+k+'.png').convert('RGBA'); SP[k.lower()]=im.crop(im.getbbox())
B='#F4F4F7'
for k,v in SP.items(): pose(v,B,pixel=k!='sac',part=.66 if k in('sac','corde','epee','lettre') else .62).save(ICI+f'sp_{k}.png')
de=Image.open(ICI+'de_5.png').convert('RGBA'); pose(de.rotate(-12,expand=True,resample=Image.BICUBIC),'#EE4B4B',pixel=False,part=.68).save(ICI+'sp_de.png')
j=Image.open(H+'jeton_echange.png').convert('RGBA'); j=j.crop(j.getbbox()); pose(j,B,pixel=False,part=.8).save(ICI+'sp_echange.png')
# pioche : deux cartes et une Ball
c=Image.new('RGBA',(200,200)); 
for ang,dx in((14,-22),(-8,22)):
    k=Image.new('RGBA',(200,200)); d=ImageDraw.Draw(k); d.rounded_rectangle((50,30,150,170),14,fill='#26262B'); d.rounded_rectangle((57,37,143,163),9,fill='#fff'); k=k.rotate(ang,resample=Image.BICUBIC)
    c.alpha_composite(Image.fromarray(__import__('numpy').roll(__import__('numpy').array(k),dx,1)))
ba=SP['ball'].resize((SP['ball'].width*8,SP['ball'].height*8),0).resize((74,74),Image.LANCZOS); c.alpha_composite(ba,(84,63)); pose(c.crop(c.getbbox()),'#F4F4F7',pixel=False,part=.72).save(ICI+'sp_pioche.png')
# grands ronds de l'Inventaire
for n,(k,col) in dict(pokemon=('ball','#EE4B4B'),objets=('sac','#3DB86B'),incident=('malediction','#8C62D8'),rares=('masterball','#F5B51B')).items(): pose(SP[k],col,T=240,part=.6,pixel=k!='sac').save(ICI+f'spi_{n}.png')
