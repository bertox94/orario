"""Le prove: l'orario di una scuola (scuole.py), fatto in tempo reale. Una alla volta.

Ogni prova ha un numero e sta nell'archivio (archivio.py: il database, o i file): info (di che scuola si tratta, quando
e' partita, quanto tempo ha), il caso (come lo legge il programma) e lo stato (scritto dal programma: orario/).
Mentre gira, il programma lavora in un processo a parte e scrive in lavoro/in_corso/<numero>/: il caso, e lo stato
che riscrive a ogni novita'. Il sito lo legge da li' finche' la prova gira; poi lo copia nell'archivio e la cartella
sparisce (sincronizza).

Il percorso di una prova:
1. avvia(): la prova nell'archivio, il caso nella cartella, il programma lanciato;
2. il programma scrive stato.json: subito «in corso», poi il risultato;
3. prova(): la pagina chiede lo stato ogni secondo, finche' il processo non e' finito;
4. finito il processo, sincronizza() mette lo stato nell'archivio (la chiama prova(), e ogni mezzo minuto
   l'orologio della notte: anche se nessuno guarda la pagina, la prova finisce nell'archivio);
5. se il processo finisce senza un risultato la prova risulta «fermata» (da ferma()) o «interrotta»."""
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
# la prova che sta girando: il numero, il processo, e la sua info (per non chiederla all'archivio ogni secondo)
_in_corso = {'numero': None, 'processo': None, 'info': None}


def _cartella(numero):
    """La cartella di lavoro della prova che gira (o che girava, se non e' ancora stata sincronizzata)."""
    return archivio.percorso('in_corso', numero)


def _file(numero, nome):
    return os.path.join(_cartella(numero), nome)


def in_corso():
    """Il numero della prova che sta girando, o None."""
    with _lock:
        return _in_corso['numero'] if programma.vivo(_in_corso['processo']) else None


def avvia(caso, testo, tempo=None):
    """Lancia una prova sul caso scritto in `testo` e ritorna il suo numero. `caso` dice di che caso si tratta, e
    finisce nella sua info: {"scuola": il suo numero, "nome"} (e "notte": vero, per quelle della notte: notte.py).
    `tempo`: i secondi che ha (se non e' detto: TEMPO). ValueError se un'altra prova sta girando."""
    tempo = tempo or TEMPO
    with _lock:
        if programma.vivo(_in_corso['processo']):
            raise ValueError('C\'è già una prova in corso: aspetta che finisca, o fermala.')
        # 1. il numero dopo l'ultimo (anche di quelle non ancora sincronizzate), e la prova nell'archivio
        numero = max(archivio.db().numeri_prove() + archivio.numeri(archivio.percorso('in_corso')), default=0) + 1
        info = dict(caso, numero=numero, tempo=tempo, inizio=time.time())
        archivio.db().salva_prova(numero, info=info, caso=testo, stato={'in_corso': 1, 'esito': 'in corso'})
        # 2. la cartella di lavoro, con il caso
        os.makedirs(_cartella(numero), exist_ok=True)
        programma.scrivi_caso(testo, _file(numero, 'caso.txt'))
        # 3. il programma, in un processo a parte: da qui in poi lo stato lo scrive lui
        processo = programma.risolvi(_file(numero, 'caso.txt'), _file(numero, 'stato.json'), tempo)
        _in_corso.update(numero=numero, processo=processo, info=info)
        return numero


def ferma():
    """Ferma la prova in corso: risulta «fermata»."""
    with _lock:
        if not programma.vivo(_in_corso['processo']):
            return
        # si segna che e' stata fermata a mano (senza, risulterebbe «interrotta»), poi si chiude il processo
        _in_corso['info'] = dict(_in_corso['info'], fermata=True)
        archivio.db().salva_prova(_in_corso['numero'], info=_in_corso['info'])
        _in_corso['processo'].terminate()


def sincronizza(numero=None):
    """Mette nell'archivio lo stato delle prove finite che sono ancora nella cartella di lavoro (tutte, o quella
    detta), e toglie la loro cartella. Quella che gira resta dov'e'."""
    with _lock:
        for n in ([numero] if numero is not None else archivio.numeri(archivio.percorso('in_corso'))):
            if n == in_corso() or not os.path.isdir(_cartella(n)):
                continue
            stato = archivio.leggi(_file(n, 'stato.json'))
            if stato is not None:
                archivio.db().salva_prova(n, stato=stato)
            shutil.rmtree(_cartella(n), ignore_errors=True)


def _come_e_finita(info, stato, gira):
    """Lo stato come lo vede la pagina: con «gira», e, se il processo e' finito senza dirlo, «fermata» o
    «interrotta» (dal sito, con «Ferma»; o il sito si e' riavviato)."""
    if not gira and stato.get('in_corso', 1):
        come = 'fermata' if info.get('fermata') else 'interrotta'
        if stato.get('orario') or stato.get('verifica'):   # (nelle liste l'orario non c'e', la verifica si')
            # aveva gia' un orario e lo stava migliorando: l'orario resta, e si dice come e' finita
            stato = dict(stato, in_corso=0, finita=come)
        else:
            stato = dict(stato, in_corso=0, esito=come)
    return dict(stato, gira=gira)


def prova(numero):
    """Una prova: {"info", "stato"}; nello stato anche «gira» (il processo e' vivo). None se non c'e'."""
    gira = in_corso() == numero
    if gira:
        # quella che gira: l'info dalla memoria, lo stato dal file che il programma scrive
        info, stato = _in_corso['info'], archivio.leggi(_file(numero, 'stato.json'), {})
    else:
        sincronizza(numero)   # (se e' appena finita: il suo stato va nell'archivio)
        p = archivio.db().prova(numero)
        if not p:
            return None
        info, stato = p['info'], p['stato']
    return {'info': info, 'stato': _come_e_finita(info, stato, gira)}


def _elenco(scuola=None):
    """Le prove (con lo stato senza le parti grosse: archivio.PESANTI), dalla piu' recente."""
    sincronizza()
    girando = in_corso()
    elenco = []
    for p in archivio.db().prove(scuola):
        gira = p['info']['numero'] == girando
        stato = archivio.leggi(_file(girando, 'stato.json'), {}) if gira else p['stato']
        elenco.append({'info': p['info'], 'stato': _come_e_finita(p['info'], stato, gira)})
    return elenco


def tutte():
    """Tutte le prove, dalla piu' recente."""
    return _elenco()


def della_scuola(scuola):
    """Le prove di una scuola, dalla piu' recente."""
    return _elenco(scuola)


def togli_senza_scuola():
    """Butta le prove che non sono di una scuola: quelle sui casi casuali, di quando c'era la scheda «Prove»."""
    archivio.db().togli_prove_senza_scuola()


def elimina(numero):
    """Toglie la prova dall'archivio. ValueError se sta girando."""
    if in_corso() == numero:
        raise ValueError('La prova sta girando: prima fermala.')
    archivio.db().elimina_prova(numero)
    shutil.rmtree(_cartella(numero), ignore_errors=True)
