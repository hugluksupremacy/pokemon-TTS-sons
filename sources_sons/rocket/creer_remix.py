"""Remix « combat » du thème Team Rocket (fichier fourni par Habib), en boucle.

Usage : python3 remix.py original.wav dossier_de_sortie     (WAV 44,1 kHz stéréo ; numpy et ffmpeg)
L'original (180 à la minute) passe à 200 sans changer les notes, puis on ajoute
batterie, basse, guitares et arpèges synthétiques calés sur ses accords.
Boucle de 54 mesures : ouverture (6), thème (24), thème plus chargé (24).
"""
import subprocess
import sys
import wave

import numpy as np

SR = 44100
SOURCE, SORTIE = sys.argv[1], sys.argv[2].rstrip('/') + '/'
P0, T0 = .33352, .7065          # original : durée d'un temps, premier temps (mesurés)
BPM = 200
B = 60 / BPM
Q = P0 / B                      # accélération
GROUPE = 8                      # une « mesure » de l'original = 8 temps = 2 mesures ici
# Ordre des mesures de l'original. 15 à 22 = seconde prise du thème, 11 à 14 = pont.
ORDRE = list(range(0, 15)) + list(range(15, 23)) + [11, 12, 13, 14]
NT = len(ORDRE) * GROUPE        # nombre de temps
N = int(round(NT * B * SR))
rng = np.random.default_rng(7)

# Accords par paire de temps : (note grave, quinte ou non). La = 33.
LA, LA8, SOLd, SOL, FAd, FA, MI, DO, MIb = (
    (33, 1), (33, 0), (32, 1), (31, 1), (30, 1), (29, 1), (28, 1), (36, 1), (27, 1))
ACCORDS = {
    0: [LA8, LA8, LA, LA], 1: [DO] * 4, 2: [MI] * 4,
    3: [LA8, LA8, LA, LA], 4: [LA] * 4,
    5: [LA8, LA, LA, LA], 6: [LA, LA, LA, SOLd], 7: [LA] * 4, 8: [LA] * 4,
    9: [SOLd, SOL, SOLd, FAd], 10: [SOLd, SOL, FA, MI],
    11: [LA8, LA8, DO, DO], 12: [LA8, LA8, DO, DO], 13: [LA8, LA8, DO, DO], 14: [MIb] * 4}
# Mélodie relevée dans l'original (une note par temps, None = silence)
MELODIE = {
    5: [None, 88, 87, 87, 84, 81, 77, 84], 6: [81, 88, 87, 87, 84, 82, 80, 80],
    7: [81, 88, 87, 87, 84, 81, 77, 84], 8: [81, None, 82, 82, 83, 83, 84, 84],
    9: [84, 84, 88, 88, None, 87, 87, 90], 10: [None, 87, 88, 88, None, 86, 86, 86]}


def musique(m):
    """Numéro de la mesure équivalente dans la première prise."""
    return m - 12 if m >= 15 else m


# --- lecture, écriture, original accéléré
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
    tmp = SORTIE + 'accelere.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', SOURCE, '-af',
                    f'rubberband=tempo={Q:.6f}:transients=crisp,highpass=f=140', tmp], check=True)
    x = np.concatenate([lire(tmp), np.zeros((SR, 2))])
    out = np.zeros((N, 2))
    f = int(.012 * SR)
    monte = np.sin(np.linspace(0, np.pi / 2, f))[:, None]
    # suites de mesures qui se suivent dans l'original : on ne coupe qu'entre elles
    debut = 0
    for i in range(1, len(ORDRE) + 1):
        if i < len(ORDRE) and ORDRE[i] == ORDRE[i - 1] + 1:
            continue
        a = int((T0 / Q + ORDRE[debut] * GROUPE * B) * SR) - f
        k = int(round(debut * GROUPE * B * SR)) - f
        n = int(round(i * GROUPE * B * SR)) - k      # déborde de f : fondu enchaîné
        s = x[max(a, 0):a + n].copy()
        s[:f] *= monte
        s[-f:] *= monte[::-1]
        out[(k + np.arange(len(s))) % N] += s
        debut = i
    return out


# --- instruments
def T(d):
    return np.arange(int(d * SR)) / SR


def hz(m):
    return 440 * 2 ** ((m + .06 - 69) / 12)          # l'original est accordé 6 centièmes plus haut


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
HAT = bande(bruit(.06), 7000, 15000) * np.exp(-t / .013)
t = T(.22)
OUVERT = bande(bruit(.22), 6500, 15000) * np.exp(-t / .07)
t = T(1.8)
CRASH = bande(bruit(1.8), 3500, 14000) * np.exp(-t / .5)
t = T(2 * B)
INVERSE = bande(bruit(2 * B), 2500, 12000) * (t / t[-1]) ** 3


def tom(f):
    t = T(.28)
    return np.sin(2 * np.pi * (f * t + f * .02 * (1 - np.exp(-t / .03)))) * np.exp(-t / .10)


PISTES = {n: np.zeros((N, 2)) for n in ('batterie', 'basse', 'guitare', 'arpege', 'melodie')}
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
        for det in (.93, 1.07):
            r = 2 ** ((det - 1) / 12)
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


def accompagner():
    for i, m0 in enumerate(ORDRE):
        m = musique(m0)
        passe2 = i >= 15
        ouverture, tenue, pont = m <= 2, m in (3, 4), m >= 11
        for q in range(GROUPE):
            tt = i * GROUPE + q
            note, quinte = ACCORDS[m][q // 2]
            grave = note + 12 if note < 33 else note     # basse audible sur de petites enceintes
            # batterie
            if ouverture:
                if q in (0, 3, 6):
                    grosse_caisse(tt)
                    pose('batterie', tt, tom(80), .9)
                if m == 2 and q >= 4:                    # roulement qui lance le thème
                    for k in range(4):
                        pose('batterie', tt + k / 4, SNARE, .16 + .12 * (q - 4) + .03 * k)
                elif q in (2, 5, 7):
                    pose('batterie', tt, tom((130, 0, 0, 110, 0, 95)[q - 2]), .7, -.3 + .1 * q)
                pose('batterie', tt, HAT, .25, .3)
            else:
                if q % 2 == 0:
                    grosse_caisse(tt)
                else:
                    pose('batterie', tt, SNARE, .85)
                if q in (2, 6) or (passe2 and q in (0, 4)):
                    grosse_caisse(tt + .5, .75)
                for k in range(4 if (passe2 or pont) else 2):
                    pas = 4 if (passe2 or pont) else 2
                    pose('batterie', tt + k / pas, HAT, .34 if k == 0 else .2, .3)
                if q == 7 and m in (4, 6, 8, 10, 14):    # relance de toms
                    for k, f in enumerate((190, 150, 120, 95)):
                        pose('batterie', tt + k / 4, tom(f), .8, -.4 + .25 * k)
                elif q in (3, 7):
                    pose('batterie', tt + .5, OUVERT, .26, .3)
            if q == 0 and (ouverture or m in (3, 5, 7, 9, 11, 13, 14)):
                pose('batterie', tt, CRASH, .42, -.3 if i % 2 else .3)
            # basse : croches, avec l'octave en rebond
            for k in (0, 1):
                saut = 12 if (k == 1 and q % 2 == 1) else 0
                pose('basse', tt + k / 2, basse(grave + saut, B * .47), 1. if k == 0 else .8)
            # guitares : grands accords, puis galop étouffé
            g = note + 12 if note < 33 else note
            for pan, dt in ((-.7, 0), (.7, .02)):
                if q % 2 == 0 and (q == 0 or ACCORDS[m][q // 2] != ACCORDS[m][q // 2 - 1]):
                    pose('guitare', tt + dt, guitare(g, quinte, B * (3.6 if ouverture else 1.8), False), .9, pan)
                if not ouverture:
                    for k in ((0, 2, 3) if q % 2 else (0, 2)):
                        pose('guitare', tt + dt + k / 4, guitare(g, quinte, B * .24, True), 1. if k else 1.2, pan)
            # arpège rapide : là où l'original tient ses accords, et au second passage
            if ouverture or tenue or pont or passe2:
                tierce = {33: 3, 36: 4, 28: 4, 27: 4}.get(note)
                degres = (0, tierce, 7, 12) if (tierce and quinte) else (0, 3, 12, 15) if note == 33 else (0, 7, 12, 7)
                for k in range(4):
                    d = degres[(k + q) % 4]
                    pose('arpege', tt + k / 4, env(carre(hz(note + 36 + d), B * .23, .125), .002, .06),
                         1., .5 if k % 2 else -.5)
        # la mélodie doublée, note répétée en croches ; plus forte au second passage
        for q, n in enumerate(MELODIE.get(m, ())):
            if n:
                for k in (0, 1):
                    s = carre(hz(n - 12), B * .47, .25) + .5 * carre(hz(n), B * .47, .5)
                    pose('melodie', i * GROUPE + q + k / 2, env(s, .002, .14), (1. if passe2 else .6) * (1 - .3 * k), .15)
    pose('batterie', NT - 2, INVERSE, .4)                # aspire vers le retour au début


def niveau(b, db):
    return b * 10 ** (db / 20) / np.sqrt(np.mean(b ** 2))


def main():
    accompagner()
    orig = original()
    e = PISTES['melodie']
    e += .3 * np.roll(e, int(1.5 * B * SR), 0)[:, ::-1]
    mus = (niveau(orig, -16) + niveau(PISTES['basse'], -20) + niveau(PISTES['guitare'], -22.5)
           + niveau(PISTES['arpege'], -30) + niveau(e, -26.5))
    y = mus * creux[:, None] + niveau(PISTES['batterie'], -18)
    y *= 10 ** (-14.5 / 20) / np.sqrt(np.mean(y ** 2))
    y = np.tanh(y * 1.25) / 1.25
    y *= min(1, .89 / np.abs(y).max())
    ecrire(SORTIE + 'rocket_combat_boucle.wav', y)
    ecrire(SORTIE + 'original_seul.wav', orig * .7)
    print('durée', N / SR, 'saut à la boucle', np.abs(y[0] - y[-1]).max(),
          'écart habituel', np.abs(np.diff(y, axis=0)).std())


main()
