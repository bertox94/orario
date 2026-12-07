#!/usr/bin/env python3
"""I test sui casi casuali: tanti casi casuali, i due metodi insieme (orario/insieme.py), e un riepilogo.
Lo lancia GitHub (.github/workflows/test.yml); si puo' lanciare anche a mano.

    python3 prove/casi.py --esce risultati.json
        fa girare i casi scritti in prove/casi.json ({"tempo": secondi per caso, "casi": [[seme, classi], ...]}:
        e' il file che la pagina «Test» del sito modifica) e scrive i risultati
    python3 prove/casi.py --semi 0-19 --classi 3-14 --tempo 60 --esce risultati.json
        altri casi, scelti a mano: semi x classi
    ... --parti 4 --parte 2
        solo un quarto dei casi (il secondo): per dividere il lavoro tra piu' macchine
    python3 prove/casi.py --riepilogo risultati-*.json
        mette insieme i risultati e scrive il riepilogo (in Markdown) su stdout; esce con 1 se c'e' un allarme:
        un orario che non passa la verifica, o i due metodi che si contraddicono

Un caso e' (seme, classi): dal 7 dicembre 2026 (richiesta di Alb) ogni caso ha docenti che entrano tardi, e la scelta
«con o senza ritardi» non c'e' piu'. Prima un caso era (seme, classi, ritardi 0 | 1): nei risultati vecchi un caso
«con» (1) e' lo stesso caso di adesso, uno «senza» (0) non c'e' piu' (vedi caso).
"""
import argparse
import collections
import json
import os
import sys
import time

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RADICE)

FILE_DEI_CASI = os.path.join(RADICE, 'prove', 'casi.json')
NOMI = {'highs': 'HiGHS', 'cpsat': 'CP-SAT'}
CERTI = ('trovato', 'impossibile')


def intervallo(testo):
    """«3-14» -> i numeri da 3 a 14; «7» -> solo 7."""
    da, _, a = testo.partition('-')
    return range(int(da), int(a or da) + 1)


def caso(scritto):
    """Un caso come (seme, classi), da come e' scritto: [seme, classi], o come prima del 7 dicembre 2026 [seme,
    classi, ritardi]. Un caso vecchio «senza ritardi» non c'e' piu': None."""
    if len(scritto) > 2 and not scritto[2]:
        return None
    return tuple(scritto[:2])


def casi_e_tempo(semi, classi, tempo):
    """I casi da fare e i secondi per caso: quelli chiesti a mano (semi e classi), se no quelli del file dei casi."""
    with open(FILE_DEI_CASI) as f:
        scritti = json.load(f)
    if semi or classi:
        casi = [(seme, k) for seme in intervallo(semi or '0-19') for k in intervallo(classi or '3-14')]
    else:
        casi = sorted({caso(c) for c in scritti['casi']} - {None})
    return casi, float(tempo or scritti['tempo'])


def esegui(casi, tempo, parti, parte):
    """I casi di questa parte, uno dopo l'altro. Ritorna una riga per caso."""
    from orario import genera, insieme, scuola   # (qui: per il riepilogo i risolutori non servono)
    casi = casi[parte - 1::parti]   # un caso ogni `parti`, partendo dal numero della parte: cosi' ogni parte ha
                                    # casi piccoli e grandi
    righe = []
    for n, (seme, k) in enumerate(casi, 1):
        try:
            s = scuola.leggi_testo(genera.genera(seme, k))
        except ValueError:
            continue   # (un caso che non si riesce a generare non e' un caso)
        stato = insieme.risolvi(s, tempo)
        riga = {'caso': [seme, k], 'esito': stato['esito'], 'secondi': stato['secondi'],
                'risolto_da': stato.get('risolto_da'),
                'verificato': bool(stato['verifica']['ok']) if 'verifica' in stato else None,
                'costo': stato.get('costo'), 'giornate': stato.get('giornate'), 'ottimo': stato.get('ottimo'),
                'metodi': {nome: [m['esito'], m['secondi'], m.get('verificato'), m.get('costo'), m.get('ottimo'),
                                  m.get('partito_da')]
                           for nome, m in stato['metodi'].items()}}
        righe.append(riga)
        print('%3d/%d  seme %2d, %2d classi | %-15s | %s' % (
            n, len(casi), seme, k, riga['esito'],
            ' | '.join('%s: %s %.1f s%s' % (NOMI.get(nome, nome), m[0], m[1], '' if m[3] is None else ' costo %d%s%s' % (m[3], '*' if m[4] else '', ' (da HiGHS)' if m[5] else ''))
                       for nome, m in riga['metodi'].items())),
            flush=True)
    return righe


def riepilogo(righe):
    """Il riepilogo in Markdown, e se c'e' un allarme."""
    righe = sorted(righe, key=lambda r: r['caso'])
    nome_caso = lambda r: 'seme %d, %d classi' % tuple(r['caso'][:2])
    esiti = collections.Counter(r['esito'] for r in righe)
    non_validi = [r for r in righe if r['verificato'] is False or any(m[2] is False for m in r['metodi'].values())]
    contrari = [r for r in righe if r['esito'] == 'contraddizione']
    t = ['# Test dell\'orario', '', '## I casi', '',
         '%d casi: %s.' % (len(righe), ', '.join('%d %s' % (q, e) for e, q in esiti.most_common())), '',
         '| Metodo | Risposta certa | Solo lui | Al limite di tempo | Secondi in tutto |', '|---|---|---|---|---|']
    metodi = [n for n in NOMI if any(n in r['metodi'] for r in righe)]
    # (un metodo non installato si dice nella tabella, ma non entra nel confronto)
    installati = [n for n in metodi if any(r['metodi'].get(n, ['non installato'])[0] != 'non installato' for r in righe)]
    for nome in metodi:
        suoi = [r for r in righe if nome in r['metodi']]
        if suoi and all(r['metodi'][nome][0] == 'non installato' for r in suoi):
            t.append('| %s | non installato | | | |' % NOMI[nome])
            continue
        certo = [r for r in suoi if r['metodi'][nome][0] in CERTI]
        solo = [r for r in certo if not any(m[0] in CERTI for altro, m in r['metodi'].items() if altro != nome)]
        t.append('| %s | %d | %s | %d | %.0f |' % (NOMI[nome], len(certo), len(solo) if len(installati) > 1 else '',
                                                  sum(1 for r in suoi if r['metodi'][nome][0] == 'limite di tempo'),
                                                  sum(r['metodi'][nome][1] for r in suoi)))
    t += ['', '**Allarmi**: %s.' % ('nessuno' if not (non_validi or contrari) else
                                    '%d orari non validi, %d contraddizioni' % (len(non_validi), len(contrari)))]
    for r in non_validi:
        t.append('- ORARIO NON VALIDO: %s' % nome_caso(r))
    for r in contrari:
        t.append('- CONTRADDIZIONE: %s (%s)' % (nome_caso(r), ', '.join('%s %s' % (NOMI.get(n, n), m[0]) for n, m in r['metodi'].items())))
    # le preferenze: quanto costano gli orari, e chi dei due trova il migliore
    con_costo = [r for r in righe if r.get('costo') is not None]
    if con_costo:
        zero = sum(1 for r in con_costo if r['costo'] == 0)
        t += ['', '**Le preferenze (ora di entrata e di uscita, ore buche).** %d orari: %d le rispettano tutte; negli altri %d '
              'in media %.1f giornate di docente fuori su %.0f; il minimo è dimostrato in %d.' % (
                  len(con_costo), zero, len(con_costo) - zero,
                  sum(r['costo'] for r in con_costo if r['costo']) / max(1, len(con_costo) - zero),
                  sum(r['giornate'] for r in con_costo if r['costo']) / max(1, len(con_costo) - zero),
                  sum(1 for r in con_costo if r['ottimo']))]
        due = [r for r in con_costo if all(r['metodi'].get(n, [0, 0, 0, None])[3] is not None for n in NOMI)]
        if due:
            h, p = [r['metodi']['highs'][3] for r in due], [r['metodi']['cpsat'][3] for r in due]
            t += ['', '| Dove tutti e due hanno un orario (%d casi) | HiGHS | CP-SAT |' % len(due), '|---|---|---|',
                  '| Giornate fuori dalle preferenze in tutto | %d | %d |' % (sum(h), sum(p)),
                  '| Casi in cui ha l\'orario migliore | %d | %d |' % (sum(1 for a, b in zip(h, p) if a < b), sum(1 for a, b in zip(h, p) if b < a)),
                  '| Casi in cui dimostra il minimo | %d | %d |' % (sum(1 for r in due if r['metodi']['highs'][4]), sum(1 for r in due if r['metodi']['cpsat'][4]))]
        # la staffetta: i casi in cui CP-SAT e' ripartito dal primo orario di HiGHS (insieme.py)
        passati = [r for r in con_costo if len(r['metodi'].get('cpsat', [])) > 5 and r['metodi']['cpsat'][5]]
        if passati:
            suo = lambda r, n: r['metodi'][n][3] if r['metodi'][n][3] is not None else 10 ** 9
            t += ['', '**La staffetta.** In %d casi CP-SAT, che non aveva ancora un orario, è ripartito dal primo di '
                  'HiGHS: in %d è arrivato a rispettare tutte le preferenze, in %d ha finito con un orario migliore di '
                  'quello di HiGHS, in %d peggiore.' % (
                      len(passati), sum(1 for r in passati if r['metodi']['cpsat'][3] == 0),
                      sum(1 for r in passati if suo(r, 'cpsat') < suo(r, 'highs')),
                      sum(1 for r in passati if suo(r, 'cpsat') > suo(r, 'highs')))]
    senza = [r for r in righe if r['esito'] == 'limite di tempo']
    if senza:
        t += ['', '**Senza risposta** (%d): %s.' % (len(senza), '; '.join(nome_caso(r) for r in senza))]
    # i casi in cui ha risposto uno solo dei due: dove i metodi sono diversi
    if len(installati) > 1:
        diversi = [r for r in righe if len({r['metodi'][n][0] in CERTI for n in installati if n in r['metodi']}) > 1]
        if not diversi:
            t += ['', 'I due metodi hanno risposto negli stessi casi.']
        else:
            t += ['', 'Dove ha risposto uno solo dei due:', '',
                  '| Caso | Esito | ' + ' | '.join(NOMI[n] for n in installati) + ' |', '|---|---|' + '---|' * len(installati)]
            for r in diversi:
                t.append('| %s | %s | %s |' % (nome_caso(r), r['esito'], ' | '.join(
                    '%s %.1f s' % (r['metodi'][n][0], r['metodi'][n][1]) if n in r['metodi'] else '' for n in installati)))
    return '\n'.join(t) + '\n', bool(non_validi or contrari)


def main():
    ap = argparse.ArgumentParser(description='I test sui casi casuali.')
    ap.add_argument('--semi', default='', help='da-a; senza semi e classi: i casi di prove/casi.json')
    ap.add_argument('--classi', default='', help='da-a')
    ap.add_argument('--tempo', default='', help='i secondi per caso; se manca: quelli di prove/casi.json')
    ap.add_argument('--parti', type=int, default=1)
    ap.add_argument('--parte', type=int, default=1)
    ap.add_argument('--esce', help='il file dove scrivere i risultati (JSON)')
    ap.add_argument('--riepilogo', nargs='+', metavar='FILE', help='mette insieme questi risultati e ne scrive il riepilogo')
    a = ap.parse_args()
    if a.riepilogo:
        righe = []
        for file in a.riepilogo:
            with open(file) as f:
                righe += json.load(f)
        testo, allarme = riepilogo(righe)
        sys.stdout.write(testo)
        return 1 if allarme else 0
    partenza = time.time()
    casi, tempo = casi_e_tempo(a.semi, a.classi, a.tempo)
    righe = esegui(casi, tempo, a.parti, a.parte)
    if a.esce:
        with open(a.esce, 'w') as f:
            json.dump(righe, f)
    print('%d casi in %.0f secondi' % (len(righe), time.time() - partenza))
    return 0


if __name__ == '__main__':
    sys.exit(main())
