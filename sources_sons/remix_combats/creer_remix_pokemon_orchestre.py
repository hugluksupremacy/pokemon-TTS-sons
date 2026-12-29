"""Générique Pokémon en musique de combat, avec les instruments de la musique des Dresseurs classiques.

Usage : python3 pokemon_orchestre.py dossier_de_sortie  (numpy, mido, fluidsynth, banque FluidR3_GM.sf2)
original_pokemon.mp3 est une version SANS CHANT : les accords viennent du fichier, la mélodie du couplet vient de
partitions en ligne concordantes (utterlymusic, pianokeyboardnotes, noobnotes), le rythme suit les paroles.
Boucle de 60 s : 44 mesures à 176. Pas de charleston ni de notes aiguës rapides. Pas de refrain (choix de Habib),
sauf l'appel de trois notes du début.
"""
import subprocess
import sys
import wave
from concurrent.futures import ThreadPoolExecutor

import mido
import numpy as np

SR, BPM, SF = 44100, 176, '/usr/share/sounds/sf2/FluidR3_GM.sf2'
OUT = sys.argv[1].rstrip('/') + '/'
B, NB = 60 / BPM, 44 * 4                    # temps en s, nombre de temps
N = round(NB * B * SR)
NOM = {n: i for i, n in enumerate(('C', 'C#', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'Ab', 'A', 'Bb', 'B'))}


def h(n):
    return NOM[n[:-1]] + 12 * (int(n[-1]) + 1)


# instruments : programme, niveau dans le mixage (dB), gauche/droite (-1..1), réverbération
INST = {
    'trompettes': (56, -16.3, .18, .5), 'cuivres': (61, -19.5, -.1, .5), 'cors': (60, -20, -.35, .6),
    'trombones': (57, -21, .35, .5), 'violons': (48, -21, -.45, .6), 'ostinato': (48, -22, -.3, .45),
    'altos': (48, -24.5, .45, .55), 'violoncelles': (48, -23, .3, .4), 'harpe': (46, -27, -.5, .7),
    'piano': (0, -26, .1, .35), 'timbales': (47, -23.5, 0, .5),
    'guitare_g': (30, -26, -.8, .15), 'guitare_d': (29, -26, .8, .15), 'basse': (34, -18.5, 0, 0),
    'batterie': (16, -16, 0, .2), 'cymbales': (48, -27, 0, .4)}
EV = {k: [] for k in INST}
rng = np.random.default_rng(11)


def note(inst, temps, n, duree, v, jeu=.006):
    """temps et durée en temps ; léger décalage humain, identique à chaque tour de boucle"""
    dt = 0 if inst in ('batterie', 'basse') else abs(rng.normal(0, jeu)) / B
    EV[inst].append((temps + dt, duree, int(n), int(np.clip(v + rng.normal(0, 3), 1, 127))))


# couplet, 8 mesures : (temps, durée, note, 2e voix). Temps compté depuis le début du couplet.
L1 = [(-.5, .4, 74, 70), (0, .4, 74, 70), (.5, .4, 74, 70), (1, .4, 74, 70), (1.5, .4, 74, 70), (2, .45, 72, 67),
      (2.5, .45, 69, 65), (3, 2.6, 65, 62)]
L2 = [(8, .9, 74, 70), (9, .9, 74, 70), (10, .45, 72, 69), (10.5, .45, 70, 67), (11, 2.8, 72, 69)]
L3 = [(15.5, .45, 70, 67), (16, .45, 75, 70), (16.5, .45, 75, 70), (17, .45, 75, 70), (17.5, .45, 74, 70), (18, .9, 72, 67),
      (19, 2.8, 70, 65)]
L3B = [(15.5, .45, 70, 67), (16, .45, 75, 70), (16.5, .45, 75, 70), (17, .45, 75, 70), (17.5, .45, 75, 70), (18, .45, 74, 70),
       (18.5, .45, 72, 67), (19, 2.8, 70, 65)]
L4 = [(23.5, .45, 70, 65), (24, .9, 74, 70), (25, .9, 74, 70), (26, .45, 72, 67), (26.5, .45, 70, 67), (27, 3.2, 74, 69)]
COUPLET1 = L1 + [(7.5, .45, 65, 62)] + L2 + L3 + L4
COUPLET2 = L1 + L2 + L3B + L4
# accords relevés dans le fichier ; durées en croches
GRILLE = ['Gm*8', 'Dm*5/F*3', 'Gm*8', 'F*5/C*3', 'Eb*8', 'Bb*8', 'Bb*3/C*3/D*2', 'D*8']


def lire(mes):
    q = 0
    for a in mes.split('/'):
        n, d = a.split('*')
        yield q / 2, int(d) / 2, NOM[n.rstrip('m')], 3 if n.endswith('m') else 4
        q += int(d)


def pres(pc, bas):
    return bas + (pc - bas) % 12


def entree():
    # les cordes seules : le dessin « ré do la fa » de la mélodie, répété de plus en plus bas
    cellules = ((86, 84, 81), (84, 81, 77), (81, 77, 74), (77, 74, 72), (74, 72, 69), (72, 69, 65), (69, 66, 63), (66, 63, 62))
    for c, notes in enumerate(cellules):
        for k, n in enumerate(notes):
            v = 92 + 3.5 * c + (8 if k == 0 else 0)
            note('violons', c + k / 3, n, .34, v, .001)
            note('ostinato', c + k / 3, n - 12, .34, v, .001)
    note('cymbales', 0, 49, 3, 85)
    # passage : un ré grave tenu qui enfle, la harpe remonte vers l'appel
    for i, n in (('basse', 26), ('violoncelles', 38), ('trombones', 45), ('trombones', 38), ('cors', 57), ('cors', 62)):
        note(i, 4, n, 4, 98, .001)
    for k in range(16):
        note('timbales', 4 + k / 4, 38 + 12, .25, 38 + 4 * k)
    for k, n in enumerate((57, 60, 62, 66, 69, 72)):
        note('harpe', 6 + k / 3, n, 1, 72 + 6 * k, .001)
    for k in range(8):
        note('batterie', 6 + k / 4, 38, .25, 26 + 8 * k)
    # l'appel : ré, fa, SOL
    for x, d, n, b in ((8, .45, 74, 70), (8.5, .45, 77, 74), (9, 3.4, 79, 74)):
        lead(x, d, n, b, 116, 'tutti')
    for m in (2, 3):
        fond(m * 4, 'Gm*8', m, 'plein')
        batterie(m * 4, m - 2, 2, 'plein')


def lead(x, d, n, b, v, style):
    if style != 'doux':
        note('trompettes', x, n, d, v)
        note('trompettes', x, b, d, v - 16)
        note('cuivres', x, n, d, v - 4)
    note('cors', x, n - 12, d, v)
    if style == 'doux':
        note('cors', x, b, d, v - 10)
        note('trompettes', x, n, d, v - 8)                 # une trompette seule, pour garder la mélodie devant
        note('cuivres', x, n, d, v - 14)
    if style in ('tutti', 'doux'):
        note('violons', x, n, d * 1.05, v)
        note('violons', x, n + 12 if style == 'tutti' and n < 78 else b, d * 1.05, v - 16)
        note('piano', x, n - 12, d, v - 10)
    if style == 'tutti':
        note('trombones', x, n - 12, d, v - 6)


def fond(t, mes, m, style):
    for q, par, pc, tierce in lire(mes):
        t0, r, n8 = t + q, pres(pc, 28), int(par * 2)
        base = pres(pc, 53)
        s = 8 if tierce == 3 and pc != NOM['D'] else 9 if pc not in (NOM['D'], NOM['Eb']) else 5
        motif = (0, 7, s, 7, 12, 7, s, 7)
        for k in range(n8):
            note('ostinato', t0 + k / 2, base + motif[k], .5, 92 if k % 4 == 0 else 74, .003)
            note('altos', t0 + k / 2, base + motif[k] - 12, .5, 88 if k % 4 == 0 else 68, .003)
            note('basse', t0 + k / 2, r + (12 if k % 4 == 3 else 0), .46, 108 if k % 2 == 0 else 92)
        note('violoncelles', t0, r + 12, par * .97, 85)
        note('violoncelles', t0, r + 19, par * .97, 72)
        if style == 'plein':
            for o in (12, 19, 24 + tierce):
                note('trombones', t0, r + o, par * .6, 78)
        for g in ('guitare_g', 'guitare_d'):
            for o in (12, 19, 24):
                note(g, t0, r + o, min(par * .9, 1.4), 104)
                for x in np.arange(1.5, par, .5):
                    if style == 'riff' or x % 2 != .5 or x == 1.5:
                        note(g, t0 + x, r + o, .36, 90)
        note('timbales', t0, pres(pc, 40), .8, 98)
        if m % 4 == 0 and q == 0:
            for k, o in enumerate((0, tierce, 7, 12, 12 + tierce, 19)):
                note('harpe', t0 + k / 6, pres(pc, 58) + o, 1.5, 78 + 3 * k)


def batterie(t, pos, long_, style):
    der = pos == long_ - 1
    if pos % 4 == 0:
        note('cymbales', t, 49 if pos % 8 == 0 else 57, 3, 100 if pos == 0 else 78)
    for q in range(4):
        x = t + q
        fin = der and q >= 2
        if q % 2 == 0:
            note('batterie', x, 36, .3, 120)
            note('batterie', x + .5, 36, .3, 96)
            if q == 2:
                note('batterie', x + .75, 36, .3, 84)
        elif not fin:
            note('batterie', x, 38, .3, 116)
        if style == 'riff' and not fin:
            note('batterie', x, 41, .3, 92)
            note('batterie', x + .5, 43, .3, 76)
        if fin:
            for k in range(4 if q == 3 else 2):
                pas = .25 if q == 3 else .5
                note('batterie', x + k * pas, (48, 47, 43, 41)[(k + q) % 4], .3, 90 + 6 * k)
                if k % 2 == 0:
                    note('batterie', x + k * pas, 38, .3, 88 + 6 * q)
        elif pos % 4 == 3 and q == 3:
            for k in range(2):
                note('batterie', x + k / 2, (47, 43)[k], .3, 98)


def composer():
    entree()
    parties = ((COUPLET1, 'cuivres', 'plein'), (COUPLET2, 'tutti', 'tenu'), (None, None, 'riff'),
               (COUPLET1, 'doux', 'tenu'), (COUPLET2, 'tutti', 'tenu'))
    for i, (mel, style, acc) in enumerate(parties):
        t = 16 + 32 * i
        for m, mes in enumerate(GRILLE):
            fond(t + 4 * m, mes, m, acc)
            batterie(t + 4 * m, m, 8, acc)
        if mel:
            for x, d, n, b in mel:
                lead(t + x, d, n, b, 110 if x % 1 == 0 else 101, style)
            continue
        # passage sans chant : les accords martelés de ton fichier, et leur note du dessus tenue par les violons
        haut = ((70, 67), (69, 65), (70, 67), (72, 69), (70, 67), (70, 65), None, (74, 69))
        for m, h2 in enumerate(haut):
            if h2 is None:
                for x, d, a, b in ((0, 1.4, 70, 65), (1.5, 1.4, 72, 67), (3, .9, 74, 69)):
                    lead(t + 4 * m + x, d, a, b, 112, 'tutti')
                continue
            note('violons', t + 4 * m, h2[0] + 12, 3.9, 96)
            note('violons', t + 4 * m, h2[1] + 12, 3.9, 84)
            for x in (1.5, 2, 2.5, 3, 3.5):
                for inst, o in (('cors', 0), ('cuivres', 0), ('trombones', -12)):
                    note(inst, t + 4 * m + x, h2[0] + o, .36, 98 if x % 1 == 0 else 88)
                    note(inst, t + 4 * m + x, h2[1] + o, .36, 88)


def rendre(inst):
    prog = INST[inst][0]
    can = 9 if inst in ('batterie', 'cymbales') else 0
    TPB = 9600
    ev = []
    for tour in range(3):                                   # 3 tours : on garde celui du milieu
        for t, d, n, v in EV[inst]:
            a = round((t + tour * NB) * TPB)
            ev += [(a, 1, n, v), (a + max(1, round(d * TPB)), 0, n, 0)]
    ev.sort()
    tr = mido.MidiTrack([mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(BPM)),
                         mido.Message('program_change', channel=can, program=prog)])
    for cc, val in ((7, 100), (10, 64), (91, 0), (93, 0)):
        tr.append(mido.Message('control_change', channel=can, control=cc, value=val))
    av = 0
    for a, on, n, v in ev:
        tr.append(mido.Message('note_on', channel=can, note=n, velocity=v, time=a - av))
        av = a
    f = mido.MidiFile(ticks_per_beat=TPB)
    f.tracks.append(tr)
    f.save(OUT + inst + '.mid')
    subprocess.run(['fluidsynth', '-ni', '-q', '-g', '.35', '-r', str(SR), '-R', '0', '-C', '0', '-o', 'synth.polyphony=512',
                    '-F', OUT + inst + '.wav', SF, OUT + inst + '.mid'], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    with wave.open(OUT + inst + '.wav') as w:
        x = np.frombuffer(w.readframes(w.getnframes()), '<i2').reshape(-1, 2) / 32768.
    y = x[N:2 * N].copy()
    k = int(.02 * SR)                                       # raccord : la suite du son se fond dans le début
    r = np.linspace(0, 1, k)[:, None]
    y[:k] = y[:k] * r + x[2 * N:2 * N + k] * (1 - r) if len(x) >= 2 * N + k else y[:k]
    return inst, y


def filtre(y, lo=None, hi=None):
    F = np.fft.rfft(y, axis=0)
    q = np.fft.rfftfreq(len(y), 1 / SR)[:, None]
    if hi:
        F = F / (1 + (q / hi) ** 4)
    if lo:
        F = F * (q / lo) ** 4 / (1 + (q / lo) ** 4)
    return np.fft.irfft(F, len(y), axis=0)


def salle(y):
    """petite salle de concert, calculée en boucle : la fin résonne dans le début"""
    r = np.random.default_rng(3)
    t = np.arange(int(1.6 * SR)) / SR
    ir = np.zeros((N, 2))
    ir[:len(t)] = r.normal(size=(len(t), 2)) * np.exp(-t / .32)[:, None] * np.minimum(1, t / .012)[:, None]
    ir = filtre(ir, 250, 5000)
    ir /= np.sqrt((ir ** 2).sum(0))
    return np.fft.irfft(np.fft.rfft(y, axis=0) * np.fft.rfft(ir, axis=0), N, axis=0)


def main():
    composer()
    with ThreadPoolExecutor(4) as ex:
        S = dict(ex.map(rendre, INST))
    creux = np.ones(N)
    for t, d, n, v in EV['batterie']:
        if n == 36:
            k = (int(t * B * SR) + np.arange(int(.12 * SR))) % N
            creux[k] = np.minimum(creux[k], 1 - .28 * np.exp(-np.arange(len(k)) / SR / .05))
    sec = np.zeros((N, 2))
    env = np.zeros((N, 2))
    for i, y in S.items():
        _, db, pan, rev = INST[i]
        if i.startswith('guitare'):
            y = filtre(np.tanh(6 * y / np.abs(y).max()), 110, 4200)
        elif i == 'basse':
            y = filtre(np.tanh(2 * y / np.abs(y).max()), 38, 3000)
        elif i == 'batterie':
            y = filtre(y, 35, 9000)
        elif i == 'cymbales':
            y = filtre(y, 400, 9000)
        elif i not in ('timbales', 'piano'):
            y = filtre(y, 90, 11000)
        actif = np.abs(y).max(1) > .02 * np.abs(y).max()
        y = y * 10 ** (db / 20) / np.sqrt(np.mean(y[actif] ** 2))
        if i not in ('batterie', 'cymbales'):
            y = np.stack([y.mean(1) * np.cos((pan + 1) * np.pi / 4), y.mean(1) * np.sin((pan + 1) * np.pi / 4)], 1) * 1.414
            y = y * creux[:, None]
        if i in ('violons', 'ostinato'):                    # les cordes seules, plus fortes pendant la descente
            g = np.interp(np.arange(N) / SR / B, (0, .05, 7.6, 9, NB - .05, NB), (1.7, 1.7, 2, 1, 1, 1.7))
            y = y * g[:, None]
        if i in ('basse', 'violoncelles', 'trombones', 'cors'):   # la note tenue qui enfle
            g = np.interp(np.arange(N) / SR / B, (0, 3.9, 4, 7.9, 8), (1, 1, .22, .85, 1))
            y = y * g[:, None]
        S[i] = y
        sec += y
        env += rev * y
    y = sec + .42 * salle(env)
    y *= 10 ** (-14.5 / 20) / np.sqrt(np.mean(y ** 2))
    y = np.tanh(y * 1.25) / 1.25
    y *= min(1, .89 / np.abs(y).max())
    with wave.open(OUT + 'Pokemon_boucle.wav', 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((y * 32767).astype('<i2').tobytes())
    np.savez(OUT + 'pistes.npz', **{k: v.astype('f4') for k, v in S.items()})
    print('durée', N / SR, 'raccord', np.abs(y[0] - y[-1]).max(), 'pas habituel', np.abs(np.diff(y, axis=0)).std())


main()
