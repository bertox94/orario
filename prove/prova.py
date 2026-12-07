#!/usr/bin/env python3
"""La prova del programma: genera un elenco di casi, ne cerca l'orario e controlla i risultati.

    python3 prove/prova.py              confronta con prove/attesi.json
    python3 prove/prova.py --aggiorna   riscrive prove/attesi.json (dopo una modifica voluta)

Per ogni caso (seme, classi) guarda tre cose:
- l'impronta del caso generato: se cambia, e' cambiato il generatore (e con lui tutti i casi);
- l'esito: «trovato» o «impossibile», dato dai due metodi insieme (orario/insieme.py: basta che uno risponda). Per
  lo stesso caso e' sempre lo stesso: se cambia, e' cambiato un metodo.
  «Limite di tempo» invece non e' una risposta (dipende dal computer): un caso che finisce al limite, qui o nei
  risultati attesi, non si confronta, e alla fine si dice quanti sono;
- se l'orario trovato passa la verifica.
I tempi non si confrontano: cambiano da un computer all'altro.
"""
import hashlib
import json
import os
import sys

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RADICE)
from orario import genera, insieme, scuola   # noqa: E402 (dopo aver detto dove sta il programma)

ATTESI = os.path.join(RADICE, 'prove', 'attesi.json')
TEMPO = 10    # i secondi che ogni caso ha (un caso che non arriva a rispettare tutte le preferenze li usa tutti,
              # per migliorare l'orario: qui interessano il caso generato, l'esito e la verifica, non il costo)
# i casi: una griglia piccola (semi e classi) e alcuni casi scelti: i due piu' grandi, due che la ricerca di prima
# non risolveva (l'altro, seme 10 con 3 classi, e' nella griglia), e uno impossibile che la ricerca di prima non
# riusciva a dimostrare. (Fino al 7 dicembre 2026 la griglia aveva 6 semi, con e senza ritardi, e i casi erano 54:
# da allora i ritardi ci sono sempre, i semi sono 12 e i casi 53)
CASI = [(seme, classi) for seme in range(12) for classi in (3, 5, 8, 12)] + \
       [(37, 3), (4, 7), (1, 14), (2, 20), (3, 30)]


CERTI = {}   # per ogni metodo: in quanti casi ha dato una risposta certa (None: non e' installato)


def esegui():
    """Per ogni caso: lo genera, lo legge, ne cerca l'orario e lo verifica. Ritorna {nome del caso: risultato}."""
    trovati = {}
    for seme, classi in CASI:
        testo = genera.genera(seme, classi)             # 1. il caso
        s = scuola.leggi_testo(testo)                            # 2. la scuola
        stato = insieme.risolvi(s, TEMPO)                        # 3. i due metodi insieme (e la verifica)
        # il nome del caso e' la chiave in attesi.json
        nome = 'seme %d, %d classi' % (seme, classi)
        trovati[nome] = {'caso': hashlib.sha256(testo.encode()).hexdigest()[:12], 'esito': stato['esito']}
        if 'verifica' in stato:
            trovati[nome]['verificato'] = bool(stato['verifica']['ok'])
        # di ogni metodo si conta in quanti casi ha dato una risposta certa (non si confronta: dipende dal computer)
        for metodo, m in stato['metodi'].items():
            if m['esito'] == 'non installato':
                CERTI[metodo] = None
            else:
                CERTI[metodo] = CERTI.get(metodo, 0) + (m['esito'] in ('trovato', 'impossibile'))
    return trovati


def main():
    # i risultati di adesso; un orario che non passa la verifica si dice comunque
    trovati = esegui()
    non_validi = [k for k, v in trovati.items() if v.get('verificato') is False]
    for k in non_validi:
        print('NON VALIDO  %s: l\'orario trovato non passa la verifica' % k)
    if '--aggiorna' in sys.argv:
        with open(ATTESI, 'w') as f:
            json.dump(trovati, f, indent=1, ensure_ascii=False)
            f.write('\n')
        print('Scritto %s (%d casi).' % (ATTESI, len(trovati)))
        return 1 if non_validi else 0
    # il confronto con i risultati attesi
    with open(ATTESI) as f:
        attesi = json.load(f)
    # i casi finiti al limite di tempo, qui o nei risultati attesi: di quelli si confronta solo il caso generato
    LIMITE = 'limite di tempo'
    al_limite = [k for k in trovati if LIMITE in (trovati[k]['esito'], attesi.get(k, {}).get('esito'))]
    for k in al_limite:
        trovati[k] = dict(attesi.get(k, {}), caso=trovati[k]['caso'])
    # diverso: un caso in piu' o in meno, o con impronta, esito o verifica cambiati
    diversi = [k for k in sorted(set(attesi) | set(trovati)) if attesi.get(k) != trovati.get(k)]
    for k in diversi:
        print('DIVERSO  %s\n  atteso:  %s\n  trovato: %s' % (k, attesi.get(k), trovati.get(k)))
    for metodo, quanti in CERTI.items():
        print('  %s: %s' % (metodo, 'non installato' if quanti is None else 'risposta certa in %d casi' % quanti))
    print('%d casi, %s%s' % (len(trovati), 'tutto come atteso' if not diversi else '%d diversi' % len(diversi),
                             ' (%d al limite di tempo, non confrontati)' % len(al_limite) if al_limite else ''))
    return 1 if diversi or non_validi else 0


if __name__ == '__main__':
    sys.exit(main())
