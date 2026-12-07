"""Il programma dell'orario (la cartella orario/), come lo usa il sito. Due sole cose: generare un caso, e lanciare la
ricerca del suo orario in un processo a parte (cosi' il sito resta libero mentre il programma lavora, e lo si puo'
fermare chiudendo il processo). La usano le prove."""
import os
import subprocess
import sys

from orario import genera as _genera

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # la cartella dove sta orario/


def genera(seme, classi):
    """Il testo del caso casuale (seme, classi). ValueError, con il messaggio da mostrare, se i
    numeri non vanno o il caso non si riesce a generare."""
    return _genera.genera(seme, classi)


def genera_possibile(seme, classi, tentativi=40):
    """Una scuola a caso che passi i controlli immediati (scuola.controlli_immediati: conti a occhio, senza nessun
    risolutore): prova il seme chiesto e, se la sua scuola non li passa, i semi dopo, uno alla volta. Passarli non
    vuol dire che un orario esista: lo dice solo il metodo, facendolo. (Fino al 7 dicembre 2026 qui si chiedeva a
    HiGHS, fino a 15 secondi per seme: cambiato su richiesta di Alb.) Ritorna (il testo del caso, il seme usato).
    ValueError se i numeri non vanno, o se nessuno dei semi provati passa i controlli."""
    from orario import scuola
    for s in range(seme, seme + tentativi):
        try:
            testo = _genera.genera(s, classi)
        except ValueError:
            if s == seme:
                raise        # (numeri che non vanno: lo dice il generatore)
            continue         # (un seme dopo che non si riesce a generare: si salta)
        if not scuola.controlli_immediati(scuola.leggi_testo(testo)):
            return testo, s
    raise ValueError('Dal seme %d al seme %d nessuna scuola con %d classi passa i controlli immediati: prova un '
                     'altro seme, o meno classi.' % (seme, s, classi))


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
