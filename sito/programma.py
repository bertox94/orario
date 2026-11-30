"""Il programma dell'orario (la cartella orario/), come lo usa il sito. Due sole cose: generare un caso, e lanciare la
ricerca del suo orario in un processo a parte (cosi' il sito resta libero mentre il programma lavora, e lo si puo'
fermare chiudendo il processo). Le usano sia le prove sia i test notturni."""
import os
import subprocess
import sys
import time

from orario import genera as _genera

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # la cartella dove sta orario/


def genera(seme, classi, ritardi):
    """Il testo del caso casuale (seme, classi, con o senza ritardi). ValueError, con il messaggio da mostrare, se i
    numeri non vanno o il caso non si riesce a generare."""
    return _genera.genera(seme, classi, ritardi)


def genera_possibile(seme, classi, ritardi, tentativi=40, tempo=60):
    """Una scuola a caso che non sia impossibile: prova il seme chiesto e, se e' dimostrato che la sua scuola non ha
    un orario, i semi dopo, uno alla volta. Una scuola di cui in 15 secondi non si riesce a sapere se un orario
    esiste va bene: impossibile non e'. Ritorna (il testo del caso, il seme usato). ValueError se i numeri non
    vanno, o se tutti i semi provati danno scuole senza orario."""
    from orario import esatto, scuola
    fine = time.time() + tempo
    for s in range(seme, seme + tentativi):
        try:
            testo = _genera.genera(s, classi, ritardi)
        except ValueError:
            if s == seme:
                raise        # (numeri che non vanno: lo dice il generatore)
            continue         # (un seme dopo che non si riesce a generare: si salta)
        if esatto.possibile(scuola.leggi_testo(testo), 15) is not False:
            return testo, s
        if time.time() > fine:
            break
    raise ValueError('Dal seme %d al seme %d nessuna scuola con %d classi ha un orario possibile: prova un altro '
                     'seme, o senza ritardi.' % (seme, s, classi))


def scrivi_caso(testo, file):
    """Il testo di un caso in un file, dove il programma lo legge."""
    with open(file, 'w', encoding='utf-8') as f:
        f.write(testo)


def risolvi(caso, stato, tempo):
    """Lancia il programma sul caso e ritorna il processo. Lo stato va nel file `stato`: subito «in corso», poi il
    risultato (vedi orario/__main__.py). `tempo`: i secondi che ha a disposizione."""
    comando = [sys.executable, '-m', 'orario', 'risolvi', caso, '--stato', stato, '--tempo', str(tempo)]
    return subprocess.Popen(comando, cwd=RADICE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def vivo(processo):
    """Il processo c'e' e sta ancora girando."""
    return processo is not None and processo.poll() is None
