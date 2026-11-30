"""I due metodi insieme: HiGHS (esatto.py) e CP-SAT (cpsat.py) cercano l'orario dello stesso caso nello stesso momento,
ognuno in un processo suo, e di ognuno si tengono l'esito e il tempo.

Perche' tutti e due: nessuno dei due e' meglio dell'altro in tutto, e inciampano su casi diversi. Basta che uno dia
una risposta certa («trovato» o «impossibile») e il caso e' deciso; l'altro continua comunque fino alla sua risposta
o al suo tempo, cosi' si vede sempre come vanno tutti e due.

Che cosa esce (lo «stato dei metodi», che finisce nello stato scritto da __main__.py):
    {"esito": "in corso" | "trovato" | "impossibile" | "limite di tempo" | "contraddizione",
     "risolto_da": nome del metodo che ha dato per primo una risposta certa (se c'e'),
     "secondi": quando e' arrivata quella risposta (o, se non c'e', quando hanno finito tutti),
     "orario", "aule", "verifica": del migliore orario trovato (il primo, se le ore buche sono un obbligo),
     "costo", "fuori", "giornate", "ottimo": con delle preferenze (scuola.py): il costo dell'orario (le giornate di
         docente fuori da una preferenza, pesate), quante sono, su quante giornate di lezione, e se e' dimostrato
         che meno di cosi' non si puo',
     "metodi": {nome: {"esito", "secondi", "verificato", "costo", "ottimo", "partito_da"}, ...}}
Un metodo puo' anche risultare «non installato» (manca OR-Tools: si va avanti con l'altro), «errore», o «fermato»
(l'altro aveva gia' l'orario migliore possibile).
«Contraddizione»: uno ha trovato un orario valido e l'altro dice che non esiste. Uno dei due sbaglia: e' un allarme.

Con le ore buche come preferenza un metodo puo' mandare un orario prima di aver finito (il primo che trova, e poi
quelli migliori): l'orario si vede subito, mentre i metodi continuano a migliorarlo fino alla fine del tempo.

La staffetta (29 novembre 2026, richiesta di Alb). Con delle preferenze, ogni orario di HiGHS che costa meno di quello
che CP-SAT ha in mano (il primo, e poi quelli migliori: 30 novembre) si passa a CP-SAT, che riparte da quello
(cpsat.py) e lo migliora; nei suoi dati c'e' allora "partito_da": "highs". E quando c'e' un orario di cui e'
dimostrato che meglio non si puo', chi sta ancora cercando si ferma: il suo esito e' «fermato». Misurato su GitHub: HiGHS trova quasi sempre un primo orario, CP-SAT in
94 casi su 480 in 30 secondi nessuno, ma quando ne ha uno lo porta a zero giornate fuori regola piu' spesso.
"""
import importlib.util
import multiprocessing
import queue
import signal
import time

from . import verifica
from .scuola import ha_preferenze

TROVATO, IMPOSSIBILE, LIMITE_DI_TEMPO, CONTRADDIZIONE = 'trovato', 'impossibile', 'limite di tempo', 'contraddizione'
FERMATO = 'fermato'   # un metodo fermato perche' l'altro aveva gia' l'orario migliore possibile
# i metodi, nell'ordine in cui si mostrano: il nome breve, come si scrive, il modulo, e il pacchetto che gli serve
METODI = (('highs', 'HiGHS', 'esatto', 'scipy'), ('cpsat', 'CP-SAT', 'cpsat', 'ortools'))


def _lavora(modulo, scuola, tempo, risposte, nome, partenza_da, in_piu=None):
    """Dentro il processo di un metodo: cerca l'orario e mette nella coda gli orari che trova strada facendo
    («intanto») e alla fine la sua risposta («fine»). `partenza_da`: per CP-SAT, la coda da cui gli puo' arrivare un
    orario da cui ripartire; se riparte lo dice («partito»)."""
    try:
        in_piu = dict(in_piu or {})
        if partenza_da is not None:
            in_piu.update(partenza_da=partenza_da, partito=lambda: risposte.put((nome, 'partito', None, None, None, False)))
        esito, orario, aule, _, ottimo = importlib.import_module('orario.' + modulo).risolvi(
            scuola, tempo, lambda orario, aule: risposte.put((nome, 'intanto', TROVATO, orario, aule, False)), **in_piu)
        risposte.put((nome, 'fine', esito, orario, aule, ottimo))
    except Exception as e:   # un metodo che si rompe non deve fermare l'altro
        risposte.put((nome, 'fine', 'errore: %s' % e, None, None, False))


def risolvi(scuola, tempo=300, a_ogni_passo=None):
    """Lancia i metodi installati sulla scuola, ognuno con `tempo` secondi, e ritorna lo stato dei metodi (vedi in
    cima). `a_ogni_passo`, se c'e', e' chiamata con lo stato a ogni novita' (un metodo che risponde, o che manda un
    orario migliore): serve a chi vuole mostrare la prima risposta senza aspettare la fine."""
    partenza = time.time()
    stato = {'esito': 'in corso', 'secondi': 0, 'metodi': {}}
    risposte, processi = multiprocessing.Queue(), {}
    # la staffetta: la coda per passare a CP-SAT il primo orario di HiGHS (solo con le ore buche come preferenza)
    staffetta = multiprocessing.Queue() if ha_preferenze(scuola) else None
    # 1. un processo per ogni metodo installato
    installati = [nome for nome, _, _, pacchetto in METODI if importlib.util.find_spec(pacchetto) is not None]
    # i ruoli, quando ci sono tutti e due (e la scuola ha delle preferenze): HiGHS da' gli orari di partenza, a
    # domande si'/no, e poi si ferma; a migliorare ci pensa CP-SAT, che per questo ha tutti i processori
    in_piu = {'highs': {'migliora': 'cpsat' not in installati},
              'cpsat': {'fili': min(4, multiprocessing.cpu_count())}}
    for nome, _, modulo, pacchetto in METODI:
        if nome not in installati:
            stato['metodi'][nome] = {'esito': 'non installato', 'secondi': 0}
            continue
        stato['metodi'][nome] = {'esito': 'in corso', 'secondi': 0}
        processi[nome] = multiprocessing.Process(
            target=_lavora, args=(modulo, scuola, tempo, risposte, nome, staffetta if nome == 'cpsat' else None,
                                  in_piu[nome] if ha_preferenze(scuola) else None),
            daemon=True)
        processi[nome].start()

    # se chi ci ha lanciato ci ferma (il sito, con «Ferma»), si fermano anche i processi dei metodi
    def fermati(*_):
        for p in processi.values():
            p.terminate()
        raise SystemExit(1)
    try:
        vecchio = signal.signal(signal.SIGTERM, fermati)
    except ValueError:   # (non siamo nel filo principale: niente da fare)
        vecchio = None

    # 2. le risposte, man mano che arrivano
    attesi = set(processi)
    while attesi:
        try:
            nome, tipo, esito, orario, aule, ottimo = risposte.get(timeout=1)
        except queue.Empty:
            # un processo morto senza rispondere (ucciso dal sistema, per esempio): non lo si aspetta piu'
            for morto in [n for n in attesi if not processi[n].is_alive()]:
                attesi.discard(morto)
                stato['metodi'][morto] = {'esito': 'errore: il processo si è chiuso',
                                          'secondi': round(time.time() - partenza, 2)}
            continue
        adesso = round(time.time() - partenza, 2)
        suo = stato['metodi'][nome]
        if tipo == 'fine':
            attesi.discard(nome)
            suo.update(esito=esito, secondi=adesso)
        if tipo == 'partito':
            suo['partito_da'] = 'highs'
        if orario:
            # ogni orario trovato si ricontrolla, di chiunque sia; con le ore buche come preferenza ha un costo
            controllo = verifica.verifica(scuola, orario, aule)
            suo['verificato'] = bool(controllo['ok'])
            costo = controllo.get('preferenze', {}).get('costo')
            if costo is not None:
                suo.update(costo=costo, ottimo=bool(ottimo) or costo == 0)
            # nello stato va l'orario migliore: il primo valido, e poi ogni orario valido che costa meno
            if controllo['ok'] and ('orario' not in stato or (costo is not None and costo < stato['costo'])):
                stato.update(orario=orario, aule=aule, verifica=controllo)
                if costo is not None:
                    stato.update(costo=costo, fuori=controllo['preferenze']['fuori'],
                                 giornate=controllo['preferenze']['giornate'])
                if 'trovato_a' not in stato:
                    stato.update(trovato_a=adesso, trovato_da=nome)
            elif 'orario' not in stato:
                stato.update(orario=orario, aule=aule, verifica=controllo)   # (un orario non valido: si deve vedere)
            # la staffetta: ogni orario valido di HiGHS che costa meno di quello che CP-SAT ha in mano va a CP-SAT,
            # che riparte da li' (cpsat.py)
            if nome == 'highs' and staffetta is not None and controllo['ok'] and costo and 'cpsat' in attesi \
                    and costo < stato['metodi']['cpsat'].get('costo', costo + 1):
                staffetta.put(orario)
        _tira_le_somme(stato, finito=not attesi, adesso=adesso)
        # con delle preferenze: quando c'e' un orario di cui e' dimostrato che meglio non si puo' (costa zero, o un
        # metodo lo ha dimostrato), chi sta ancora cercando si ferma: non ha piu' niente da trovare
        if attesi and stato.get('ottimo') and stato['esito'] == TROVATO:
            for altro in sorted(attesi):
                processi[altro].terminate()
                stato['metodi'][altro].update(esito=FERMATO, secondi=adesso)
            attesi.clear()
            _tira_le_somme(stato, finito=True, adesso=adesso)
        if a_ogni_passo and attesi:
            a_ogni_passo(stato)
    if not processi:
        _tira_le_somme(stato, finito=True, adesso=0)
    if vecchio is not None:
        signal.signal(signal.SIGTERM, vecchio)
    return stato


def _tira_le_somme(stato, finito, adesso):
    """L'esito del caso, da quello che i metodi hanno detto fin qui."""
    esiti = {nome: m['esito'] for nome, m in stato['metodi'].items()}
    valido = 'orario' in stato and stato['verifica']['ok']
    impossibile = [n for n, e in esiti.items() if e == IMPOSSIBILE]
    if valido and impossibile:
        stato['esito'] = CONTRADDIZIONE
    elif 'orario' in stato:
        stato['esito'] = TROVATO
    elif impossibile:
        stato['esito'] = IMPOSSIBILE
    elif finito:
        stato['esito'] = LIMITE_DI_TEMPO
    # con la preferenza: l'orario e' il migliore possibile se costa zero, o se un metodo lo ha dimostrato per quel costo
    if 'costo' in stato:
        stato['ottimo'] = stato['costo'] == 0 or any(
            m.get('ottimo') and m.get('costo') == stato['costo'] and m['esito'] == TROVATO
            for m in stato['metodi'].values())
    # chi ha risposto per primo, e quando (si scrive una volta sola)
    if stato['esito'] != 'in corso' and 'risolto_da' not in stato:
        if 'trovato_a' in stato:
            stato.update(risolto_da=stato['trovato_da'], secondi=stato['trovato_a'])
        elif impossibile:
            primo = min(impossibile, key=lambda n: stato['metodi'][n]['secondi'])
            stato.update(risolto_da=primo, secondi=stato['metodi'][primo]['secondi'])
        else:
            stato['secondi'] = adesso
