# Crée les 12 sons des animations d'effets (sons originaux, rien d'emprunté).
# Le début de chaque son = le début de l'animation. Usage : python3 creer_sons.py dossier
import sys, wave
import numpy as np
SR = 44100
rng = np.random.default_rng(12)
dossier = sys.argv[1]

def T(d): return np.arange(int(d * SR)) / SR
def env(t, a, k): return np.minimum(1, t / a) * np.exp(-t / k)
def bosse(t, a, b, p=1.0):  # monte puis redescend entre a et b
    return np.sin(np.pi * np.clip((t - a) / (b - a), 0, 1)) ** p
def courbe(t, pts): return np.interp(t, [p[0] for p in pts], [p[1] for p in pts])
def osc(f, d=None, h=(1,)):  # f : nombre ou courbe ; h : force des harmoniques
    if d is not None: f = np.full(int(d * SR), float(f))
    ph = 2 * np.pi * np.cumsum(f) / SR
    return sum(a * np.sin(n * ph) * (n * f < 15000) for n, a in enumerate(h, 1) if a)
CARRE = tuple(1 / n if n % 2 else 0 for n in range(1, 16))
TRI = tuple((-1) ** ((n - 1) // 2) / n ** 2 if n % 2 else 0 for n in range(1, 10))
SCIE = tuple(1 / n for n in range(1, 16))
def filtre(x, fc, q=1.0, sortie="bp"):  # filtre dont la fréquence bouge
    fc = np.broadcast_to(np.asarray(fc, float), x.shape)
    g = np.tan(np.pi * np.minimum(fc, 18000) / SR); k = 1 / q
    a1 = 1 / (1 + g * (g + k)); a2 = g * a1; a3 = g * a2
    o = np.empty(len(x)); i1 = i2 = 0.0
    for i, (v0, b1, b2, b3) in enumerate(zip(x.tolist(), a1.tolist(), a2.tolist(), a3.tolist())):
        v3 = v0 - i2; v1 = b1 * i1 + b2 * v3; v2 = i2 + b2 * i1 + b3 * v3
        i1 = 2 * v1 - i1; i2 = 2 * v2 - i2
        o[i] = v1 * k if sortie == "bp" else v2
    return o
def bruit(n): return rng.normal(size=n)
def put(b, t, s, g=1.0):
    i = int(t * SR); n = min(len(s), len(b) - i)
    if n > 0: b[i:i + n] += g * s[:n]
def salle(x, d=0.5, g=0.18):  # petite réverbération
    t = T(d); r = bruit(len(t)) * np.exp(-t / (d / 5)); r[: int(.008 * SR)] = 0
    r /= np.sqrt(np.sum(r ** 2)); n = len(x) + len(r)
    return x + g * np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(r, n), n)[: len(x)]
def cloche(f, d=.6, k=.16):
    t = T(d); return env(t, .003, k) * (np.sin(2*np.pi*f*t) + .45*np.sin(2*np.pi*2*f*t)*np.exp(-t/.08) + .25*np.sin(2*np.pi*4.1*f*t)*np.exp(-t/.03))
def note(f, d=.16, h=TRI, k=None): t = T(d); return osc(f, d, h) * env(t, .004, k or d * .4)
def goutte(f, d=.09, haut=1.9):  # bulle
    t = T(d); return osc(f * (1 + (haut - 1) * t / d)) * env(t, .003, d * .32)
def coup(f=120, d=.22, brut=.4):  # choc sourd
    t = T(d); s = osc(f * (.55 + 1.3 * np.exp(-t / .025))) * env(t, .002, .06)
    return s + brut * filtre(bruit(len(t)), 1400, .7, "lp") * env(t, .001, .015)
def souffle(d, pts, q=1.4, p=1.5):  # passage d'air
    t = T(d); return filtre(bruit(len(t)), courbe(t, pts), q) * bosse(t, 0, d, p)
def ressort(d, f, prof, vit, k):  # « boing »
    t = T(d); return osc(f * (1 + prof * np.exp(-t / (k * .8)) * np.sin(2 * np.pi * vit * t)), h=(1, .4, .25, .1)) * env(t, .004, k)

def quand(v, a, b, duree):  # moment où l'animation adoucie atteint v (0 à 1)
    u = np.linspace(0, 1, 2001); return (a + (b - a) * np.interp(v, u * u * (3 - 2 * u), u)) * duree

def parasect():
    b = np.zeros(int(2.3 * SR)); mid = quand(120 / 180, .25, .9, 1.7)
    for i in range(9): # pattes d'insecte
        put(b, .04 + i * .042, note(1500 + 500 * (i % 2), .03, CARRE, .006), .22)
    put(b, .43, souffle(1.1, [(0, 350), (mid - .43, 1900), (1.1, 500)], 1.2), 1.1)
    for i, f in enumerate((1047, 1245, 1480, 1760, 1480, 2093)): put(b, .62 + i * .13 + rng.uniform(-.02, .02), cloche(f * 1.5, .4, .07), .16) # spores
    put(b, .43, note(311, .2), .55); put(b, mid, note(466, .2), .6)
    put(b, 1.5, coup(150, .2, .5), .8); put(b, 1.5, note(622, .4, TRI, .14), .7)
    return b
def roucarnage():
    b = np.zeros(int(2.5 * SR)); t = T(1.7)
    vent = filtre(bruit(len(t)), 500 + 1100 * bosse(t, 0, 1.6) + 160 * np.sin(2*np.pi*3.1*t), 1.1) + .5 * filtre(bruit(len(t)), 1300 + 900 * bosse(t, 0, 1.6), 9)
    put(b, .25, vent * bosse(t, 0, 1.7, 1.2), 1)
    for v in (120/540, 300/540, 480/540): # une aile à chaque passage devant
        m = quand(v, .2, .95, 1.9); put(b, m - .09, souffle(.2, [(0, 250), (.09, 1000), (.2, 250)], .8, 1), 1.7); put(b, m - .02, coup(95, .16, .2), .5)
    for d, f in ((.02, 1250), (.17, 1500)): # appel d'oiseau
        s = T(.15); put(b, d, osc(f * (1 + .5 * bosse(s, 0, .15)) , h=(1, .5, .3)) * bosse(s, 0, .15, .7), .35)
    put(b, 1.8, note(784, .35, TRI, .12), .5); put(b, 1.8, coup(140, .2, .4), .6)
    return b
def mew():
    b = np.zeros(int(2.7 * SR)); t = T(1.71)
    u = np.clip((t / 1.8 - .2) / .75, 0, 1)
    voix = osc((700 + 900 * u ** 1.3) * (1 + .03 * np.sin(2*np.pi*(6*t + 3*t*t))), h=(1, .25, .1))
    put(b, 0, voix * bosse(t, .25, 1.71, .8) * .35)
    g = (1047, 1319, 1568, 1976, 2349, 2637, 3136)
    for i in range(6): # une clochette à chaque demi-face, donc de plus en plus vite
        put(b, 1.8 * (.2 + .75 * ((i + .5) / 6) ** (1 / 1.5)), cloche(g[i], .5, .13), .5)
    for i, f in enumerate((2093, 2637, 3136, 4186)): put(b, 1.71 + i * .045, cloche(f, .8, .2), .5)
    return b
def metamorph():
    b = np.zeros(int(2.4 * SR)); t = T(.62)
    fond = osc(courbe(t, [(0, 420), (.55, 95), (.62, 90)]) * (1 + .09 * np.sin(2*np.pi*13*t)), h=(1, .6, .4, .25, .15))
    put(b, .3, filtre(fond, courbe(t, [(0, 1800), (.6, 300)]), 2.5, "lp") * bosse(t, 0, .62, .5), .55)
    for i in range(9): put(b, .34 + i * .062, goutte(rng.uniform(260, 620) * (1 - .05 * i), .08), .4)
    t = T(1.2) # même rebond que l'image
    r = osc(270 * 2 ** (.9 * (1 - np.exp(-6 * t / .9) * np.cos(11 * t / .9))), h=(1, .45, .3, .12)) * env(t, .01, .3)
    put(b, .9, r, .8); put(b, .9, goutte(300, .14, 3), .6); put(b, 1.42, goutte(900, .07), .3)
    return b
def porygon():
    b = np.zeros(int(2.1 * SR))
    for i, f in enumerate((880, 880)): put(b, .04 + i * .11, note(f, .06, CARRE, .03), .35)
    for i in range(12): # un parasite par saut d'image
        f = (1760, 440, 2637, 659, 1319, 3520, 330, 1976)[i % 8]; d = .072; t = T(d)
        s = osc(f * (1 + .5 * (np.floor(t * 55) % 2)), h=CARRE) * np.minimum(1, (d - t) / .004)
        if i % 3 == 1: s = .9 * np.repeat(bruit(len(t) // 9 + 1), 9)[: len(t)] * np.minimum(1, (d - t) / .004)
        put(b, .32 + i * .08, np.round(s * 5) / 5, .3)
    for i, f in enumerate((1047, 1568, 2093)): put(b, 1.31 + i * .07, note(f, .3 if i == 2 else .08, CARRE, .09), .4)
    return filtre(b, 7500, .7, "lp")
def flagadoss():
    b = np.zeros(int(2.9 * SR))
    for i, f in enumerate((523, 392, 440, 330)): put(b, .05 + i * .30, cloche(f, .6, .2), .5) # berceuse
    t = T(.8) # bâillement
    y = osc(courbe(t, [(0, 210), (.22, 330), (.8, 150)]) * (1 + .012 * np.sin(2*np.pi*5*t)), h=SCIE)
    f1 = courbe(t, [(0, 350), (.25, 850), (.8, 330)])
    put(b, .88, (filtre(y, f1, 5) + .6 * filtre(y, f1 * 1.7 + 300, 6)) * bosse(t, 0, .8, .7), 1.5)
    for i, f in enumerate((784, 1047, 1319)): put(b, 1.87 + i * .075, cloche(f, .8, .2), .75) # réveil
    return b
def lippoutou():
    b = np.zeros(int(2.5 * SR)); t = T(.82)
    put(b, .28, osc(courbe(t, [(0, 392), (.82, 1175)]) * (1 + .025 * np.sin(2*np.pi*7*t)), h=(1, .3, .12)) * bosse(t, 0, .82, .8), .4)
    t = T(.07) # le baiser : aspiration puis « smack »
    put(b, .99, filtre(bruit(len(t)), courbe(t, [(0, 1500), (.07, 4200)]), 4) * (t / .07) ** 2, 1.6)
    put(b, 1.062, goutte(750, .06, 2.6), 1.1); put(b, 1.062, filtre(bruit(int(.03*SR)), 3000, 1.2) * env(T(.03), .001, .006), 1.5)
    for m in (1.15, 1.58): # deux battements de cœur, comme l'image
        put(b, m - .03, coup(105, .2, .12), 1.1); put(b, m + .13, coup(85, .2, .1), .75)
    for m, f in ((1.15, 1175), (1.29, 1480), (1.58, 1760), (1.72, 2349)): put(b, m, cloche(f, .6, .14), .3)
    return b
def rapasdepic():
    b = np.zeros(int(2.0 * SR)); t = T(.34)
    cri = osc(courbe(t, [(0, 1500), (.07, 2300), (.34, 1250)]) * (1 + .05 * np.sin(2*np.pi*38*t)), h=(1, .6, .5, .3, .2))
    put(b, .0, cri * bosse(t, 0, .34, .6), .38)
    t = T(.63); u = t / .63 # piqué
    put(b, .3, filtre(bruit(len(t)), 600 + 3800 * u ** 1.5, 2.2) * u ** 1.6, 1.8)
    put(b, .3, osc(2600 - 1700 * u ** 1.4) * u * np.minimum(1, (.63 - t) / .01), .22)
    put(b, .93, coup(110, .35, 1.1), 1.7)
    for i in range(3): put(b, 1.05 + i * .114, coup(170 - 20 * i, .12, .3), .5 * .55 ** i)
    return b
def arbok():
    b = np.zeros(int(2.5 * SR)); t = T(.95) # sifflement et bruit de sonnette
    s = filtre(bruit(len(t)), 5200 + 900 * np.sin(2*np.pi*1.6*t), 1.6)
    put(b, 0, s * (.55 + .45 * np.sign(np.sin(2*np.pi*27*t))) * courbe(t, [(0, 0), (.12, .6), (.7, 1), (.84, 1.2), (.95, 0)]), .75)
    put(b, .84, souffle(.2, [(0, 500), (.2, 2600)], 1.2), 1.2)
    for m, f in ((1.03, 1), (1.075, .8)): # les crocs
        x = T(.05); put(b, m, (filtre(bruit(len(x)), 2400 * f, 2) * 2 + osc(900 * f, .05, CARRE) * .4) * env(x, .001, .009), 1.3)
    put(b, 1.05, coup(130, .25, .6), 1.2)
    for i, f in enumerate((622, 554, 466, 370)): put(b, 1.2 + i * .13, note(f, .13 if i < 3 else .4, CARRE, .07 if i < 3 else .15), .33) # niveaux perdus
    for i in range(5): put(b, 1.25 + i * .12, goutte(rng.uniform(200, 340), .1), .4)
    return b
def tentacruel():
    b = np.zeros(int(2.3 * SR)); t = T(1.17)
    put(b, .27, filtre(bruit(len(t)), courbe(t, [(0, 260), (1.17, 1300)]), 1.6) * bosse(t, 0, 1.17, .7) * (.7 + .3 * np.sin(2*np.pi*6*t)), .8)
    s = osc(courbe(t, [(0, 110), (1.17, 420)]) * (1 + .11 * np.sin(2*np.pi*7.2*t)), h=(1, .5, .35, .2)) # tentacule qui tire
    put(b, .27, s * bosse(t, 0, 1.17, .6), .42)
    for i in range(15): put(b, .1 + i * .088, goutte(rng.uniform(300, 600) + 45 * i, rng.uniform(.06, .1)), rng.uniform(.25, .5))
    x = T(.4); put(b, 1.44, filtre(bruit(len(x)), courbe(x, [(0, 3500), (.4, 900)]), .8) * env(x, .004, .09), .9) # éclaboussure
    put(b, 1.44, goutte(420, .16, 3), 1.1)
    return b
def akwakwak():
    b = np.zeros(int(2.7 * SR)); t = T(1.6); leve = bosse(t, .0, 1.5, .7)
    f = 330 + 240 * leve; m = 2 * np.pi * np.cumsum(f * 1.41) / SR
    s = np.sin(2*np.pi*np.cumsum(f)/SR + (1.2 + 2.2 * leve) * np.sin(m)) # onde psychique
    put(b, .28, s * leve * (.6 + .4 * np.sin(2*np.pi*(5*t + 3*t*t))), .5)
    put(b, .28, osc(f * 2.01 + 14 * np.sin(2*np.pi*6*t)) * leve, .16)
    for i in range(3): put(b, .06 + i * .12, note(196 * (1 + .06 * i), .1, CARRE, .04), .3) # la migraine
    put(b, .4, souffle(1.1, [(0, 500), (.55, 1700), (1.1, 500)], 3), .8)
    for i, g in enumerate((988, 1480, 1976)): put(b, 1.62 + i * .05, cloche(g, .9, .2), .5)
    return b
def kangourex():
    b = np.zeros(int(2.1 * SR))
    for m, h in ((.17, 1), (.72, 1.19)): # deux sauts
        put(b, m, coup(170, .12, .4), .6); put(b, m, ressort(.42, 330 * h, .28, 9, .13), .7)
        t = T(.3); put(b, m + .02, osc(courbe(t, [(0, 520 * h), (.15, 1050 * h), (.3, 700 * h)])) * bosse(t, 0, .3), .3)
    put(b, 1.21, souffle(.12, [(0, 700), (.12, 1900)], 1.5, 1), .8) # dans la poche
    put(b, 1.275, goutte(380, .1, 2.6), 1.1); put(b, 1.28, coup(95, .25, .3), 1)
    for i, f in enumerate((1047, 1319)): put(b, 1.42 + i * .09, note(f, .3, TRI, .1), .6)
    return b

for f in (parasect, roucarnage, mew, metamorph, porygon, flagadoss, lippoutou, rapasdepic, arbok, tentacruel, akwakwak, kangourex):
    x = f()
    x = salle(x, .5, {"mew": .35, "akwakwak": .35, "flagadoss": .3, "porygon": .05}.get(f.__name__, .16))
    x = x - np.mean(x)
    lo, hi = .3, 60.0 # volume moyen visé -18,5 dB, crête -6 dB au plus
    x /= np.max(np.abs(x)); pic = 10 ** (-6 / 20); actif = np.abs(x) > .01
    for _ in range(40):
        g = (lo * hi) ** .5; y = np.tanh(g * x); y *= pic / np.max(np.abs(y))
        if 20 * np.log10(np.sqrt(np.mean(y ** 2))) < -18.5: lo = g
        else: hi = g
    g = min(g, 2.5); y = np.tanh(g * x); y *= pic / np.max(np.abs(y))
    n = int(.12 * SR); y[-n:] *= np.linspace(1, 0, n) ** 2; y[:30] *= np.linspace(0, 1, 30)
    with wave.open(f"{dossier}/effet_{f.__name__}.wav", "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32767).astype("<i2").tobytes())
    print(f"{f.__name__:11s} {len(y)/SR:.2f} s  moy {20*np.log10(np.sqrt(np.mean(y**2))):.1f} dB  pousse {g:.2f}")
