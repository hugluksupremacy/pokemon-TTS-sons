"""Remix « combat » en boucle d'une minute : Super Mario Bros., Hyrule Field, générique Pokémon.

Usage : python3 remix.py mario|zelda|pokemon original.wav dossier_de_sortie
(WAV 44,1 kHz stéréo ; il faut numpy et ffmpeg avec rubberband)
Même recette que le remix Team Rocket : l'original est accéléré sans changer les notes, on n'en
garde que les moments forts, puis on ajoute batterie, basse et guitares sur ses accords.
Pas de petites notes aiguës rapides : Habib les a refusées (bruit métallique, 28/12).
"""
import subprocess
import sys
import wave

import numpy as np

SR = 44100
NOM, SOURCE, SORTIE = sys.argv[1], sys.argv[2], sys.argv[3].rstrip('/') + '/'

# extraits : (début dans l'original en s, durée d'un temps en s, accords). Un accord par mesure, ou plusieurs
# séparés par « / » (« Bb*3/C*3/D*2 » = durées en croches, 8 par mesure ; sinon parts égales). m = mineur, o = note seule (harmonie trop tendue pour une quinte), sinon majeur.
# Début None = entrée de combat jouée par les instruments seuls.
# force : 1 = appui normal, 2 = batterie plus chargée.
MP, MT = .31014, .3220
PP, PT = .413697, 3.562
MARIO_B = 'C F C C C F Ab/Bb C '
MARIO_D = 'C F Dm/G C C F Dm/G C '
CADENCE = 'Bb*3/C*3/D*2 '
POKE_A = 'Gm Dm*5/F*2/G*1 G F*5/C*2/Eb*1 Eb Bb ' + CADENCE + 'D*7/Gm*1'       # début du morceau
POKE_B = 'Gm/C Dm Gm F Eb/Gm Bb ' + CADENCE + 'D'                               # suite, jusqu'au refrain (exclu)
MORCEAUX = {
    'mario': dict(bpm=224, accordage=.02, pas=2, extraits=[
        (MT, MP, 'D G ' + 'C F C/F Am/G ' * 2 + MARIO_B * 2 + 'Ab C Ab C Ab C D G', 1),
        (MT + 42 * 4 * MP, MP, MARIO_D * 2 + 'Ab C Ab C Ab C', 2)]),
    'zelda': dict(bpm=176, accordage=.05, pas=4, extraits=[
        (182.34, .4, 'Abo Go Go Go', 1),                                        # coup de tonnerre
        (43.253, .399265, 'G F G F G F G F G F G F Gm F/Bb C# Do/D', 1),           # montée des cuivres
        (81.59, .39927, 'G Dm C Cm G Ao Do D', 2),                              # grand thème
        (94.413, .39904, 'Co Co Co Co Bm Em/C#o C Do/D', 2),                    # tension, l'orchestre pousse
        (222.37, .40033, 'Go Go Go Go Go Go Go Go', 2)]),                       # thème des ennemis
    'pokemon': dict(bpm=176, accordage=.03, pas=4, extraits=[
        (None, None, 'Go Go Go Go', 1),                                         # entrée de combat, voir intro()
        (PT, PP, POKE_A + ' ' + POKE_B, 1),
        (PT, PP, POKE_A + ' ' + POKE_B, 2),
        (PT + 8 * 4 * PP, PP, POKE_B, 2)]),
}
CFG = MORCEAUX[NOM]
B = 60 / CFG['bpm']
PAS = CFG['pas']                    # divisions du temps pour les notes rapides
NOTES = {n: i for i, n in enumerate(('C', 'C#', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'Ab', 'A', 'Bb', 'B'))}


def accord(txt):
    sorte = txt[-1] if txt[-1] in 'mo' else 'M'
    n = 24 + NOTES[txt.rstrip('mo')]
    return (n if n >= 33 else n + 12), sorte


MESURES = []                        # (accord de chacune des 8 croches, force, position dans l'extrait, longueur de l'extrait)
for debut_, _, grille, force in CFG['extraits']:
    g = grille.split()
    for i, a in enumerate(g):
        parts = [(e.split('*') + [None])[:2] for e in a.split('/')]
        croches = [accord(n) for n, duree in parts for _ in range(int(duree or 8 // len(parts)))]
        assert len(croches) == 8, a
        MESURES.append((croches, 0 if debut_ is None else force, i, len(g)))
NT = 4 * len(MESURES)
N = int(round(NT * B * SR))
rng = np.random.default_rng(7)


def lire(f):
    with wave.open(f) as w:
        return np.frombuffer(w.readframes(w.getnframes()), '<i2').reshape(-1, 2) / 32768.


def ecrire(f, z):
    with wave.open(f, 'wb') as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(z, -1, 1) * 32767).astype('<i2').tobytes())


def original():
    x = lire(SOURCE)
    out = np.zeros((N, 2))
    f = int(.012 * SR)
    monte = np.sin(np.linspace(0, np.pi / 2, f))[:, None]
    mesure = 0
    for debut, periode, grille, _ in CFG['extraits']:
        nb = len(grille.split())
        if debut is None:
            mesure += nb
            continue
        q = periode / B
        marge = min(1., debut)
        ecrire(SORTIE + NOM + '_a.wav', x[int((debut - marge) * SR):int((debut + nb * 4 * periode + 1) * SR)])
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', SORTIE + NOM + '_a.wav', '-af',
                        f'rubberband=tempo={q:.6f}:transients=crisp,highpass=f=140',
                        SORTIE + NOM + '_b.wav'], check=True)
        z = np.concatenate([lire(SORTIE + NOM + '_b.wav'), np.zeros((SR, 2))])
        k = int(round(mesure * 4 * B * SR)) - f
        n = int(round((mesure + nb) * 4 * B * SR)) - k
        a = int(marge / q * SR) - f
        s = z[a:a + n].copy()
        s[:f] *= monte
        s[-f:] *= monte[::-1]
        out[(k + np.arange(n)) % N] += s
        mesure += nb
    # les passages calmes de l'original remontent : on lisse le niveau mesure par mesure
    nm = len(MESURES)
    bornes = np.linspace(0, N, nm + 1).astype(int)
    niv = np.array([np.sqrt(np.mean(out[a:b] ** 2)) + 1e-4 for a, b in zip(bornes, bornes[1:])])
    muet = niv < 1e-3                                     # entrée de combat : pas d'original
    niv[muet] = np.median(niv[~muet])
    gain = np.clip((np.median(niv) / niv) ** .6, .5, 2.2)
    centres = (bornes[1:] + bornes[:-1]) / 2
    return out * np.interp(np.arange(N), centres, gain, period=N)[:, None]


# --- instruments
def T(d):
    return np.arange(int(d * SR)) / SR


def hz(m):
    return 440 * 2 ** ((m + CFG['accordage'] - 69) / 12)


def bande(s, lo, hi):
    F = np.fft.rfft(s)
    q = np.fft.rfftfreq(len(s), 1 / SR)
    return np.fft.irfft(F / (1 + (q / hi) ** 4) * ((q / lo) ** 4 / (1 + (q / lo) ** 4)), len(s))


def scie(f, d, nh=24):
    t = T(d)
    return sum(np.sin(2 * np.pi * f * k * t + k * .3) / k for k in range(1, nh) if f * k < 15000)


def carre(f, d, duty=.25):
    t = T(d)
    return sum(np.sin(np.pi * k * duty) * np.cos(2 * np.pi * f * k * t) / k
               for k in range(1, 18) if f * k < 15000)


def env(s, a, k, rel=.012):
    t = np.arange(len(s)) / SR
    e = np.minimum(1, t / a) * np.exp(-t / k)
    z = int(rel * SR)
    e[-z:] *= np.linspace(1, 0, z)
    return s * e


def bruit(d):
    return rng.normal(size=len(T(d)))


t = T(.30)
KICK = np.sin(2 * np.pi * (50 * t + 3.4 * (1 - np.exp(-t / .021)))) * np.exp(-t / .095)
KICK += .5 * bande(bruit(.30), 1500, 7000) * np.exp(-t / .004)
t = T(.24)
SNARE = .7 * np.sin(2 * np.pi * (190 * t + 2 * (1 - np.exp(-t / .02)))) * np.exp(-t / .05)
SNARE += .75 * bande(bruit(.24), 900, 9500) * np.exp(-t / .07)
t = T(.06)
HAT = bande(bruit(.06), 4500, 9000) * np.exp(-t / .010)      # charleston doux, peu d'aigus
t = T(.22)
OUVERT = bande(bruit(.22), 6500, 15000) * np.exp(-t / .07)
t = T(1.8)
CRASH = bande(bruit(1.8), 3500, 14000) * np.exp(-t / .5)
t = T(2 * B)
INVERSE = bande(bruit(2 * B), 2500, 12000) * (t / t[-1]) ** 3


def tom(f):
    t = T(.28)
    return np.sin(2 * np.pi * (f * t + f * .02 * (1 - np.exp(-t / .03)))) * np.exp(-t / .10)


PISTES = {n: np.zeros((N, 2)) for n in ('batterie', 'basse', 'guitare', 'entree')}
creux = np.ones(N)


def pose(piste, temps, s, g=1., pan=0.):
    k = (int(round(temps * B * SR)) + np.arange(len(s))) % N   # ce qui dépasse revient au début
    PISTES[piste][k, 0] += g * s * (1 - max(0, pan))
    PISTES[piste][k, 1] += g * s * (1 + min(0, pan))


def grosse_caisse(temps, g=1.):
    pose('batterie', temps, KICK, .95 * g)
    k = (int(temps * B * SR) + np.arange(int(.13 * SR))) % N
    creux[k] = np.minimum(creux[k], 1 - .32 * np.exp(-np.arange(len(k)) / SR / .05))


memo = {}


def guitare(note, quinte, d, etouffee):
    c = (note, quinte, round(d, 3), etouffee)
    if c not in memo:
        z = 0
        for det in (-.07, .07):
            r = 2 ** (det / 12)
            z = z + scie(hz(note) * r, d, 40) + .7 * scie(hz(note + 12) * r, d, 24)
            if quinte:
                z = z + scie(hz(note + 7) * r, d, 30)
        z = bande(np.tanh(1.6 * z), 110, 2300 if etouffee else 3900)
        memo[c] = env(z, .003, .075 if etouffee else .7)
    return memo[c]


def basse(note, d):
    c = ('b', note, round(d, 3))
    if c not in memo:
        s = np.tanh(1.3 * carre(hz(note), d, .5) + 1.1 * np.sin(2 * np.pi * hz(note) * T(d)))
        memo[c] = env(s, .003, .25)
    return memo[c]


def intro(t0):
    """Entrée de combat, 4 mesures : dégringolade, coups qui montent, roulement, court silence, puis le thème."""
    pose('batterie', t0, CRASH, .6, .2)
    for k in range(32):                                   # 2 mesures de dégringolade en doubles croches
        haut = 79 - k // 2
        n = haut if k % 2 == 0 else haut - (6 if k % 4 == 1 else 3)
        for pan, octave, g in ((-.35, 0, 1.), (.35, -12, .9)):
            s = bande(scie(hz(n + octave), B * .24, 16) + .6 * carre(hz(n + octave), B * .24, .5), 100, 2600)
            pose('entree', t0 + k / 4, env(s, .002, .12), g * (1.25 if k % 4 == 0 else 1), pan)
        pose('batterie', t0 + k / 4, SNARE, .10 + .35 * (k / 31) ** 1.5)
    for q in range(8):
        grosse_caisse(t0 + q)
        pose('basse', t0 + q, basse(43 if q % 4 < 3 else 44, B * .9), 1.)
    # coups à l'unisson, de plus en plus haut
    coups = ((8, 43, .7), (8.75, 43, .7), (9.5, 46, .9), (10.5, 48, 1.4), (12, 49, .9), (13, 50, 1.))
    for x, n, duree in coups:
        grosse_caisse(t0 + x, 1.1)
        pose('batterie', t0 + x, SNARE, .8)
        pose('batterie', t0 + x, tom(100), .8)
        pose('basse', t0 + x, basse(n - 12 if n > 45 else n, B * duree), 1.2)
        for pan, dt in ((-.7, 0), (.7, .006 / B)):
            pose('guitare', t0 + x + dt, guitare(n, True, B * duree, False), 1.5, pan)
    pose('batterie', t0 + 8, CRASH, .5, -.3)
    pose('batterie', t0 + 12, CRASH, .5, .3)
    for k in range(6):                                    # roulement, puis une croche de silence
        pose('batterie', t0 + 14 + k / 4, SNARE, .3 + .11 * k)
        pose('batterie', t0 + 14 + k / 4, tom(90 + 14 * k), .6, -.4 + .16 * k)


def accompagner():
    galop = {4: ((0, .5), (0, .5, .75)), 2: ((0, .5), (0, .5))}[PAS]
    for i, (croches, force, pos, long_) in enumerate(MESURES):
        if force == 0:
            if pos == 0:
                intro(i * 4)
            continue
        derniere = pos == long_ - 1
        relance = pos % 8 == 7 or derniere
        for q in range(4):
            tt = i * 4 + q
            # batterie
            if q % 2 == 0:
                grosse_caisse(tt)
            else:
                pose('batterie', tt, SNARE, .85)
            if q == 2 or (force == 2 and q == 0):
                grosse_caisse(tt + .5, .75)
            for k in (0, 1):
                pose('batterie', tt + k / 2, HAT, .09 if k else .15, .15)
            if derniere and q >= 2:                       # roulement vers l'extrait suivant
                for k in range(PAS):
                    pose('batterie', tt + k / PAS, SNARE, .25 + .2 * (q - 2) + .04 * k)
            elif relance and q == 3:
                for k, f in enumerate((190, 150, 120, 95)[::4 // PAS]):
                    pose('batterie', tt + k / PAS, tom(f), .8, -.4 + .8 * k / PAS)
            elif q == 3:
                pose('batterie', tt + .5, OUVERT, .12, .15)
            if q == 0 and pos % 4 == 0:
                pose('batterie', tt, CRASH, .5 if pos == 0 else .36, -.3 if pos % 8 else .3)
            # basse en croches, avec l'octave en rebond
            for k in (0, 1):
                note = croches[2 * q + k][0]
                pose('basse', tt + k / 2, basse(note + (12 if k and q % 2 else 0), B * .47), .8 if k else 1.)
            # guitares : grand accord à chaque changement, puis jeu étouffé
            for pan, dt in ((-.7, 0), (.7, .006 / B)):
                for k in (0, 1):
                    c = 2 * q + k
                    if c == 0 or croches[c] != croches[c - 1]:
                        note, sorte = croches[c]
                        tenue = next((j for j in range(c, 8) if croches[j] != croches[c]), 8) - c
                        pose('guitare', tt + dt + k / 2, guitare(note, sorte != 'o', B * min(1.8, tenue * .47), False), .9, pan)
                for k in galop[q % 2]:
                    note, sorte = croches[2 * q + int(k * 2)]
                    pose('guitare', tt + dt + k, guitare(note, sorte != 'o', B * .96 / PAS, True), 1. if k else 1.2, pan)
    pose('batterie', NT - 2, INVERSE, .4)                 # aspire vers le retour au début


def niveau(b, db):
    return b * 10 ** (db / 20) / np.sqrt(np.mean(b ** 2))


def main():
    accompagner()
    orig = original()
    mus = (niveau(orig, -15) + niveau(PISTES['basse'], -20) + niveau(PISTES['guitare'], -23))
    if PISTES['entree'].any():
        actif = np.abs(PISTES['entree']).max(1) > 0
        mus += PISTES['entree'] * 10 ** (-14 / 20) / np.sqrt(np.mean(PISTES['entree'][actif] ** 2))
    y = mus * creux[:, None] + niveau(PISTES['batterie'], -18.5)
    y *= 10 ** (-14.5 / 20) / np.sqrt(np.mean(y ** 2))
    y = np.tanh(y * 1.25) / 1.25
    y *= min(1, .89 / np.abs(y).max())
    ecrire(SORTIE + NOM + '_boucle.wav', y)
    ecrire(SORTIE + NOM + '_original_seul.wav', orig * .7 / max(.7, np.abs(orig).max()))
    print(NOM, 'mesures', len(MESURES), 'durée', N / SR, 'saut à la boucle', np.abs(y[0] - y[-1]).max(),
          'écart habituel', np.abs(np.diff(y, axis=0)).std())


main()
