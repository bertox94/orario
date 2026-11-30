"""«Fai l'orario stanotte»: le scuole per cui il Raspberry, di notte, cerca l'orario a lungo (due ore l'una invece dei
cinque minuti di una prova di giorno). Si sceglie la scuola dalla sua pagina; la notte il sito fa partire una prova
per ognuna, una dopo l'altra, e la mattina l'orario e' tra «Gli orari fatti» della scuola.

- L'elenco delle scuole scelte sta in lavoro/notte.json. Una scuola esce dall'elenco quando la sua prova parte: vale
  per una notte sola.
- Un orologio guarda ogni mezzo minuto: se e' notte (dalle 23 alle 6), c'e' una scuola in elenco e nessuna prova sta
  girando, fa partire la prossima. Una scuola scelta a notte gia' cominciata parte subito.
- La prova e' una prova come le altre (prove.py), con piu' tempo: si ferma prima se arriva all'orario migliore
  possibile, e si puo' fermare a mano.
"""
import datetime
import os
import threading
import time

from . import archivio, prove, scuole

INIZIO, FINE = 23, 6   # la notte: dalle 23 alle 6
# i secondi che ogni scuola ha di notte (o quelli della variabile SITO_TEMPO_NOTTE)
TEMPO = int(os.environ.get('SITO_TEMPO_NOTTE') or 2 * 3600)
_lock = threading.Lock()
_orologio = {'partito': False}


def _file():
    return archivio.percorso('notte.json')


def scelte():
    """I numeri delle scuole scelte per la notte, nell'ordine in cui partiranno."""
    return archivio.leggi(_file(), [])


def scegli(numero):
    """Mette la scuola tra quelle della notte (in fondo)."""
    with _lock:
        elenco = scelte()
        if numero not in elenco:
            archivio.scrivi(_file(), elenco + [numero])


def togli(numero):
    with _lock:
        archivio.scrivi(_file(), [n for n in scelte() if n != numero])


def di_notte(adesso=None):
    ora = (adesso or datetime.datetime.now()).hour
    return ora >= INIZIO or ora < FINE


def prossima():
    """Se e' il momento, fa partire la prova della prossima scuola in elenco. Ritorna il numero della prova, o None.
    Una scuola che non c'e' piu', o i cui dati hanno dei problemi, esce dall'elenco senza prova."""
    with _lock:
        elenco = scelte()
        if not elenco or not di_notte() or prove.in_corso() is not None:
            return None
        numero = elenco[0]
        archivio.scrivi(_file(), elenco[1:])
    s = scuole.scuola(numero)
    if not s or scuole.problemi(s['dati']):
        return None
    try:
        return prove.avvia({'scuola': numero, 'nome': s['nome'], 'notte': True}, scuole.testo(s['dati']), TEMPO)
    except ValueError:   # (una prova e' partita nel frattempo: la scuola torna in elenco)
        scegli(numero)
        return None


def all_avvio():
    """Fa partire l'orologio della notte (una volta sola)."""
    if _orologio['partito']:
        return
    _orologio['partito'] = True

    def gira():
        while True:
            try:
                prossima()
            except Exception:   # (l'orologio non si deve fermare per un errore)
                pass
            time.sleep(30)
    threading.Thread(target=gira, daemon=True).start()
