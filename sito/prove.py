"""Le prove: l'orario di una scuola (scuole.py), fatto in tempo reale. Ognuna sta in lavoro/prove/<numero>/, con info.json (di che caso si tratta e quando e'
partita), caso.txt (il caso, come lo legge il programma) e stato.json (lo stato, scritto dal programma: orario/).
Una alla volta.

Il percorso di una prova:
1. avvia(): si crea la cartella, ci si scrive il caso, si lancia il programma (un processo a parte);
2. il programma scrive stato.json: subito «in corso», poi il risultato;
3. prova(): la pagina chiede lo stato ogni secondo, finche' il processo non e' finito;
4. se il processo finisce senza un risultato la prova risulta «fermata» (da ferma()) o «interrotta»."""
import os
import shutil
import threading
import time

from . import archivio, programma

# i secondi che il programma ha per un caso (o quelli della variabile SITO_TEMPO). Con le ore buche come preferenza un
# caso che non arriva a zero giornate fuori regola li usa tutti per migliorare l'orario: l'orario si vede subito, e
# con «Ferma» si tiene quello che c'e'
TEMPO = int(os.environ.get('SITO_TEMPO') or 300)
# le richieste arrivano da piu' fili insieme: una alla volta qui (rientrante: chi lo tiene puo' chiamare prova())
_lock = threading.RLock()
_in_corso = {'numero': None, 'processo': None}   # la prova che sta girando e il suo processo


def _cartella(numero=None):
    """La cartella di una prova, o quella di tutte."""
    return archivio.percorso('prove') if numero is None else archivio.percorso('prove', numero)


def _file(numero, nome):
    return os.path.join(_cartella(numero), nome)


def in_corso():
    """Il numero della prova che sta girando, o None."""
    with _lock:
        return _in_corso['numero'] if programma.vivo(_in_corso['processo']) else None


def avvia(caso, testo, tempo=None):
    """Lancia una prova sul caso scritto in `testo` e ritorna il suo numero. `caso` dice di che caso si tratta, e
    finisce in info.json: {"scuola": il suo numero, "nome"} (e "notte": vero, per quelle della notte: notte.py).
    `tempo`: i secondi che ha (se non e' detto: TEMPO). ValueError se un'altra prova sta girando."""
    tempo = tempo or TEMPO
    with _lock:
        if programma.vivo(_in_corso['processo']):
            raise ValueError('C\'è già una prova in corso: aspetta che finisca, o fermala.')
        # 1. la cartella, con il numero dopo l'ultimo
        numero = max(archivio.numeri(_cartella()), default=0) + 1
        os.makedirs(_cartella(numero))
        # 2. il caso, e di che caso si tratta
        programma.scrivi_caso(testo, _file(numero, 'caso.txt'))
        archivio.scrivi(_file(numero, 'info.json'), dict(caso, numero=numero, tempo=tempo, inizio=time.time()))
        # 3. il programma, in un processo a parte: da qui in poi lo stato lo scrive lui
        processo = programma.risolvi(_file(numero, 'caso.txt'), _file(numero, 'stato.json'), tempo)
        _in_corso.update(numero=numero, processo=processo)
        return numero


def ferma():
    """Ferma la prova in corso: risulta «fermata»."""
    with _lock:
        if not programma.vivo(_in_corso['processo']):
            return
        numero = _in_corso['numero']
        # si segna che e' stata fermata a mano (senza, risulterebbe «interrotta»), poi si chiude il processo
        info = archivio.leggi(_file(numero, 'info.json'), {})
        archivio.scrivi(_file(numero, 'info.json'), dict(info, fermata=True))
        _in_corso['processo'].terminate()


def prova(numero):
    """Una prova: {"info", "stato"}; nello stato anche «gira» (il processo e' vivo). None se non c'e'."""
    info = archivio.leggi(_file(numero, 'info.json'))
    if not info:
        return None
    # lo stato lo scrive il programma; se non c'e' ancora, vuoto
    stato = archivio.leggi(_file(numero, 'stato.json'), {})
    gira = in_corso() == numero
    if not gira and stato.get('in_corso', 1):   # finita senza dirlo: fermata, o il sito si e' riavviato
        come = 'fermata' if info.get('fermata') else 'interrotta'
        if stato.get('orario'):
            # aveva gia' un orario e lo stava migliorando: l'orario resta, e si dice come e' finita
            stato = dict(stato, in_corso=0, finita=come)
        else:
            stato = dict(stato, in_corso=0, esito=come)
    return {'info': info, 'stato': dict(stato, gira=gira)}


def tutte():
    """Tutte le prove, dalla piu' recente."""
    return [p for p in (prova(n) for n in reversed(archivio.numeri(_cartella()))) if p]


def della_scuola(scuola):
    """Le prove di una scuola, dalla piu' recente."""
    return [p for p in tutte() if p['info'].get('scuola') == scuola]


def togli_senza_scuola():
    """Butta le prove che non sono di una scuola: quelle sui casi casuali, di quando c'era la scheda «Prove»."""
    for numero in archivio.numeri(_cartella()):
        if 'scuola' not in (archivio.leggi(_file(numero, 'info.json')) or {'scuola': None}):
            shutil.rmtree(_cartella(numero), ignore_errors=True)


def elimina(numero):
    """Butta la cartella della prova. ValueError se sta girando."""
    if in_corso() == numero:
        raise ValueError('La prova sta girando: prima fermala.')
    shutil.rmtree(_cartella(numero), ignore_errors=True)
