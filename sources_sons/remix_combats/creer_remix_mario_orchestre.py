"""Mario en musique de combat, avec les instruments de la musique des Dresseurs classiques :
cordes, trompettes, cors, trombones, guitare et basse électriques, harpe, piano, marimba, timbales, batterie.

Usage : python3 remix_orchestre.py dossier_de_sortie
Il faut numpy, mido, fluidsynth et la banque FluidR3_GM.sf2 (paquet fluid-soundfont-gm, licence MIT).
La mélodie a été relevée dans original_mario.mp3. Boucle de 60 s : 56 mesures à 224 battements par minute.
Pas de charleston ni de petites notes aiguës rapides : Habib les a refusés (28/12).
"""
import subprocess
import sys
import wave
from concurrent.futures import ThreadPoolExecutor

import mido
import numpy as np

SR, BPM, SF = 44100, 224, '/usr/share/sounds/sf2/FluidR3_GM.sf2'
OUT = sys.argv[1].rstrip('/') + '/'
B, NB = 60 / BPM, 56 * 4                    # temps en s, nombre de temps
N = round(NB * B * SR)
NOM = {n: i for i, n in enumerate(('C', 'C#', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'Ab', 'A', 'Bb', 'B'))}


def h(n):
    return NOM[n[:-1]] + 12 * (int(n[-1]) + 1)


# mélodie : « croche:note/2e voix ». Une mesure = 8 croches ; 1.33 et 2.67 = triolets.
A0 = ['0:E5/F#4 1:E5/F#4 3:E5/F#4 5:C5/F#4 6:E5/F#4', '0:G5/B4 4:G4/G3']
A = ['0:C5/E4 3:G4/C4 6:E4/G3', '1:A4/C4 3:B4/D4 5:Bb4/C#4 6:A4/C4',
     '0:G4/C4 1.33:E5/G4 2.67:G5/B4 4:A5/C5 6:F5/A4 7:G5/B4', '1:E5/A4 3:C5/E4 4:D5/F4 5:B4/D4']
# les mêmes 4 mesures en mineur (mi, la et si baissés) : l'ambiance sombre de la descente continue sous le thème
AM = ['0:C5/Eb4 3:G4/C4 6:Eb4/G3', '1:Ab4/C4 3:Bb4/D4 5:A4/C4 6:Ab4/C4',
      '0:G4/C4 1.33:Eb5/G4 2.67:G5/Bb4 4:Ab5/C5 6:F5/Ab4 7:G5/Bb4', '1:Eb5/Ab4 3:C5/Eb4 4:D5/F4 5:Bb4/D4']
B1 = ['2:G5/E5 3:F#5/Eb5 4:F5/D5 5:Eb5/B4 7:E5/C5', '1:Ab4/E4 2:A4/F4 3:C5/G4 5:A4/C4 6:C5/E4 7:D5/F4']
BB = B1 + [B1[0], '1:C6/F5 3:C6/F5 4:C6/F5'] + B1 + ['2:Eb5/Ab4 5:D5/F4', '0:C5/E4']
P = ['0:C5/Ab4 1:C5/Ab4 3:C5/Ab4 5:C5/Ab4 6:D5/Bb4', '0:E5/G4 1:C5/E4 3:A4/E4 4:G4/C4',
     '0:C5/Ab4 1:C5/Ab4 3:C5/Ab4 5:C5/Ab4 6:D5/Bb4 7:E5/G4', '']
D1 = ['0:E5/C5 1:C5/A4 3:G4/E4 6:Ab4/E4', '0:A4/F4 1:F5/C5 3:F5/C5 4:A4/F4']
DD = D1 + ['0:B4/G4 1.33:A5/F5 2.67:A5/F5 4:A5/F5 5.33:G5/E5 6.67:F5/D5', '0:E5/C5 1:C5/A4 3:A4/F4 4:G4/E4'] + \
    D1 + ['0:B4/G4 1:F5/D5 3:F5/D5 4:F5/D5 5.33:E5/C5 6.67:D5/B4', '0:C5/G4 1:E4/C4 3:E4/C4 4:C4/G3']
ACC_A, ACC_B = 'C F C/F Am/G', 'C F C C C F Ab/Bb C'
ACC_D = 'C F Dm/G C C F Dm/G C'
# sections : (nom, mélodie, accords)
SECTIONS = [('descente', [''] * 3, 'G G G'), ('sombre', AM, 'Cm Fm Cm/Fm Ab/Bb'), ('A', A, ACC_A),
            ('B', BB, ACC_B), ('B2', BB, ACC_B), ('P', P + P[:2], 'Ab C Ab C Ab C'), ('D', DD, ACC_D), ('D2', DD, ACC_D),
            ('P2', P + P[:2] + [''], 'Ab C Ab C Ab C C/G')]
assert sum(len(m) for _, m, _ in SECTIONS) == 56

# instruments : programme, niveau dans le mixage (dB), gauche/droite (-1..1), réverbération
INST = {
    'trompettes': (56, -16.3, .18, .5), 'cuivres': (61, -19.5, -.1, .5), 'cors': (60, -20, -.35, .6),
    'trombones': (57, -21, .35, .5), 'violons': (48, -21, -.45, .6), 'ostinato': (48, -22, -.3, .45),
    'altos': (48, -24.5, .45, .55), 'violoncelles': (48, -23, .3, .4), 'harpe': (46, -27, -.5, .7),
    'piano': (0, -26, .1, .35), 'marimba': (12, -28, .5, .4), 'timbales': (47, -23.5, 0, .5),
    'guitare_g': (30, -26, -.8, .15), 'guitare_d': (29, -26, .8, .15), 'basse': (34, -18.5, 0, 0),
    'batterie': (16, -16, 0, .2), 'cymbales': (48, -27, 0, .4)}
EV = {k: [] for k in INST}
rng = np.random.default_rng(11)


def note(inst, temps, n, duree, v, jeu=.006):
    """temps et durée en temps ; léger décalage humain, identique à chaque tour de boucle"""
    dt = 0 if inst in ('batterie', 'basse') else abs(rng.normal(0, jeu)) / B
    EV[inst].append((temps + dt, duree, int(n), int(np.clip(v + rng.normal(0, 3), 1, 127))))


def accord(txt):
    m = txt.endswith('m')
    return NOM[txt.rstrip('m')], (0, 3 if m else 4, 7)


def pres(pc, bas):
    return bas + (pc - bas) % 12


def descente(t):
    """Entrée façon combat Pokémon : les cordes seules dégringolent en enflant, puis trois coups d'orchestre.
    Le motif est celui de Mario (sol, fa dièse, fa, mi bémol), répété de plus en plus bas."""
    for k in range(24):
        n = 79 - 3 * (k // 4) - (0, 1, 2, 4)[k % 4]
        v = 88 + 1.6 * k + (8 if k % 4 == 0 else 0)
        note('violons', t + k / 2, n, .5, v, .001)
        note('ostinato', t + k / 2, n - 12, .5, v, .001)
    note('cymbales', t, 49, 3, 85)
    # passage vers l'appel : sous la dernière mesure, une note tenue (sol) qui enfle et mène à l'accord de do du thème ;
    # les cuivres prennent le relais des cordes, la harpe remonte jusqu'au do du thème
    for inst, n in (('basse', 31), ('violoncelles', 43), ('trombones', 43), ('cors', 55), ('cors', 62)):
        note(inst, t + 8, n, 4, 96, .001)
    for k in range(16):
        note('timbales', t + 8 + k / 4, 43, .25, 36 + 3 * k)
    for k, n in enumerate((50, 53, 55, 59, 62, 65, 67, 71)):
        note('harpe', t + 10 + k / 4, n, 1, 70 + 5 * k, .001)
    for k in range(8):
        note('batterie', t + 10 + k / 4, 38, .25, 20 + 4 * k)


def melodie(sec, t, mes):
    ev = []
    for x in mes.split():
        q, vv = x.split(':')
        ev.append((float(q) / 2 if '.' not in q else round(float(q) * 3 / 4) * 2 / 3, *map(h, vv.split('/'))))
    for i, (q, haut, bas) in enumerate(ev):
        fin = ev[i + 1][0] if i + 1 < len(ev) else 4
        d = min((fin - q) * .92, 1.7)
        v = 108 if q % 1 == 0 else 100
        x = t + q
        grand = sec[0] == 'D'
        note('trompettes', x, haut, d, v)
        note('trompettes', x, bas, d, v - 16)
        note('cuivres', x, haut, d, v - 4)
        note('cors', x, bas if bas < 72 else bas - 12, d, v)
        if sec[0] in 'BD' or sec == 'appel':
            note('violons', x, haut, d * 1.05, v)
            note('violons', x, haut + (12 if grand and haut < 78 else -12), d * 1.05, v - 14)
        if sec[0] == 'B':
            note('marimba', x, haut, .4, v - 8)
        if sec[0] in 'PD':
            note('trombones', x, haut - 12, d, v - 4)
            note('piano', x, haut - 12, d, v - 10)


def sombre(t, mes, acc, pos):
    """Le thème démarre dans l'ambiance de la descente : cordes devant, cuivres graves, puis l'orchestre s'épaissit."""
    ev = []
    for x in mes.split():
        q, vv = x.split(':')
        ev.append((float(q) / 2 if '.' not in q else round(float(q) * 3 / 4) * 2 / 3, *map(h, vv.split('/'))))
    for i, (q, haut, bas) in enumerate(ev):
        d = min(((ev[i + 1][0] if i + 1 < len(ev) else 4) - q) * .95, 1.8)
        v = 92 + 5 * pos
        note('cors', t + q, haut - 12, d, v + 4)
        note('trombones', t + q, haut - 12, d, v - 8)
        note('cuivres', t + q, haut - 12, d, v - 6)
        if pos >= 2:                                        # les trompettes entrent à mi-chemin
            note('trompettes', t + q, haut, d, 78 + 12 * (pos - 2))
            note('trompettes', t + q, bas, d, 66 + 12 * (pos - 2))
    parts = [accord(a) for a in acc.split('/')]
    par = 4 / len(parts)
    for i, (pc, gamme) in enumerate(parts):
        t0, r, base = t + i * par, pres(pc, 28), pres(pc, 60)
        # les violons gardent le mouvement de la descente
        for k in range(int(par * 2)):
            o = (12, 8, 7, gamme[1])[k % 4] if gamme[1] == 3 else (12, 9, 7, 4)[k % 4]
            v = (104 if k % 4 == 0 else 90) - 5 * pos
            note('violons', t0 + k / 2, base + o, .5, v, .001)
            note('ostinato', t0 + k / 2, base + o - 12, .5, v, .001)
            note('altos', t0 + k / 2, base + o - 12, .5, v - 14, .003)
            if pos >= 1 or k % 2 == 0:
                note('basse', t0 + k / 2, r, .46, 88 + 5 * pos)
        note('violoncelles', t0, r + 12, par * .97, 92)
        note('violoncelles', t0, r + 19, par * .97, 78)
        note('timbales', t0, pres(pc, 40), .8, 100)
        if pos >= 2:
            for g in ('guitare_g', 'guitare_d'):
                for o in (12, 19, 24):
                    note(g, t0, r + o, par * .9, 84 + 10 * (pos - 2))
    for q in range(4):                                      # tambours graves, sans caisse claire
        note('batterie', t + q, 36, .3, 92 + 6 * pos)
        note('batterie', t + q, 41, .3, 72 + 6 * pos)
        if pos >= 1:
            note('batterie', t + q + .5, 43, .3, 58 + 8 * pos)
    if pos == 3:                                            # la montée vers le thème en grand
        for k in range(12):
            note('batterie', t + 1 + k / 4, 38, .25, 40 + 6 * k)


def fond(sec, t, acc, pos, long_):
    parts = [accord(a) for a in acc.split('/')]
    par = 4 / len(parts)
    calme = sec == 'P' or sec == 'P2'
    for i, (pc, gamme) in enumerate(parts):
        t0 = t + i * par
        r = pres(pc, 28)
        q5, tierce = 7, gamme[1]
        # cordes qui ondulent en croches
        base = pres(pc, 53)
        s = 8 if tierce == 3 or (calme and pc == 0) else 9   # demi-ton sombre seulement là où la mélodie le permet
        motif = (0, 7, s, 7, 12, 7, s, 7) if par == 4 else (0, 7, s, 7)
        for k, o in enumerate(motif):
            note('ostinato', t0 + k / 2, base + o, .5, 92 if k % 4 == 0 else 74, .003)
            note('altos', t0 + k / 2, base + (o if o != 12 else 12) - 12, .5, 88 if k % 4 == 0 else 68, .003)
        # violoncelles et trombones : l'accord tenu
        note('violoncelles', t0, r + 12, par * .97, 85)
        note('violoncelles', t0, r + 19, par * .97, 72)
        if sec[0] in 'AB' or sec == 'appel':
            for o in (12, 19, 24 + tierce):
                note('trombones', t0, r + o, par * .6, 78)
        # basse en croches
        for k in range(int(par * 2)):
            o = 12 if k % 4 == 3 else 0
            note('basse', t0 + k / 2, r + o, .46, 108 if k % 2 == 0 else 92)
        # guitares : grand accord, puis relances
        for g in ('guitare_g', 'guitare_d'):
            for o in (12, 19, 24):
                note(g, t0, r + o, par * (.9 if calme else .45), 104)
                if not calme:
                    for x in ((1.5, 2, 3, 3.5) if par == 4 else (1.5,)):
                        note(g, t0 + x, r + o, .4, 90)
        note('timbales', t0, pres(pc, 40), .8, 100)
        if calme:
            note('timbales', t0 + 1.5, pres(pc, 40), .5, 85)
        # harpe : arpège lent qui monte, seulement au début des phrases
        if pos % 4 == 0 and i == 0:
            for k, o in enumerate((0, gamme[1], 7, 12, 12 + gamme[1], 19)):
                note('harpe', t0 + k / 6, pres(pc, 60) + o, 1.5, 80 + 3 * k)


def batterie(sec, t, pos, long_, vide):
    der = pos == long_ - 1
    if pos % 4 == 0:
        note('cymbales', t, 49 if pos % 8 == 0 else 57, 3, 100 if pos == 0 else 78)
    lourd = sec[0] == 'P'
    for q in range(4):
        x = t + q
        fin = (der and q >= 2) or (vide and q >= 1)
        if q % 2 == 0:
            note('batterie', x, 36, .3, 120)
            if q == 2 or sec[0] == 'D':
                note('batterie', x + .5, 36, .3, 98)
        elif not fin:
            note('batterie', x, 38, .3, 116)
        if lourd and not fin:
            note('batterie', x, 41, .3, 95)
            note('batterie', x + .5, 43, .3, 78)
        if fin:
            for k in range(2 if vide and q < 3 else 4 if q == 3 else 2):
                pas = .25 if q == 3 else .5
                note('batterie', x + k * pas, (48, 47, 43, 41)[(k + q) % 4], .3, 92 + 5 * k)
                if k % 2 == 0:
                    note('batterie', x + k * pas, 38, .3, 90 + 6 * q)
        elif pos % 4 == 3 and q == 3:
            for k in range(2):
                note('batterie', x + k / 2, (47, 43)[k], .3, 100)


def composer():
    m = 0
    for sec, mel, acc in SECTIONS:
        acc = acc.split()
        assert len(acc) == len(mel), sec
        for pos, (me, ac) in enumerate(zip(mel, acc)):
            t = 4 * (m + pos)
            if sec == 'descente':
                if pos == 0:
                    descente(t)
                continue
            if sec == 'sombre':
                sombre(t, me, ac, pos)
                continue
            melodie(sec, t, me)
            fond(sec, t, ac, pos, len(mel))
            batterie(sec, t, pos, len(mel), me == '' and sec[0] == 'P')
        m += len(mel)
    # réponse des cuivres graves dans la mesure sans mélodie, et montée finale vers le retour au début
    for i, (sec, mel, _) in enumerate(SECTIONS):
        t = 4 * sum(len(x[1]) for x in SECTIONS[:i])
        for pos, me in enumerate(mel):
            if me == '' and sec[0] == 'P':
                for q, n in ((0, 48), (1, 48), (1.5, 51), (2, 53), (2.5, 54), (3, 55), (3.5, 58)):
                    for inst, o in (('trombones', 0), ('cors', 12), ('cuivres', 12), ('ostinato', 12)):
                        note(inst, t + 4 * pos + q, n + o, .45, 106)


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
            g = np.interp(np.arange(N) / SR / B, (0, .05, 11.6, 14, 28, NB - .05, NB), (1.7, 1.7, 2, 1.6, 1, 1, 1.7))
            y = y * g[:, None]
        if i in ('basse', 'violoncelles', 'trombones', 'cors'):   # la note tenue qui enfle
            g = np.interp(np.arange(N) / SR / B, (0, 7.9, 8, 11.9, 12), (1, 1, .22, .6, 1))
            y = y * g[:, None]
        S[i] = y
        sec += y
        env += rev * y
    y = sec + .42 * salle(env)
    y *= 10 ** (-14.5 / 20) / np.sqrt(np.mean(y ** 2))
    y = np.tanh(y * 1.25) / 1.25
    y *= min(1, .89 / np.abs(y).max())
    with wave.open(OUT + 'Mario_boucle.wav', 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((y * 32767).astype('<i2').tobytes())
    np.savez(OUT + 'pistes.npz', **{k: v.astype('f4') for k, v in S.items()})
    print('durée', N / SR, 'raccord', np.abs(y[0] - y[-1]).max(), 'pas habituel', np.abs(np.diff(y, axis=0)).std())


main()
