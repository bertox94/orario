"""Le scuole scritte a mano: i dati di una scuola vera, inseriti dalla pagina, da cui far fare l'orario.

Ogni scuola sta nell'archivio (archivio.py: il database, o i file): {"numero", "nome", "modificata", "dati"}. I dati sono quelli che la
pagina mostra e modifica, con i nomi scritti per esteso (non i numeri che usa il programma):

    {"giorni": [nomi], "ore": [nomi], "obbligatorie": N,
     "ore_buche": "preferenza" | "obbligo"     le ore buche dei docenti (orario/scuola.py, regola 6)
     "entrata", "uscita": "preferenza" | "obbligo"   l'ora di entrata e quella di uscita dei docenti (regola 3)
     "materie": [[nome, tipo di aula], ...], "aule": [[nome, tipo], ...],
     "pesi": {"ore_buche": 1, "entrata": 1, "uscita": 1}   quanto pesa ogni preferenza non rispettata (da 1 a 5)
     "docenti": [[nome, ingresso, uscita, giorno libero, vincoli], ...]
         ingresso e uscita sono indici di ore (insegna nelle ore da `ingresso` a `uscita - 1`); il giorno libero e' il
         nome di un giorno, o "qualunque" (lo sceglie il programma): ogni docente ne ha uno; i vincoli: "",
         "entrata", "uscita" o "entrata+uscita": per lui quell'ora e' un obbligo anche se per la scuola e' una
         preferenza
     "lezioni": [[classe, materia, docente, codocente o "", ore], ...],
     "bloccate": [[classe, giorno, ora, materia, docente, codocente o ""], ...]}
         le lezioni bloccate a mano: un'ora di quella lezione e' in quella cella (giorno e ora sono nomi); il resto
         dell'orario lo fa il programma (regola 9 di orario/scuola.py)

Il percorso:
1. nuova(): una scuola vuota, oppure con i dati di un caso casuale da cui partire;
2. salva(): la pagina manda i dati cosi' come sono; si salvano sempre, anche incompleti (si lavora un po' alla volta);
3. problemi(): quello che ancora non va nei dati, detto con parole (la pagina lo mostra dopo ogni salvataggio);
4. testo(): i dati come file di un caso (orario/scuola.py), per il programma. Solo se non ci sono problemi.
"""
import time

from orario import scuola as _scuola

from . import archivio

GIORNI, ORE, OBBLIGATORIE = ['Lun', 'Mar', 'Mer', 'Gio', 'Ven', 'Sab'], ['08', '09', '10', '11', '12', '13'], 5
PESI = {voce: 1 for voce in _scuola.ALLENTABILI}   # i pesi delle preferenze, se non si scelgono
VINCOLI = ('', 'entrata', 'uscita', 'entrata+uscita')   # i vincoli di un docente, come si scrivono (indice: scuola.py)


def vuota():
    """I dati di una scuola nuova: la settimana di sei giorni di sei ore, e nient'altro."""
    return {'giorni': list(GIORNI), 'ore': list(ORE), 'obbligatorie': OBBLIGATORIE,
            'ore_buche': _scuola.PREFERENZA,
            'entrata': _scuola.PREFERENZA, 'uscita': _scuola.PREFERENZA, 'pesi': dict(PESI),
            'materie': [], 'aule': [], 'docenti': [], 'lezioni': [], 'bloccate': []}


def da_testo(testo):
    """I dati di una scuola dal testo di un caso (per partire da un caso casuale)."""
    s = _scuola.leggi_testo(testo)
    giorno = {_scuola.QUALUNQUE: 'qualunque', **dict(enumerate(s['giorni']))}
    nome = [d[0] for d in s['docenti']]
    return {'giorni': s['giorni'], 'ore': s['ore'], 'obbligatorie': s['obbligatorie'],
            'ore_buche': s['ore_buche'], 'entrata': s['entrata'],
            'uscita': s['uscita'], 'pesi': s['pesi'],
            'materie': s['materie'],
            'aule': s['aule'], 'docenti': [[d[0], d[1], d[2], giorno[d[3]], VINCOLI[d[4]]] for d in s['docenti']],
            'lezioni': [[s['classi'][k], s['materie'][m][0], nome[a], nome[b] if b >= 0 else '', ore]
                        for k, a, b, ore, m in s['voci']],
            'bloccate': [bloccata(s, v, g, h) for v, g, h in s.get('bloccate', [])]}


def bloccata(s, v, g, h):
    """Una lezione bloccata come la scrive la pagina, dalla scuola del programma (orario/scuola.py): la voce v nel
    giorno g all'ora h."""
    k, a, b, _, m = s['voci'][v]
    return [s['classi'][k], s['giorni'][g], s['ore'][h], s['materie'][m][0], s['docenti'][a][0],
            s['docenti'][b][0] if b >= 0 else '']


def _pulisci(dati):
    """I dati arrivati dalla pagina, messi in forma: solo i campi previsti, i nomi senza spazi intorno e senza TAB o
    a capo (nel file di un caso separano i campi), i numeri come numeri. ValueError se non sono fatti come devono."""
    def nome(x):
        return ' '.join(str(x).split())

    def intero(x):
        try:
            return int(x)
        except (TypeError, ValueError):
            return 0

    try:
        return {'giorni': [nome(g) for g in dati['giorni']], 'ore': [nome(o) for o in dati['ore']],
                'obbligatorie': intero(dati['obbligatorie']),
                'ore_buche': _scuola.OBBLIGO if dati.get('ore_buche') == _scuola.OBBLIGO else _scuola.PREFERENZA,
                'entrata': _scuola.OBBLIGO if dati.get('entrata') == _scuola.OBBLIGO else _scuola.PREFERENZA,
                'uscita': _scuola.OBBLIGO if dati.get('uscita') == _scuola.OBBLIGO else _scuola.PREFERENZA,
                'materie': [[nome(m), nome(t)] for m, t in dati['materie']],
                'aule': [[nome(a), nome(t)] for a, t in dati['aule']],
                'pesi': {voce: max(1, min(intero((dati.get('pesi') or {}).get(voce, 1)), _scuola.PESO_MASSIMO))
                         for voce in PESI},
                'docenti': [[nome(d[0]), intero(d[1]), intero(d[2]), nome(d[3]),
                             d[4] if len(d) > 4 and d[4] in VINCOLI else ''] for d in dati['docenti']],
                'lezioni': [[nome(k), nome(m), nome(a), nome(b), intero(ore)] for k, m, a, b, ore in dati['lezioni']],
                'bloccate': [[nome(x) for x in riga] for riga in dati.get('bloccate', [])]}
    except (KeyError, TypeError, ValueError):
        raise ValueError('I dati della scuola non sono scritti come devono.')


def problemi(dati):
    """Quello che nei dati non va, come elenco di frasi (vuoto: si puo' fare l'orario). Prima i controlli che si
    possono dire con parole chiare; alla fine il programma stesso prova a leggere il caso (i limiti di grandezza)."""
    p = []
    giorni, ore = dati['giorni'], dati['ore']
    if not giorni or not ore or '' in giorni or '' in ore:
        p.append('Servono almeno un giorno e un\'ora, e ognuno deve avere un nome.')
    # i nomi: nessuno vuoto, nessuno ripetuto
    for che, elenco in (('giorno', giorni), ('ora', ore), ('materia', [m[0] for m in dati['materie']]),
                        ('aula', [a[0] for a in dati['aule']]), ('docente', [d[0] for d in dati['docenti']])):
        if '' in elenco and che not in ('giorno', 'ora'):
            p.append('C\'è un nome vuoto tra: %s.' % {'materia': 'le materie', 'aula': 'le aule',
                                                      'docente': 'i docenti'}[che])
        for ripetuto in sorted({x for x in elenco if x and elenco.count(x) > 1}):
            p.append('«%s» compare due volte (%s).' % (ripetuto, che))
    # le materie: ognuna con il suo tipo di aula, e almeno un'aula di quel tipo
    tipi = {t for _, t in dati['aule']}
    for materia, tipo in dati['materie']:
        if materia and tipo not in tipi:
            p.append('%s chiede un\'aula di tipo «%s», e non ce n\'è nessuna.' % (materia, tipo or '?'))
    # i docenti: l'uscita dopo l'ingresso, e il giorno libero che sia un giorno
    docenti = {d[0] for d in dati['docenti']}
    for nome, entra, esce, libero, _ in dati['docenti']:
        if not 0 <= entra < esce <= len(ore):
            p.append('%s: l\'uscita deve venire dopo l\'entrata.' % (nome or 'Un docente'))
        if 0 < esce < len(ore) - _scuola.USCITA_IN_ANTICIPO:
            p.append('%s: esce prima della penultima ora, ma un docente esce al più presto dalla penultima.'
                     % (nome or 'Un docente'))
        if entra > _scuola.INGRESSO_MASSIMO:
            p.append('%s: entra alla %dª ora, ma un docente entra al più tardi alla %dª.'
                     % (nome or 'Un docente', entra + 1, _scuola.INGRESSO_MASSIMO + 1))
        if libero not in giorni and libero != 'qualunque':
            p.append('%s: il giorno libero «%s» non è un giorno.' % (nome or 'Un docente', libero))
    # le lezioni: classe, materia e docenti che esistono, due docenti diversi, almeno un'ora
    materie = {m[0] for m in dati['materie']}
    for i, (classe, materia, docente, codocente, quante) in enumerate(dati['lezioni'], 1):
        dove = 'Lezione %d (%s)' % (i, ', '.join(x for x in (classe, materia, docente) if x) or 'vuota')
        if not classe:
            p.append('%s: manca la classe.' % dove)
        if materia not in materie:
            p.append('%s: manca la materia.' % dove)
        if docente not in docenti:
            p.append('%s: manca il docente.' % dove)
        if codocente and (codocente not in docenti or codocente == docente):
            p.append('%s: il codocente deve essere un altro docente dell\'elenco.' % dove)
        if quante < 1:
            p.append('%s: le ore devono essere almeno 1.' % dove)
    if not dati['lezioni']:
        p.append('Non c\'è ancora nessuna lezione.')
    # le lezioni bloccate: una lezione che c'e', in un giorno e un'ora che ci sono, una per cella, e non piu' delle
    # ore della lezione
    lezioni = {}   # (classe, materia, docente, codocente) -> ore (le righe uguali si sommano, come nel programma)
    for classe, materia, docente, codocente, quante in dati['lezioni']:
        for chiave in ((classe, materia, docente, codocente), (classe, materia, codocente, docente)):
            lezioni[chiave] = lezioni.get(chiave, 0) + quante
    celle, per_lezione = set(), {}
    for classe, giorno, ora, materia, docente, codocente in dati.get('bloccate', []):
        dove = 'Lezione bloccata (%s, %s %s)' % (classe or '?', giorno or '?', ora or '?')
        if (classe, materia, docente, codocente) not in lezioni:
            p.append('%s: %s non è una lezione di %s.' % (dove, ' con '.join(x for x in (materia, docente) if x)
                                                              or 'la lezione scelta', classe or 'questa classe'))
        elif giorno not in giorni or ora not in ore:
            p.append('%s: il giorno o l\'ora non c\'è più.' % dove)
        elif (classe, giorno, ora) in celle:
            p.append('%s: in quella cella c\'è già un\'altra lezione bloccata.' % dove)
        else:
            celle.add((classe, giorno, ora))
            chiave = (classe, materia) + tuple(sorted((docente, codocente)))
            per_lezione[chiave] = per_lezione.get(chiave, 0) + 1
            if per_lezione[chiave] == lezioni[(classe, materia, docente, codocente)] + 1:
                p.append('%s: di %s con %s sono bloccate più ore di quante ne ha.' % (dove, materia, docente))
    # se fin qui va tutto, la parola al programma: legge il caso come lo leggera' per fare l'orario
    if not p:
        try:
            _scuola.leggi_testo(testo(dati), 'la scuola')
        except ValueError as e:
            p.append('Il programma non accetta questi dati: %s.' % e)
    return p[:30]   # (trenta alla volta bastano)


def testo(dati):
    """I dati come file di un caso, nel formato di orario/scuola.py."""
    righe = ['giorni\t' + '\t'.join(dati['giorni']), 'ore\t' + '\t'.join(dati['ore']),
             'obbligatorie\t%d' % dati['obbligatorie'], 'ore_buche\t%s' % dati.get('ore_buche', _scuola.PREFERENZA),
             'entrata\t%s' % dati.get('entrata', _scuola.PREFERENZA),
             'uscita\t%s' % dati.get('uscita', _scuola.PREFERENZA)]
    righe += ['peso\t%s\t%d' % (voce, peso) for voce, peso in sorted(dati.get('pesi', PESI).items()) if peso != 1]
    righe += ['materia\t%s\t%s' % tuple(m) for m in dati['materie']]
    righe += ['aula\t%s\t%s' % tuple(a) for a in dati['aule']]
    righe += ['docente\t%s\t%d\t%d\t%s' % tuple(d[:4]) + ('\t' + d[4] if d[4] else '') for d in dati['docenti']]
    righe += ['\t'.join(['lezione', classe, str(quante), materia, docente] + ([codocente] if codocente else []))
              for classe, materia, docente, codocente, quante in dati['lezioni']]
    righe += ['\t'.join(['blocca', classe, giorno, ora, materia, docente] + ([codocente] if codocente else []))
              for classe, giorno, ora, materia, docente, codocente in dati.get('bloccate', [])]
    return '\n'.join(righe) + '\n'


# ---- l'elenco delle scuole ----

def scuola(numero):
    """Una scuola ({"numero", "nome", "modificata", "dati"}), o None se non c'e'."""
    s = archivio.db().scuola(numero)
    return _aggiornata(s) if s else None


def _aggiornata(s):
    """Una scuola salvata con una versione di prima del sito, con i dati come sono adesso."""
    for docente in s['dati']['docenti']:
        if docente[3] == 'nessuno':   # (quando un docente poteva non avere il giorno libero: diventa «qualunque»)
            docente[3] = 'qualunque'
        if len(docente) < 5:   # (salvata prima che ci fossero i vincoli dei docenti)
            docente.append('')
    s['dati'].setdefault('pesi', dict(PESI))
    s['dati'].setdefault('bloccate', [])   # (salvata prima che ci fossero le lezioni bloccate)
    return s


def tutte():
    """Tutte le scuole, dalla piu' recente."""
    return [_aggiornata(s) for s in reversed(archivio.db().scuole())]


def nuova(nome, dati):
    """Crea una scuola con questi dati e ritorna il suo numero."""
    numero = max(archivio.db().numeri_scuole(), default=0) + 1
    salva(numero, nome, dati)
    return numero


def salva(numero, nome, dati):
    """Salva i dati della scuola, cosi' come sono (messi in forma). Ritorna i problemi che hanno ancora."""
    dati = _pulisci(dati)
    nome = ' '.join(str(nome).split()) or 'Scuola %d' % numero
    archivio.db().salva_scuola({'numero': numero, 'nome': nome, 'modificata': time.time(), 'dati': dati})
    return problemi(dati)


def blocca(numero, scuola_della_prova, orario, celle):
    """Blocca nella scuola le lezioni di alcune celle dell'orario di una prova (la scuola come la legge il programma,
    con il suo orario: una voce per cella). Una lezione gia' bloccata nella stessa cella si sostituisce. Ritorna
    (quante ne ha bloccate, i problemi che i dati hanno dopo). ValueError se la scuola non c'e'."""
    s = scuola(numero)
    if not s:
        raise ValueError('La scuola non c\'è più.')
    G, O, C = (len(scuola_della_prova[x]) for x in ('giorni', 'ore', 'classi'))
    nuove = [bloccata(scuola_della_prova, orario[cella], cella // C // O, cella // C % O)
             for cella in sorted(set(celle)) if 0 <= cella < len(orario) and orario[cella] >= 0]
    dove = {tuple(b[:3]) for b in nuove}
    dati = dict(s['dati'], bloccate=[b for b in s['dati']['bloccate'] if tuple(b[:3]) not in dove] + nuove)
    return len(nuove), salva(numero, s['nome'], dati)


def elimina(numero):
    archivio.db().elimina_scuola(numero)


# ---- la copia di tutte le scuole, in un file ----
# Un file JSON da tenere da parte (sul computer, in una chiavetta): {"copia": "orario", "versione": 1, "fatta": tempo,
# "scuole": [{"numero", "nome", "modificata", "dati"}, ...]}. Si ricarica dalla pagina delle scuole: ogni scuola del
# file diventa una scuola nuova (con un numero nuovo: quelle che ci sono restano come sono).

def copia():
    """Tutte le scuole, come contenuto del file di copia."""
    return {'copia': 'orario', 'versione': 1, 'fatta': time.time(), 'scuole': list(reversed(tutte()))}


def carica(contenuto):
    """Le scuole di un file di copia, aggiunte come scuole nuove. Ritorna quante. ValueError se il file non e' una
    copia delle scuole (o una scuola non e' scritta come deve: allora non se ne aggiunge nessuna)."""
    if not isinstance(contenuto, dict) or contenuto.get('copia') != 'orario' or not isinstance(contenuto.get('scuole'), list):
        raise ValueError('Questo file non è una copia delle scuole fatta dal sito.')
    # prima si controllano tutte (i dati messi in forma come quando si salvano), poi si aggiungono
    pronte = []
    for s in contenuto['scuole']:
        try:
            dati = _aggiornata({'dati': dict(s['dati'])})['dati']
            pronte.append((str(s.get('nome') or ''), _pulisci(dati)))
        except (KeyError, TypeError, ValueError):
            raise ValueError('Nel file la scuola «%s» non è scritta come deve: non ho caricato niente.'
                             % (s.get('nome') if isinstance(s, dict) else '?'))
    for nome, dati in pronte:
        nuova(nome, dati)
    return len(pronte)
