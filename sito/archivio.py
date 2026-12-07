"""Dove il sito tiene le sue cose: le scuole, le prove (gli orari fatti) e le scuole scelte per la notte.

Due modi (7 dicembre 2026, richiesta di Alb: «usa un database»):
- in un DATABASE Postgres, se c'e' il suo indirizzo: la variabile DATABASE_URL, oppure il file «database_url» nella
  cartella di lavoro (una riga, come «postgresql://utente:parola@host/orario?sslmode=require»). Puo' essere un
  Postgres gratuito in rete (per esempio Neon) o uno sul computer. Tre tabelle, che si creano da sole:
      scuole (numero, nome, modificata, dati)           i dati di ogni scuola (dati: JSON, come in scuole.py)
      prove  (numero, scuola, info, caso, stato)        ogni orario fatto: di che scuola, il caso come lo legge il
                                                        programma, e lo stato finale (JSON, come in orario/__main__.py)
      notte  (posizione, scuola)                        le scuole scelte per stanotte, in ordine (notte.py)
- in FILE JSON nella cartella di lavoro, se un database non c'e' (era l'unico modo fino al 7 dicembre 2026):
      scuole/<numero>.json, prove/<numero>/{info.json, caso.txt, stato.json}, notte.json.
Il resto del sito non sa quale dei due: usa le funzioni di Archivio (db() da' quello giusto). Per passare dai file al
database: «python3 -m sito importa» (copia nel database quello che c'e' nei file).

La cartella di lavoro (sito/lavoro, o quella di SITO_LAVORO) serve comunque: li' stanno il token di GitHub, l'indirizzo
del database, e il lavoro della prova che sta girando (in_corso/<numero>/: il caso e lo stato che il programma
scrive mentre lavora, in un processo a parte; finita la prova lo stato va nell'archivio: prove.sincronizza).
"""
import json
import os
import shutil
import threading

# la cartella di lavoro: quella della variabile SITO_LAVORO, se c'e'; se no «lavoro», accanto a questo file
LAVORO = os.environ.get('SITO_LAVORO') or os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lavoro')


def percorso(*pezzi):
    return os.path.join(LAVORO, *[str(p) for p in pezzi])


def leggi(file, senza=None):
    """Il contenuto di un file JSON, o `senza` se manca o non si legge."""
    try:
        with open(file) as f:
            return json.load(f)
    except (OSError, ValueError):
        return senza


def scrivi(file, valore):
    """Scrive a parte e poi rinomina: chi legge trova sempre un file intero."""
    os.makedirs(os.path.dirname(file), exist_ok=True)
    with open(file + '.tmp', 'w') as f:
        json.dump(valore, f)
    os.replace(file + '.tmp', file)


def numeri(cartella):
    """I numeri delle cose (prove, scuole) che stanno in una cartella, in ordine: file «3.json» o cartelle «3»."""
    try:
        nomi = os.listdir(cartella)
    except OSError:
        return []
    # il numero e' quello che c'e' prima del punto; i file provvisori (.tmp) non contano
    return sorted(int(n.split('.')[0]) for n in nomi if n.split('.')[0].isdigit() and not n.endswith('.tmp'))


def indirizzo_del_database():
    """L'indirizzo del database: la variabile DATABASE_URL, o il file «database_url». None se non c'e'."""
    scritto = os.environ.get('DATABASE_URL')
    if not scritto:
        try:
            with open(percorso('database_url')) as f:
                scritto = f.read()
        except OSError:
            scritto = ''
    return scritto.strip() or None


# Nelle liste delle prove (la pagina di una scuola, l'elenco delle scuole) basta poco dello stato: l'esito, il costo,
# i tempi. L'orario, le aule e la scuola sono la parte grossa e lì non servono: si leggono solo aprendo una prova.
PESANTI = ('orario', 'aule', 'scuola')


class _File:
    """L'archivio in file JSON, nella cartella di lavoro."""
    nome = 'file'

    # ---- le scuole: scuole/<numero>.json = {"numero", "nome", "modificata", "dati"} ----
    def numeri_scuole(self):
        return numeri(percorso('scuole'))

    def scuola(self, numero):
        return leggi(percorso('scuole', '%d.json' % numero))

    def scuole(self):
        return [s for s in (self.scuola(n) for n in self.numeri_scuole()) if s]

    def salva_scuola(self, s):
        scrivi(percorso('scuole', '%d.json' % s['numero']), s)

    def elimina_scuola(self, numero):
        try:
            os.remove(percorso('scuole', '%d.json' % numero))
        except OSError:
            pass

    # ---- le prove: prove/<numero>/ con info.json, caso.txt, stato.json ----
    def numeri_prove(self):
        return numeri(percorso('prove'))

    def prova(self, numero, leggera=False):
        """{"info", "caso", "stato"} di una prova, o None. `leggera`: senza il caso e la parte grossa dello stato."""
        info = leggi(percorso('prove', numero, 'info.json'))
        if not info:
            return None
        stato = leggi(percorso('prove', numero, 'stato.json'), {})
        if leggera:
            return {'info': info, 'stato': {k: v for k, v in stato.items() if k not in PESANTI}}
        try:
            with open(percorso('prove', numero, 'caso.txt'), encoding='utf-8') as f:
                caso = f.read()
        except OSError:
            caso = None
        return {'info': info, 'caso': caso, 'stato': stato}

    def prove(self, scuola=None):
        """Le prove (leggere), dalla piu' recente; solo quelle di una scuola, se e' detta."""
        tutte = (self.prova(n, leggera=True) for n in reversed(self.numeri_prove()))
        return [p for p in tutte if p and (scuola is None or p['info'].get('scuola') == scuola)]

    def salva_prova(self, numero, info=None, caso=None, stato=None):
        """Scrive le parti di una prova che sono date (le altre restano come sono)."""
        if info is not None:
            scrivi(percorso('prove', numero, 'info.json'), info)
        if caso is not None:
            with open(percorso('prove', numero, 'caso.txt'), 'w', encoding='utf-8') as f:
                f.write(caso)
        if stato is not None:
            scrivi(percorso('prove', numero, 'stato.json'), stato)

    def elimina_prova(self, numero):
        shutil.rmtree(percorso('prove', numero), ignore_errors=True)

    def togli_prove_senza_scuola(self):
        for numero in self.numeri_prove():
            if 'scuola' not in (leggi(percorso('prove', numero, 'info.json')) or {'scuola': None}):
                self.elimina_prova(numero)

    # ---- la notte: notte.json = [numero, ...] ----
    def notte(self):
        return leggi(percorso('notte.json'), [])

    def salva_notte(self, elenco):
        scrivi(percorso('notte.json'), elenco)


class _Postgres:
    """L'archivio in un database Postgres (psycopg 3). Una connessione sola, usata da un filo per volta; se cade (un
    database in rete che si addormenta, la rete che salta) se ne apre un'altra e si riprova una volta.
    I JSON viaggiano come testo (::text e ::jsonb), i numeri si convertono qui: cosi' non dipende da come il driver
    converte i tipi."""
    nome = 'database'
    TABELLE = (
        'create table if not exists scuole (numero integer primary key, nome text not null, '
        'modificata double precision not null, dati jsonb not null)',
        'create table if not exists prove (numero integer primary key, scuola integer, info jsonb not null, '
        'caso text, stato jsonb not null default \'{}\')',
        'create index if not exists prove_scuola on prove (scuola, numero)',
        # (senza chiave: salva_notte toglie e rimette tutto l'elenco in una richiesta sola)
        'create table if not exists notte (posizione integer not null, scuola integer not null)')

    def __init__(self, indirizzo):
        self.indirizzo, self.connessione, self.lock = indirizzo, None, threading.Lock()

    def _connetti(self):
        import psycopg
        self.connessione = psycopg.connect(self.indirizzo, autocommit=True, connect_timeout=15)
        for comando in self.TABELLE:
            self.connessione.execute(comando)

    def _fai(self, sql, parametri=(), righe=True):
        """Una richiesta al database; ritorna le righe (liste di valori). Se la connessione e' caduta, una volta da
        capo. ValueError, con il messaggio da mostrare, se il database non risponde."""
        import psycopg
        with self.lock:
            for tentativo in (1, 2):
                try:
                    if self.connessione is None or self.connessione.closed:
                        self._connetti()
                    cursore = self.connessione.execute(sql, parametri)
                    return cursore.fetchall() if righe else None
                except psycopg.OperationalError as e:
                    try:
                        self.connessione.close()
                    except Exception:
                        pass
                    self.connessione = None
                    if tentativo == 2:
                        raise ValueError('Il database non risponde: %s' % str(e).strip().split('\n')[0])
                except psycopg.Error as e:   # (una richiesta che il database rifiuta: si dice perche')
                    raise ValueError('Il database ha rifiutato la richiesta: %s' % str(e).strip().split('\n')[0])

    @staticmethod
    def _json(testo, senza=None):
        return json.loads(testo) if testo is not None else senza

    # ---- le scuole ----
    def numeri_scuole(self):
        return [int(r[0]) for r in self._fai('select numero from scuole order by numero')]

    def _scuola(self, r):
        return {'numero': int(r[0]), 'nome': r[1], 'modificata': float(r[2]), 'dati': self._json(r[3])}

    def scuola(self, numero):
        r = self._fai('select numero, nome, modificata, dati::text from scuole where numero = %s', (numero,))
        return self._scuola(r[0]) if r else None

    def scuole(self):
        return [self._scuola(r) for r in self._fai('select numero, nome, modificata, dati::text from scuole order by numero')]

    def salva_scuola(self, s):
        self._fai('insert into scuole (numero, nome, modificata, dati) values (%s, %s, %s, %s::jsonb) '
                  'on conflict (numero) do update set nome = excluded.nome, modificata = excluded.modificata, '
                  'dati = excluded.dati', (s['numero'], s['nome'], s['modificata'], json.dumps(s['dati'])), righe=False)

    def elimina_scuola(self, numero):
        self._fai('delete from scuole where numero = %s', (numero,), righe=False)

    # ---- le prove ----
    def numeri_prove(self):
        return [int(r[0]) for r in self._fai('select numero from prove order by numero')]

    def prova(self, numero, leggera=False):
        if leggera:
            r = self._fai('select info::text, null, (stato - %s - %s - %s)::text from prove where numero = %s',
                          PESANTI + (numero,))
        else:
            r = self._fai('select info::text, caso, stato::text from prove where numero = %s', (numero,))
        if not r:
            return None
        return {'info': self._json(r[0][0]), 'caso': r[0][1], 'stato': self._json(r[0][2], {})}

    def prove(self, scuola=None):
        dove, parametri = ('where scuola = %s', (scuola,)) if scuola is not None else ('', ())
        righe = self._fai('select info::text, (stato - %s - %s - %s)::text from prove ' + dove + ' order by numero desc',
                          PESANTI + parametri)
        return [{'info': self._json(i), 'stato': self._json(s, {})} for i, s in righe]

    def salva_prova(self, numero, info=None, caso=None, stato=None):
        if info is not None:
            self._fai('insert into prove (numero, scuola, info) values (%s, %s, %s::jsonb) on conflict (numero) do '
                      'update set scuola = excluded.scuola, info = excluded.info',
                      (numero, info.get('scuola'), json.dumps(info)), righe=False)
        if caso is not None:
            self._fai('update prove set caso = %s where numero = %s', (caso, numero), righe=False)
        if stato is not None:
            self._fai('update prove set stato = %s::jsonb where numero = %s', (json.dumps(stato), numero), righe=False)

    def elimina_prova(self, numero):
        self._fai('delete from prove where numero = %s', (numero,), righe=False)

    def togli_prove_senza_scuola(self):
        self._fai('delete from prove where scuola is null', righe=False)

    # ---- la notte ----
    def notte(self):
        return [int(r[0]) for r in self._fai('select scuola from notte order by posizione')]

    def salva_notte(self, elenco):
        # (tutto l'elenco in una richiesta sola: se qualcosa va storto non resta a meta')
        valori = ', '.join('(%s, %s)' for _ in elenco)
        parametri = [x for i, n in enumerate(elenco) for x in (i, n)]
        self._fai('with nuovi as (delete from notte returning 1) ' +
                  ('insert into notte (posizione, scuola) values ' + valori if elenco else 'select 1'),
                  tuple(parametri), righe=False)


_archivio = {}


def db():
    """L'archivio da usare: il database, se c'e' il suo indirizzo, se no i file. Scelto una volta sola."""
    if 'quale' not in _archivio:
        indirizzo = indirizzo_del_database()
        _archivio['quale'] = _Postgres(indirizzo) if indirizzo else _File()
    return _archivio['quale']


def file():
    """L'archivio in file, anche quando si usa il database (per importare: vedi importa)."""
    return _File()


def importa():
    """Copia nel database quello che c'e' nei file della cartella di lavoro: scuole, prove e scelte della notte. Le
    scuole e le prove che nel database ci sono gia' (stesso numero) non si toccano. Ritorna (scuole, prove) copiate.
    ValueError se il database non c'e'."""
    d, f = db(), file()
    if d.nome != 'database':
        raise ValueError('Un database non c\'è: scrivi il suo indirizzo in DATABASE_URL o nel file %s.'
                         % percorso('database_url'))
    scuole, prove = set(d.numeri_scuole()), set(d.numeri_prove())
    nuove_scuole = [s for s in f.scuole() if s['numero'] not in scuole]
    for s in nuove_scuole:
        d.salva_scuola(s)
    nuove_prove = [n for n in f.numeri_prove() if n not in prove]
    for n in nuove_prove:
        p = f.prova(n)
        if p:
            d.salva_prova(n, info=p['info'], caso=p['caso'], stato=p['stato'])
    if not d.notte() and f.notte():
        d.salva_notte(f.notte())
    return len(nuove_scuole), len(nuove_prove)
