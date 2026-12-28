# Remix « combat » de Lavanville (musique fournie par Habib) : 160 à la minute,
# batterie, basse et guitare synthétiques calées sur la musique d'origine.
import numpy as np,wave,subprocess,sys
SR=44100;rng=np.random.default_rng(3);O='/tmp/lav/'
w=wave.open(O+'o.wav');x=np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2)/32768.
m=x.mean(1);a0=int(38.278*SR);seg=m[a0:a0+8*SR];n=2**20
R=np.fft.irfft(np.fft.rfft(m[a0+int(38*SR)-2000:a0+int(38*SR)+9*SR],n)*np.conj(np.fft.rfft(seg,n)),n)[:SR]
L=(int(38*SR)-2000+int(np.argmax(R)))/SR;P=L/80
print('boucle',L,'temps',P,60/P,'ressemblance',R.max()/np.sum(seg**2))
# calage du premier temps : attaque la plus nette autour de 38,278
e=np.convolve(m[a0-3000:a0+3000]**2,np.ones(200)/200,'same');d=e[200:]-e[:-200];t0=(a0-3000+int(np.argmax(d)))/SR;print('premier temps',t0)
t0+=.040  # l'attaque réelle des notes, mesurée sur 80 temps
BPM=160;B=60/BPM;Q=P/B;BARS=40;AIGU=sys.argv[1:]==['aigu'];INTRO=2;   # « aigu » : rire aigu, sinon rire grave
N0=int(round(BARS*4*B*SR));N=N0+int(round(INTRO*4*B*SR));y=np.zeros((N,2))
# --- la musique d'origine, accélérée sans changer les notes
pre=1.0;s=x[int((t0-pre)*SR):int((t0+L+2)*SR)]
def ecrit(f,z):
    w=wave.open(f,'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(z,-1,1)*32767).astype('<i2').tobytes());w.close()
ecrit(O+'s.wav',s)
filtre='rubberband=tempo=%.6f:transients=crisp'
subprocess.run(['ffmpeg','-v','error','-y','-i',O+'s.wav','-af',(filtre%Q)+',highpass=f=170',O+'t.wav'],check=True)
w=wave.open(O+'t.wav');t=np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2)/32768.
i=int(pre/Q*SR);H=N0//2;o=t[i:i+H].copy();f=int(.012*SR);r=np.linspace(0,1,f)[:,None];o2=o.copy();o2[:f]=o[:f]*r+t[i+H:i+H+f]*(1-r)
o[:f]*=r   # la musique entre net après la fanfare
g=int(.12*SR);q=np.zeros((N-N0,2));q[:g]=t[i+H:i+H+g]*np.linspace(1,0,g)[:,None]**2
orig=np.concatenate([o,o2,q])
# --- outils
def put(b,tt,s,g=1,pan=0.):
    k=(int(tt*SR)+np.arange(len(s)))%N; b[k,0]+=g*s*(1-max(0,pan)); b[k,1]+=g*s*(1+min(0,pan))
def T(d): return np.arange(int(d*SR))/SR
def hz(mi): return 440*2**((mi-69)/12)
def scie(f,d,nh=24,det=0): t=T(d);f=f*2**(det/1200);return sum(np.sin(2*np.pi*f*k*t+k*.3)/k for k in range(1,nh) if f*k<15000)
def carre(f,d,duty=.25): t=T(d);return sum(np.sin(np.pi*k*duty)*np.cos(2*np.pi*f*k*t)/k for k in range(1,18) if f*k<15000)
def env(s,a,k,rel=.01): t=np.arange(len(s))/SR;e=np.minimum(1,t/a)*np.exp(-t/k);z=int(rel*SR);e[-z:]*=np.linspace(1,0,z);return s*e
def band(s,lo,hi): F=np.fft.rfft(s);q=np.fft.rfftfreq(len(s),1/SR);return np.fft.irfft(F/(1+(q/hi)**4)*((q/lo)**4/(1+(q/lo)**4)),len(s))
t=T(.32);kick=np.sin(2*np.pi*(48*t+ 150*.022*(1-np.exp(-t/.022))*1.0))*np.exp(-t/.10)+.5*band(rng.normal(size=len(t)),1500,7000)*np.exp(-t/.004)
t=T(.26);snare=.7*np.sin(2*np.pi*(185*t+2*(1-np.exp(-t/.02))))*np.exp(-t/.055)+.75*band(rng.normal(size=len(t)),900,9500)*np.exp(-t/.075)
t=T(.06);hat=band(rng.normal(size=len(t)),7000,15000)*np.exp(-t/.014)
t=T(.25);ohat=band(rng.normal(size=len(t)),6500,15000)*np.exp(-t/.075)
t=T(1.8);crash=band(rng.normal(size=len(t)),3500,14000)*np.exp(-t/.5)
def tom(f): t=T(.25);return np.sin(2*np.pi*(f*t+f*.02*(1-np.exp(-t/.03))))*np.exp(-t/.09)
dr=np.zeros((N,2));ba=np.zeros((N,2));gt=np.zeros((N,2));ar=np.zeros((N,2));ld=np.zeros((N,2));side=np.ones(N)
def KICK(tt,g=1):
    put(dr,tt,kick,.95*g);k=(int(tt*SR)+np.arange(int(.14*SR)))%N;side[k]=np.minimum(side[k],1-.35*np.exp(-np.arange(len(k))/SR/.05))
RAC=[[40]*4,[38]*4,[36]*4,[40,36,35,40]]   # mi, ré, do, puis mi-do-si-mi (par temps)
OST=[84,91,95,90]                           # do sol si fa# : le motif de Lavanville
cachesG={}
def guitare(rac,d,quinte,mute):
    c=(rac,round(d,3),quinte,mute)
    if c not in cachesG:
        z=0
        for det in(-7,7): z=z+scie(hz(rac),d,40,det)+(scie(hz(rac+7),d,30,det) if quinte else 0)+.7*scie(hz(rac+12),d,24,det)
        z=np.tanh(1.6*z);z=band(z,110,3800 if not mute else 2200);cachesG[c]=env(z,.003,.07 if mute else .6,.015)
    return cachesG[c]
for bar in range(BARS):
    sec=bar//20;ph=bar%4;pause=bar in(20,21,22,23);fin=ph==3;tb=bar*4*B
    for q in range(4):
        tt=tb+q*B;rac=RAC[ph][q]
        # batterie
        if pause:
            if q==0: KICK(tt)
            if q==2: put(dr,tt,snare,.6)
            put(dr,tt,hat,.25,.3)
            if bar==23:                       # montée de caisse claire
                for k in range(4): put(dr,tt+k*B/4,snare,.18+.12*q+.02*k)
        else:
            if q in(0,2): KICK(tt)
            if q==1 or(q==3 and sec): KICK(tt+B/2,.8)
            if q in(1,3): put(dr,tt,snare,.85)
            for k in range(4 if sec else 2): put(dr,tt+k*B/(4 if sec else 2),hat,(.34 if k==0 else .2),.3)
            if q==3 and not fin: put(dr,tt+B/2,ohat,.28,.3)
            if fin and q==3 and bar%8==7:
                for k,f in enumerate((190,150,120,95)): put(dr,tt+k*B/4,tom(f),.8,-.4+.25*k)
        if q==0 and bar%4==0 and not pause: put(dr,tt,crash,.42,-.3)
        # basse : galop en croches et doubles
        for k,g in((0,1),(2,.8),(3,.75)) if not pause else((0,1),):
            d=B/4*(1.6 if k==0 else .9) if not pause else B*.9;oc=12 if(k==3 and not fin) else 0
            put(ba,tt+k*B/4,env(np.tanh(1.3*carre(hz(rac+oc),d,.5)+1.1*np.sin(2*np.pi*hz(rac+oc)*T(d))),.003,.25),g*.42)
        # guitare
        if pause:
            if q==0: put(gt,tt,guitare(rac+12,B*3.6,not fin,False),.16)
        elif fin: 
            for pan,dt in((-.7,0),(.7,.008)): put(gt,tt+dt,guitare(rac+12,B*.85,False,False),.2,pan)
        else:
            for pan,dt in((-.7,0),(.7,.008)):
                for k in(0,2,3): put(gt,tt+dt+k*B/4,guitare(rac+12,B/4*.95,True,True),.2 if k else .26,pan)
                if q==0: put(gt,tt+dt,guitare(rac+12,B*1.4,True,False),.17,pan)
        # le motif de Lavanville, doublé en croches (même note sur le temps)
        no={7:[84,89,95,89],15:[84,89,95,89],11:[84,91,95,91]}.get(bar%20,OST)[q]   # variantes relevées dans l'original
        put(ar,tt,env(carre(hz(no-12),B*.5,.25),.002,.10),.15,.35);put(ar,tt+B/2,env(carre(hz(no-24),B*.45,.25),.002,.08),.11,-.35)
        # 2e passage : accords rapides
        if sec and not pause and not fin:
            tri=[[64,67,71,76],[62,66,69,74],[60,64,67,72]][ph]
            for k in range(4): put(ld,tt+k*B/4,env(carre(hz(tri[(k+q)%4]),B/4*.9,.125),.002,.06),.10,.5 if k%2 else -.5)
# --- ouverture : dégringolade de 2,25 s + alarme (par-dessus, ou à la suite avec « long ») (écrite après la boucle puis ramenée au début)
br=np.zeros((N,2));fl=np.zeros((N,2));T0=BARS*4*B;S=B/4
def cuivre(mi,d,force=1.):
    t=T(d);z=0
    for det in(-9,0,8):
        f0=hz(mi)*2**(det/1200)
        for k in range(1,16):
            if f0*k<11000: z=z+np.sin(2*np.pi*f0*k*t+k*det)/k*np.exp(-(k-1)*.16/force)*np.minimum(1,t/(.006+.0025*k))
    e=(.72+.28*np.exp(-t/.09));z=z*e;a=int(.03*SR);z[-a:]*=np.linspace(1,0,a);return np.tanh(.8*z)
def timb(mi,g=1): t=T(.7);return g*(np.sin(2*np.pi*(hz(mi)*t+.5*(1-np.exp(-t/.02))))*np.exp(-t/.22)+.2*band(rng.normal(size=len(t)),200,2500)*np.exp(-t/.012))
# mesures 1 et 2 : dégringolade très rapide, l'effet « agression »
for k in range(24):
    haut=88-k//2;note=haut if k%2==0 else haut-(6 if k%4==1 else 3);g=.75+.25*k/31
    for pan,oc,am in((-.35,0,1),(.35,-12,.8)):
        put(fl,T0+k*S,env(.6*scie(hz(note+oc),S*.95,16)+.6*carre(hz(note+oc),S*.95,.25),.002,.12),g*am*(1.25 if k%4==0 else 1),pan)
    put(dr,T0+k*S,snare,.12+.45*(k/31)**1.5)
for j,(mi,d) in enumerate(((52,4),(53,2))):    # cuivres graves qui montent dessous
    tt=T0+[0,4,6,7][j]*B
    for iv in(0,7,12): put(br,tt,cuivre(mi+iv,d*B*.95,.7),.30,(-.3,0,.3)[iv//6 if iv<12 else 2])
for q in(0,2,4,5): put(ba,T0+q*B,timb(40),.8)
KICK(T0);put(dr,T0,crash,.5,.2);KICK(T0+4*B)
# --- le fantôme : rire (voix de synthèse), cloche funèbre et chœur
gh=np.zeros((N,2));clo=np.zeros((N,2));cho=np.zeros((N,2))
rn=np.random.default_rng(13)
def reverb(b,duree,g):
    k=T(duree*1.6);ir=rn.normal(size=(len(k),2))*np.exp(-k*6.9/duree)[:,None]*np.minimum(1,k/.02)[:,None]
    for c in(0,1): ir[:,c]=band(ir[:,c],250,4200)
    ir/=np.sqrt((ir**2).sum(0));z=np.zeros_like(b)
    for c in(0,1): z[:,c]=np.fft.irfft(np.fft.rfft(b[:,c])*np.fft.rfft(ir[:,c],len(b)),len(b))   # boucle avec le morceau
    return b+g*np.roll(z,int(.05*SR),0)
def formants(z,fs):
    F=np.fft.rfft(z);q=np.fft.rfftfreq(len(z),1/SR);return np.fft.irfft(F*(sum(a/(1+((q-f0)/bw)**2) for f0,bw,a in fs)+.01),len(z))
VOIX=((780,90,1.),(1250,110,.75),(2650,170,.45),(3600,250,.25))
def voix(f1,f2,d,souffle,vib=0,ech=1.):
    """une syllabe « ha » : un souffle, puis la voix qui descend de f1 à f2 (en Hz)"""
    n=int((souffle+d)*SR);t=np.arange(n)/SR;u=np.clip((t-souffle)/d,0,1)
    f=f1*(f2/f1)**u*(1+vib*np.sin(2*np.pi*6.5*t)+.006*np.interp(t,np.arange(0,2,.012),rn.normal(size=167)));p=2*np.pi*np.cumsum(f)/SR
    v=sum(np.sin(k*p+.2*k*k)/k**1.15 for k in range(1,int(6500/f1)));v=v+.35*sum(np.sin((k+.5)*p)/(k+.5)**1.2 for k in range(0,12))   # demi-octave : voix rauque
    ev=np.clip((t-souffle)/.018,0,1)*np.clip((souffle+d-t)/(.35*d),0,1)
    b=rn.normal(size=n)*(np.clip(t/.015,0,1)*np.exp(-np.maximum(0,t-souffle)/.03)*.55+.05*ev)
    return formants(v*ev+b,[(a*ech,b_*ech,c) for a,b_,c in VOIX])
def rire(b,tt,g,pas,h,ech,hauteurs,bas,dlast):
    for k,(a,c) in enumerate(hauteurs):
        dern=k==len(hauteurs)-1;d=dlast if dern else pas*.56;m=.8+.2*(k in(1,2))
        q=tt+k*pas*(1+.03*k);c=c*(.72 if dern else 1)
        put(b,q,voix(a*h,c*h,d,.03,.035 if dern else 0,ech),g*m,-.35+.1*k)
        put(b,q+.012,voix(a*h*bas,c*h*bas,d*1.1,.03,.03 if dern else 0,ech*.88),g*m*.8,.35-.1*k)
def cloche(tt,g,f=82.41):
    t=T(3.2)
    z=sum(a*np.sin(2*np.pi*f*q*t+j)*np.exp(-t/k) for j,(q,a,k) in enumerate(((1,.6,1.5),(2,1,1.1),(2.008,.5,1.1),(2.4,.8,.8),(3,.45,.6),(4,.6,.5),(5.33,.3,.3),(6.7,.2,.2),(8.2,.12,.12))))
    z=z*np.minimum(1,t/.002);z[-4410:]*=np.linspace(1,0,4410);put(clo,tt,z,g)
def choeur(tt,d,notes,g):
    t=T(d);e=np.minimum(1,t/(d*.75))**1.5*np.minimum(1,(d-t)/.12)
    for j,mi in enumerate(notes):
        for det in(-11,9):
            p=2*np.pi*np.cumsum(hz(mi)*2**(det/1200)*(1+.007*np.sin(2*np.pi*(5+.3*j)*t+j+det)))/SR
            put(cho,tt,formants(sum(np.sin(k*p+k*det)/k for k in range(1,14)),((420,90,1),(820,110,.6),(2500,250,.12)))*e,g,det/18)
cloche(T0,.8);cloche(T0+6*B,1.);cloche(20*4*B,.8);cloche(22*4*B,.7)
# volée de cloches d'église, à la place de l'alarme : si, fa, mi... comme un tocsin
vol=np.zeros((N,2))
def eglise(tt,mi,g,pan):
    t=T(2.6);f=hz(mi)/2   # la note entendue est celle du 2e son partiel, une octave au-dessus du bourdon
    z=sum(a*np.sin(2*np.pi*f*q*t*(1+w)+j)*np.exp(-t/k) for j,(q,a,k) in enumerate(((1,.45,1.6),(2,1,1.),(2.4,.75,.8),(3,.5,.55),(4,.85,.6),(5.02,.3,.3),(6.0,.4,.3),(8.1,.3,.2),(10.6,.2,.12),(13.2,.12,.07))) for w in(0,.0015))
    z+=.8*band(rng.normal(size=len(t)),2000,7000)*np.exp(-t/.006)          # le battant qui frappe
    z*=np.minimum(1,t/.0015);z[-4410:]*=np.linspace(1,0,4410);put(vol,tt,z,g,pan)
for q,mi,g in((1,71,.7),(2,65,.8),(3,71,.9),(3.5,64,.7),(4,65,1.),(4.5,71,.8),(5,64,1.),(5.5,65,.7),(6,59,.7)): eglise(T0+q*B,mi,g,.45 if mi==71 else -.45 if mi==65 else 0)
choeur(T0,6*B,(64,67,70,75),1.)                    # accord diminué : malaise
if AIGU: rire(gh,T0+4.75*B,1.,.125,1.45,1.18,[(400,345),(450,350),(430,325),(400,300),(365,270),(330,240),(300,210)],.75,.45)
else: rire(gh,T0+4.5*B,1.,.185,.52,.86,[(400,330),(430,335),(400,300),(365,265),(330,235),(300,190)],.5,.5)
t=T(1.6*B);put(dr,T0+6.4*B,band(rng.normal(size=len(t)),2500,12000)*(t/t[-1])**3,.45)   # cymbale à l'envers
def echo(b,d,g): z=b.copy();z+=g*np.roll(b,int(d*SR),0)[:,::-1];z+=g*g*np.roll(b,int(2*d*SR),0);return z
def rms(b): return np.sqrt(np.mean(b**2))
def niv(b,db): return b*10**(db/20)/rms(b)
BRG,FLG,ALG=.61,.205,.24
GHG,CLG,CHG=1.,.1,.1
RIRE=False   # Habib, 28/12 : plus de rire
GHG=RIRE*(.25 if AIGU else .20)/np.sqrt(np.mean(gh[int((T0+6*B)*SR):int((T0+7.5*B)*SR)]**2));CLG=.13/np.sqrt(np.mean(clo[int((T0+6*B)*SR):int((T0+7*B)*SR)]**2));CHG=.09/np.sqrt(np.mean(cho[int((T0+3*B)*SR):int((T0+6*B)*SR)]**2))
VOG=.20/np.sqrt(np.mean(vol[int((T0+3*B)*SR):int((T0+6*B)*SR)]**2))
mus=niv(orig,-17)+niv(ba,-19.5)+niv(gt,-22.5)+niv(echo(ar,B*.75,.35),-26)+niv(ld,-32)+br*BRG+reverb(gh,2.2,.26)*GHG+reverb(clo,2.5,.3)*CLG+cho*CHG+echo(fl,S*3,.25)*FLG+reverb(vol,2.2,.3)*VOG
y=mus*side[:,None]+niv(dr,-17.5)
y=y/np.sqrt(np.mean(y**2))*10**(-15/20)
g=1.25;y=np.tanh(y*g)/g;pic=np.abs(y).max();y*=min(1,.89/pic)
y=np.roll(y,N-N0,0)   # la fanfare passe au début
ecrit(O+'remix.wav',y)
ecrit(O+'al.wav',np.roll(vol*VOG,N-N0,0));ecrit(O+'fl.wav',np.roll(fl*FLG,N-N0,0))
ecrit(O+'gh.wav',np.roll(reverb(gh,2.2,.26)*GHG,N-N0,0)*.7)
for nn,bb in(('cloches',vol),('dégringolade',fl)): print(nn,round(20*np.log10(rms(bb)),1))
ecrit(O+'orig160.wav',orig[:H]*.8)
ecrit(O+'boucle_test.wav',np.concatenate([y[-4*SR:],y[:4*SR]]))
for nom,b in(('orig',orig),('basse',ba),('guitare',gt),('motif',ar),('batterie',dr)): print(nom,round(20*np.log10(rms(b)),1))
print('durée',N/SR,'saut à la boucle',np.abs(y[0]-y[-1]).max(),'écart type entre échantillons',np.abs(np.diff(y,axis=0)).std())
