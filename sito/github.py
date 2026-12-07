"""Il sito e GitHub: i test li esegue GitHub (.github/workflows/test.yml), non questo computer. Qui ci
sono le tre cose che il sito fa con GitHub:

1. casi(): legge l'elenco dei casi che GitHub esegue, il file prove/casi.json del ramo main;
2. salva(): lo riscrive (un commit in main, fatto con il token di GitHub: vedi token());
3. risultati(): legge i risultati dell'ultima esecuzione e di quella prima, che GitHub pubblica nel ramo
   «test-risultati» (risultati.json e prima.json);
4. esegui(): chiede a GitHub di eseguire i test adesso, senza aspettare la settimana.

Leggere non chiede niente (il repository e' pubblico); per scrivere serve un token. Quello che si legge si tiene in
memoria per un po', per non chiedere a GitHub a ogni pagina. Quando qualcosa non va: ValueError, con il messaggio da
mostrare.
"""
import base64
import json
import os
import time
import urllib.error
import urllib.request

from . import archivio

REPO = os.environ.get('SITO_REPO') or 'bertox94/orario'
# (gli indirizzi si possono cambiare per le prove, con un finto GitHub)
API = os.environ.get('SITO_GITHUB_API') or 'https://api.github.com'
RAW = os.environ.get('SITO_GITHUB_RAW') or 'https://raw.githubusercontent.com'
FILE, RAMO, RAMO_RISULTATI = 'prove/casi.json', 'main', 'test-risultati'
RAMO_DI_PRIMA = 'notturni-risultati'   # dove i risultati si pubblicavano fino al 30 novembre 2026
TIENI = 120   # per quanti secondi vale quello che si e' letto
_memoria = {}   # che cosa -> (quando, valore)


def token():
    """Il token di GitHub con cui scrivere: la variabile GITHUB_TOKEN, o il file «github_token» nella cartella di
    lavoro del sito (una riga). None se non c'e': allora i casi si leggono soltanto."""
    scritto = os.environ.get('GITHUB_TOKEN')
    if not scritto:
        try:
            with open(archivio.percorso('github_token')) as f:
                scritto = f.read()
        except OSError:
            scritto = ''
    return scritto.strip() or None


def _chiedi(indirizzo, metodo='GET', corpo=None, con_token=False):
    """Una richiesta a GitHub. Ritorna i byte della risposta, o None se la cosa non c'e' (404)."""
    intestazioni = {'User-Agent': 'orario-sito', 'Accept': 'application/vnd.github+json'}
    if con_token and token():
        intestazioni['Authorization'] = 'Bearer ' + token()
    dati = None if corpo is None else json.dumps(corpo).encode()
    try:
        with urllib.request.urlopen(urllib.request.Request(indirizzo, dati, intestazioni, method=metodo), timeout=8) as r:
            return r.read()
    except urllib.error.HTTPError as e:
        if e.code == 404 and metodo == 'GET':
            return None
        perche = {401: 'il token non è valido o è scaduto', 403: 'il token non ha il permesso (gli servono «Contents» e «Actions», in lettura e scrittura)',
                  404: 'il token non vede il repository', 409: 'il file è cambiato nel frattempo: ricarica la pagina',
                  422: 'il file è cambiato nel frattempo: ricarica la pagina'}.get(e.code, 'errore %d' % e.code)
        raise ValueError('GitHub non ha accettato la richiesta: %s.' % perche)
    except (urllib.error.URLError, OSError):
        raise ValueError('GitHub non si raggiunge: controlla il collegamento a Internet.')


def _ricordato(che_cosa, leggi):
    """Quello che `leggi()` ritorna, tenuto in memoria per TIENI secondi. Anche un errore si ricorda, per mezzo
    minuto: se GitHub non risponde, le pagine non restano ad aspettarlo ogni volta."""
    quando, valore = _memoria.get(che_cosa, (0, None))
    if isinstance(valore, ValueError):
        if time.time() - quando < 30:
            raise valore
        quando = 0
    if time.time() - quando > TIENI:
        try:
            valore = leggi()
        except ValueError as errore:
            _memoria[che_cosa] = (time.time(), errore)
            raise
        _memoria[che_cosa] = (time.time(), valore)
    return valore


def _file_dei_casi():
    """Il file dei casi com'e' adesso su GitHub: ({"tempo", "casi"}, il suo sha: serve per riscriverlo)."""
    risposta = _chiedi('%s/repos/%s/contents/%s?ref=%s' % (API, REPO, FILE, RAMO), con_token=True)
    if risposta is None:
        return {'tempo': 30, 'casi': []}, None
    risposta = json.loads(risposta)
    return json.loads(base64.b64decode(risposta['content'])), risposta['sha']


def casi():
    """I casi dei test: {"tempo": i secondi per caso, "casi": [[seme, classi], ...]} (fino al 7 dicembre 2026
    [seme, classi, ritardi 0 | 1]: vedi test.py)."""
    return _ricordato('casi', _file_dei_casi)[0]


def salva(cambia, messaggio):
    """Riscrive il file dei casi: `cambia(dati)` riceve quello che c'e' adesso su GitHub e ritorna quello nuovo.
    Un commit in main con quel messaggio. ValueError se manca il token o GitHub non accetta."""
    if not token():
        raise ValueError('Per cambiare i casi serve il token di GitHub: su questo computer non c\'è.')
    dati, sha = _file_dei_casi()   # (sempre da GitHub, non dalla memoria: si scrive sopra l'ultima versione)
    nuovi = cambia(dati)
    nuovi['casi'] = sorted(set(tuple(c) for c in nuovi['casi']))
    # una riga per seme, perche' il file si legga anche su GitHub
    testo = '{"tempo": %d, "casi": [\n' % nuovi['tempo'] + ',\n'.join(
        ' ' + ', '.join(json.dumps(list(c)) for c in nuovi['casi'] if c[0] == seme)
        for seme in sorted({c[0] for c in nuovi['casi']})) + '\n]}\n'
    corpo = {'message': messaggio, 'branch': RAMO, 'content': base64.b64encode(testo.encode()).decode()}
    if sha:
        corpo['sha'] = sha
    risposta = json.loads(_chiedi('%s/repos/%s/contents/%s' % (API, REPO, FILE), 'PUT', corpo, con_token=True))
    _memoria['casi'] = (time.time(), (json.loads(testo), risposta['content']['sha']))


def risultati():
    """I risultati che GitHub ha pubblicato: (ultima esecuzione, quella prima), ognuna
    {"quando", "commit", "esecuzione", "tempo", "righe": [...], "regole": {...}} o None. Le righe sono quelle di
    prove/casi.py, una per caso; «regole» e' il risultato di prove/regole.py."""
    def leggi():
        # (finche' GitHub non ha pubblicato niente nel ramo nuovo, valgono i risultati di quello di prima)
        for ramo in (RAMO_RISULTATI, RAMO_DI_PRIMA):
            trovati = [_chiedi('%s/%s/%s/%s' % (RAW, REPO, ramo, nome)) for nome in ('risultati.json', 'prima.json')]
            if trovati[0] is not None:
                break
        return tuple(json.loads(risposta) if risposta else None for risposta in trovati)
    return _ricordato('risultati', leggi)


def esegui():
    """Chiede a GitHub di eseguire adesso i test (il workflow «Test», sul ramo main). ValueError se manca il token o
    GitHub non accetta (al token serve anche il permesso «Actions»)."""
    if not token():
        raise ValueError('Per avviare i test serve il token di GitHub: su questo computer non c\'è.')
    _chiedi('%s/repos/%s/actions/workflows/test.yml/dispatches' % (API, REPO), 'POST', {'ref': RAMO}, con_token=True)
