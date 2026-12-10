#!/usr/bin/env python3
"""I test delle regole: le regole dell'orario funzionano? Un orario giusto viene accettato, e uno sbagliato rifiutato?
Lo lancia GitHub insieme ai test sui casi (.github/workflows/test.yml); si puo' lanciare anche a mano.

Le regole (le otto di scuola.py, piu' la nona: le lezioni bloccate a mano) sono scritte tre volte, in tre modi diversi e senza niente in comune:
- nella verifica (orario/verifica.py): il controllo diretto, cella per cella;
- nei conti di HiGHS (orario/esatto.py): somme che devono stare tra due numeri;
- nel modello di CP-SAT (orario/cpsat.py): «esattamente uno», «se questo allora quello», tabelle.
Se una delle tre fosse sbagliata (una regola dimenticata, o troppo stretta) le altre due non sarebbero d'accordo con
lei. Il test cerca proprio questo disaccordo:

1. per alcune scuole c'e' un orario giusto, fisso, nel file regole_orari.json (lo si e' fatto una volta sola, con
   --crea-orari: durante il test non si chiede niente a nessun risolutore; la verifica controlla solo che quegli
   orari siano ancora giusti, e se no il test si ferma e dice di rifare il file);
2. da ogni orario giusto se ne fanno migliaia di rovinati: due lezioni scambiate, una lezione tolta, una al posto di
   un'altra. Quasi tutti violano qualche regola; alcuni restano giusti. La verifica dice di ognuno che cosa viola;
3. se ne scelgono alcuni: quelli rimasti giusti, e per ogni regola quelli che violano SOLO quella (sono i piu'
   utili: chi li rifiuta lo fa per quella regola, non per un'altra), piu' alcuni che ne violano diverse;
4. ogni orario scelto si fa giudicare ai due metodi. Devono dire come la verifica: accettato o rifiutato;
5. con delle preferenze i tre devono anche dare all'orario lo stesso costo (le giornate fuori da una preferenza,
   ognuna con il suo peso).
Una regola per cui non si trova nemmeno un orario che viola solo lei non e' stata messa alla prova: e' un allarme.

Meta' delle scuole si provano con tutte le regole come obbligo, meta' con quelle che una scuola puo' allentare (le
ore buche, l'ora di ingresso, l'ora di uscita) come preferenza. Nelle prime il massimo di materie al giorno si abbassa da 4 a
MATERIE: cosi' la regola stringe, e un orario rovinato la puo' violare (con il massimo di 4 non succederebbe quasi
mai: pochi docenti hanno piu' di quattro materie). In tutte, sempre nel file, si bloccano a mano
BLOCCATE lezioni nella cella dove le ha messe quell'orario (che quindi resta giusto): un orario rovinato che ne sposta
una viola la regola 9.

    python3 prove/regole.py --esce regole.json     fa il test e scrive il risultato
    python3 prove/regole.py --riepilogo regole.json   il riepilogo in Markdown; esce con 1 se c'e' un disaccordo
    python3 prove/regole.py --crea-orari             riscrive regole_orari.json (dopo una modifica a una regola o a SCUOLE)
"""
import argparse
import importlib.util
import json
import os
import random
import sys

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RADICE)

# le scuole su cui si prova (seme, classi, regole allentabili fisse o preferenze): piccole e medie, tutte con un
# orario. (Fino al 7 dicembre 2026 sette erano senza docenti in ritardo: da allora i ritardi ci sono sempre, e sono gli
# stessi semi e classi con i ritardi. Fino al 10 dicembre c'era anche seme 0 con 11 classi, che con le regole fisse e
# MATERIE = 2 non ha un orario: tolta.) Gli orari giusti di queste scuole sono in ORARI.
SCUOLE = ((0, 3, 'obbligo'), (10, 3, 'preferenza'), (6, 4, 'obbligo'), (0, 5, 'preferenza'), (2, 6, 'obbligo'),
          (4, 7, 'preferenza'), (9, 9, 'preferenza'), (0, 13, 'obbligo'), (2, 12, 'preferenza'))
ROVINATI = 5000         # quanti orari rovinati si fanno da ogni orario giusto (li guarda solo la verifica)
PER_REGOLA = 6          # di questi, quanti se ne scelgono per ogni regola tra quelli che violano solo lei
MATERIE = 2             # nelle scuole provate con tutte le regole fisse: il massimo di materie al giorno
GIUSTI, MISTI = 6, 12   # e quanti tra quelli rimasti giusti, e tra quelli che violano piu' regole
BLOCCATE = 8            # quante lezioni si bloccano a mano in ogni scuola (dall'orario giusto)
ORARI = os.path.join(RADICE, 'prove', 'regole_orari.json')   # gli orari giusti di partenza, fissi (--crea-orari)
NOMI = ('Le ore', 'Una classe per volta', 'A scuola', 'In una classe', 'Le materie', 'La giornata del docente',
        'La giornata della classe', 'Le aule', 'Le lezioni bloccate')


def rovina(s, orario, caso):
    """Un orario rovinato: da una a tre modifiche a caso."""
    C, o = len(s['classi']), list(orario)
    for _ in range(caso.choice((1, 1, 2, 3))):
        tipo, cella = caso.random(), caso.randrange(len(o))
        k = cella % C
        if tipo < .12 and o[cella] >= 0:
            # due lezioni della stessa classe e dello stesso docente, ma di materie diverse, scambiate: cambia solo
            # quali materie il docente insegna in quei giorni (e' il modo di violare solo la regola delle materie)
            voce = s['voci'][o[cella]]
            altre = [i for i in range(k, len(o), C) if o[i] >= 0 and s['voci'][o[i]][1:3] == voce[1:3]
                     and s['voci'][o[i]][4] != voce[4]]
            if altre:
                altra = caso.choice(altre)
                o[cella], o[altra] = o[altra], o[cella]
        elif tipo < .5:    # due celle della stessa classe scambiate
            altra = caso.randrange(len(o) // C) * C + k
            o[cella], o[altra] = o[altra], o[cella]
        elif tipo < .7:    # una lezione tolta: un'ora buca
            o[cella] = -1
        elif tipo < .9:    # un'altra lezione della stessa classe
            o[cella] = caso.choice([v for v, voce in enumerate(s['voci']) if voce[0] == k])
        else:              # una lezione di un'altra classe
            o[cella] = caso.randrange(len(s['voci']))
    return o


def giudizio_della_verifica(s, conti, orario):
    """Che cosa dice la verifica: (le regole violate, il costo dell'orario o None). Le aule di ogni
    lezione le sceglie lo stesso passaggio che le sceglie per un orario vero; se non bastano, e' violata la regola 8."""
    from orario import verifica
    try:
        aule = conti.aule(orario)
    except (IndexError, KeyError):
        aule = None
    v = verifica.verifica(s, orario, aule or [0] * len(orario))
    violate = [i for i, c in enumerate(v['controlli']) if not c[1] and i != 7]
    if aule is None or not v['controlli'][7][1]:
        violate.append(7)
    return sorted(violate), v.get('preferenze', {}).get('costo')


def scuola_di_prova(seme, classi, modo):
    """La scuola su cui si prova: il caso del seme, con le regole allentabili tutte fisse o tutte preferenze."""
    from orario import genera, scuola
    s = dict(scuola.leggi_testo(genera.genera(seme, classi)), ore_buche=modo, entrata=modo, uscita=modo)
    if modo == scuola.OBBLIGO:
        s['materie_al_giorno'] = MATERIE   # (il massimo di materie al giorno, abbassato: vedi in cima)
    else:
        # con le preferenze: pesi diversi tra loro, e un docente su tre con l'ingresso o l'uscita come vincolo suo
        s['pesi'] = {'ore_buche': 1, 'entrata': 3, 'uscita': 2}
        s['docenti'] = [d[:4] + [(0, scuola.ENTRATA_FISSA, scuola.USCITA_FISSA)[t % 3]]
                        for t, d in enumerate(s['docenti'])]
    return s


def crea_orari(tempo=120):
    """Scrive ORARI: per ogni scuola di SCUOLE un orario giusto e le lezioni bloccate. Si lancia a mano, una volta
    sola (--crea-orari): e' l'unico punto in cui il test usa un risolutore."""
    from orario import esatto
    caso, scuole = random.Random(7), []
    for seme, classi, modo in SCUOLE:
        s = scuola_di_prova(seme, classi, modo)
        esito, giusto, *_ = esatto.risolvi(s, tempo, migliora=False)   # (basta un orario giusto, non il migliore)
        print('seme %d, %d classi: %s' % (seme, classi, esito), flush=True)
        if not giusto:   # una scuola di SCUOLE deve avere un orario: se no si toglie da SCUOLE (o si da' piu' tempo)
            raise SystemExit('seme %d, %d classi: nessun orario (%s); il file non e\' stato scritto' % (seme, classi, esito))
        # le lezioni bloccate a mano: alcune celle dell'orario giusto, in classi e ore a caso (regola 9)
        C, O = len(s['classi']), len(s['ore'])
        lezioni = [cella for cella, v in enumerate(giusto) if v >= 0]
        bloccate = sorted([giusto[cella], cella // C // O, cella // C % O]
                          for cella in caso.sample(lezioni, min(BLOCCATE, len(lezioni))))
        scuole.append({'seme': seme, 'classi': classi, 'modo': modo, 'orario': [int(v) for v in giusto],
                       'bloccate': [[int(x) for x in b] for b in bloccate]})
    with open(ORARI, 'w') as f:
        json.dump(scuole, f, separators=(',', ':'))
        f.write('\n')
    print('%d scuole in %s' % (len(scuole), ORARI))


def esegui():
    from orario import esatto
    metodi = {'highs': esatto}
    if importlib.util.find_spec('ortools') is not None:
        from orario import cpsat
        metodi['cpsat'] = cpsat
    caso = random.Random(7)
    r = {'metodi': sorted(metodi), 'scuole': 0, 'orari': 0,
         'giusti': {'orari': 0, **{m: 0 for m in metodi}},                               # accettati da ogni metodo
         # di ogni regola: gli orari che la violano, quanti violano solo lei, e i rifiutati da ogni metodo
         'regole': [{'regola': n, 'orari': 0, 'solo': 0, **{m: 0 for m in metodi}} for n in NOMI],
         'preferenza': {'orari': 0, **{m: 0 for m in metodi}},                           # stesso conto delle giornate
         'diversi': []}
    with open(ORARI) as f:
        fissi = json.load(f)
    for fisso in fissi:
        seme, classi, modo, giusto = fisso['seme'], fisso['classi'], fisso['modo'], fisso['orario']
        s = scuola_di_prova(seme, classi, modo)
        s['bloccate'] = [list(b) for b in fisso['bloccate']]
        conti = esatto._Conti(s)
        # l'orario del file deve essere giusto per la verifica: se no il file e' vecchio (una regola o il
        # generatore sono cambiati) e va rifatto con --crea-orari. Nessun risolutore qui.
        if giudizio_della_verifica(s, conti, giusto)[0]:
            raise SystemExit('seme %d, %d classi: l\'orario di %s non e\' piu\' giusto per la verifica: rifarlo '
                             'con python3 prove/regole.py --crea-orari' % (seme, classi, os.path.basename(ORARI)))
        r['scuole'] += 1
        nome = 'seme %d, %d classi, regole allentabili: %s' % (seme, classi, modo)
        # gli orari rovinati, giudicati dalla verifica; poi la scelta (vedi in cima, punto 3)
        scelti, quanti = [(giusto,) + giudizio_della_verifica(s, conti, giusto)], {}
        for _ in range(ROVINATI):
            orario = rovina(s, giusto, caso)
            violate, fuori = giudizio_della_verifica(s, conti, orario)
            gruppo, posti = ('giusti', GIUSTI) if not violate else (violate[0], PER_REGOLA) if len(violate) == 1 \
                else ('misti', MISTI)
            if quanti.get(gruppo, 0) < posti:
                quanti[gruppo] = quanti.get(gruppo, 0) + 1
                scelti.append((orario, violate, fuori))
        for n, (orario, violate, fuori) in enumerate(scelti):
            r['orari'] += 1
            if len(violate) == 1:
                r['regole'][violate[0]]['solo'] += 1
            if not violate:
                r['giusti']['orari'] += 1
            for i in violate:
                r['regole'][i]['orari'] += 1
            if not violate and fuori is not None:
                r['preferenza']['orari'] += 1
            for m, modulo in metodi.items():
                accettato, costo = modulo.accetta(s, orario)
                if accettato != (not violate):
                    r['diversi'].append('%s, orario %d: per la verifica %s, %s lo %s' % (
                        nome, n, 'è giusto' if not violate else 'viola: ' + ', '.join(NOMI[i] for i in violate),
                        m, 'accetta' if accettato else 'rifiuta'))
                    continue
                if not violate:
                    r['giusti'][m] += 1
                for i in violate:
                    r['regole'][i][m] += 1
                if not violate and fuori is not None:
                    if costo == fuori:
                        r['preferenza'][m] += 1
                    else:
                        r['diversi'].append('%s, orario %d: per la verifica questo orario costa %d, per %s %s'
                                            % (nome, n, fuori, m, costo))
        print('%s: fatto (%d orari finora, %d disaccordi)' % (nome, r['orari'], len(r['diversi'])), flush=True)
    return r


def riepilogo(r):
    """Il riepilogo in Markdown, e se c'e' un allarme (un disaccordo, o una regola mai messa alla prova)."""
    titoli = {'highs': 'HiGHS', 'cpsat': 'CP-SAT'}
    metodi = r['metodi']
    mai = [x['regola'] for x in r['regole'] if not x['solo']]
    t = ['## Le regole', '',
         '%d scuole, %d orari (giusti e rovinati a caso), ognuno giudicato dalla verifica%s.' % (
             r['scuole'], r['orari'], ''.join(', da ' + titoli[m] for m in metodi)), '',
         '| | Orari | Solo questa regola | ' + ' | '.join(titoli[m] for m in metodi) + ' |',
         '|---|---|---|' + '---|' * len(metodi),
         '| Orari giusti: accettati | %d | | %s |' % (r['giusti']['orari'], ' | '.join(str(r['giusti'][m]) for m in metodi))]
    for x in r['regole']:
        t.append('| Violano «%s»: rifiutati | %d | %d | %s |' % (x['regola'], x['orari'], x['solo'], ' | '.join(str(x[m]) for m in metodi)))
    t.append('| Preferenze: stesso conto | %d | | %s |' % (
        r['preferenza']['orari'], ' | '.join(str(r['preferenza'][m]) for m in metodi)))
    if 'cpsat' not in metodi:
        t += ['', 'CP-SAT non è installato: qui il suo modello non è stato provato.']
    t += ['', '**Disaccordi**: %s.' % (len(r['diversi']) or 'nessuno')] + ['- ' + d for d in r['diversi'][:20]]
    if mai:
        t += ['', '**Regole non messe alla prova** (nessun orario viola solo quella): %s.' % ', '.join(mai)]
    return '\n'.join(t) + '\n', bool(r['diversi'] or mai)


def main():
    ap = argparse.ArgumentParser(description='I test delle regole.')
    ap.add_argument('--esce', help='il file dove scrivere il risultato (JSON)')
    ap.add_argument('--riepilogo', metavar='FILE', help='scrive il riepilogo di questo risultato')
    ap.add_argument('--crea-orari', action='store_true',
                    help='riscrive %s (gli orari giusti di partenza) con HiGHS' % os.path.basename(ORARI))
    a = ap.parse_args()
    if a.crea_orari:
        crea_orari()
        return 0
    if a.riepilogo:
        with open(a.riepilogo) as f:
            testo, allarme = riepilogo(json.load(f))
        sys.stdout.write(testo)
        return 1 if allarme else 0
    r = esegui()
    if a.esce:
        with open(a.esce, 'w') as f:
            json.dump(r, f)
    sys.stdout.write(riepilogo(r)[0])
    return 0


if __name__ == '__main__':
    sys.exit(main())
