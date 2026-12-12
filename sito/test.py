"""I test: un elenco di casi casuali (seme, classi) di cui si rifa' l'orario, per vedere se i
risultati cambiano quando cambia il programma, e i test delle regole. (Fino al 30 novembre 2026 si chiamavano «test
notturni», e questo file notturni.py: partivano ogni notte.)

Dal 29 novembre 2026 (richiesta di Alb) non li esegue piu' questo computer: li esegue GitHub
(.github/workflows/test.yml), su quattro macchine sue. Qui si fanno due cose (github.py):
- si cambia l'elenco dei casi e il tempo di ogni caso: e' il file prove/casi.json del repository, quello che
  GitHub legge a ogni esecuzione. Ogni cambiamento e' un commit in main, fatto con il token di GitHub;
- si mostrano i risultati dell'ultima esecuzione, e che cosa e' cambiato rispetto a quella prima.

Fino al 7 dicembre 2026 un caso era (seme, classi, ritardi 0 | 1); da allora (richiesta di Alb) ogni caso ha docenti
che entrano tardi, e un caso e' (seme, classi). Nei risultati e nel file dei casi scritti prima, un caso «con» e' lo
stesso caso di adesso, uno «senza» non si guarda piu' (_caso).
"""
from . import github

MAX_SECONDI = 3600   # il tempo massimo che un caso puo' avere
# i casi dei test sono una griglia, classi x semi (12 dicembre 2026, richiesta di Alb): semi da 0 a 39, classi da 1 a 70
SEMI, MAX_CLASSI = 40, 70


def _caso(scritto):
    """Un caso come (seme, classi), da come e' scritto: [seme, classi], o come prima del 7 dicembre 2026 [seme,
    classi, ritardi]. Un caso vecchio «senza ritardi» non c'e' piu': None. (Lo stesso di prove/casi.py.)"""
    if len(scritto) > 2 and not scritto[2]:
        return None
    return tuple(scritto[:2])


def _test_delle_regole(regole):
    """I test delle regole (prove/regole.py) come righe, una per test: {"nome", "orari", "metodi": {metodo: in
    quanti e' d'accordo con la verifica}, "esito": «superato» o «fallito»}. Un test e' superato se ogni metodo e'
    d'accordo con la verifica su tutti i suoi orari (e, per una regola, se c'e' almeno un orario che viola solo lei)."""
    if not regole:
        return {}
    def riga(nome, x, serve_solo=False):
        metodi = {m: x[m] for m in regole['metodi']}
        superato = all(n == x['orari'] for n in metodi.values()) and not (serve_solo and not x.get('solo'))
        return {'nome': nome, 'orari': x['orari'], 'metodi': metodi, 'esito': 'superato' if superato else 'fallito'}
    righe = [riga('Regole: un orario giusto è accettato', regole['giusti'])]
    righe += [riga('Regole: rifiutato chi viola «%s»' % x['regola'], x, True) for x in regole['regole']]
    righe.append(riga('Regole: stesso conto delle preferenze', regole['preferenza']))
    return {r['nome']: r for r in righe}


def situazione():
    """Tutto quello che la pagina mostra:
    {"tempo", "puo_scrivere": c'e' il token, "errore": perche' GitHub non si e' letto (o None),
     "ultima", "prima": le due esecuzioni senza le righe ({"quando", "commit", "esecuzione", "tempo"}, o None),
     "regole": i test delle regole, uno per riga (_test_delle_regole), ognuno con «prima»: il suo esito la volta prima,
     "casi": [{"seme", "classi", "ultimo": la riga dell'ultima esecuzione o None, "prima": idem}, ...]}"""
    s = {'tempo': 30, 'casi': [], 'regole': [], 'ultima': None, 'prima': None, 'errore': None,
         'puo_scrivere': github.token() is not None}
    try:
        dati = github.casi()
        ultima, prima = github.risultati()
    except ValueError as e:
        s['errore'] = str(e)
        return s
    s['tempo'] = dati['tempo']
    righe = []
    for esecuzione, nome in ((ultima, 'ultima'), (prima, 'prima')):
        righe.append({_caso(r['caso']): r for r in esecuzione['righe']} if esecuzione else {})
        if esecuzione:
            s[nome] = {k: esecuzione.get(k) for k in ('quando', 'commit', 'esecuzione', 'tempo')}
    regole_prima = _test_delle_regole((prima or {}).get('regole'))
    s['regole'] = [dict(r, prima=regole_prima.get(nome, {}).get('esito'))
                   for nome, r in _test_delle_regole((ultima or {}).get('regole')).items()]
    for chiave in sorted({_caso(c) for c in dati['casi']} - {None}):
        s['casi'].append({'seme': chiave[0], 'classi': chiave[1],
                          'ultimo': righe[0].get(chiave), 'prima': righe[1].get(chiave)})
    return s


def scelti(seme=None, classi=None, casi=''):
    """I casi da aggiungere, come li chiede la pagina: una classe con tutti i semi (solo `classi`), un seme con tutte le
    classi (solo `seme`), o le caselle scelte nella griglia (`casi`: «seme-classi», separati da virgole).
    ValueError se un seme o una classe e' fuori dalla griglia."""
    if classi is not None:
        nuovi = [(s, classi) for s in range(SEMI)]
    elif seme is not None:
        nuovi = [(seme, c) for c in range(1, MAX_CLASSI + 1)]
    else:
        nuovi = [tuple(int(x) for x in c.split('-')) for c in casi.split(',') if c]
    if not nuovi or any(len(c) != 2 or not (0 <= c[0] < SEMI and 1 <= c[1] <= MAX_CLASSI) for c in nuovi):
        raise ValueError('I semi dei test vanno da 0 a %d, le classi da 1 a %d.' % (SEMI - 1, MAX_CLASSI))
    return nuovi


def aggiungi(nuovi):
    """Aggiunge i casi (seme, classi) che non ci sono gia'. Ritorna quanti ne ha aggiunti. ValueError se ci sono gia'
    tutti: su GitHub non si scrive niente."""
    aggiunti = []

    def cambia(dati):
        # (i casi gia' scritti, come sono adesso: un caso vecchio «senza ritardi» si toglie)
        presenti = {_caso(c) for c in dati['casi']} - {None}
        aggiunti.extend(sorted(set(nuovi) - presenti))
        if not aggiunti:
            raise ValueError('Questi casi ci sono già tutti.')
        return {'tempo': dati['tempo'], 'casi': list(presenti) + aggiunti}
    github.salva(cambia, 'Test: casi aggiunti dal sito')
    return len(aggiunti)


def togli(da_togliere):
    """Toglie i casi (seme, classi)."""
    via = {tuple(c) for c in da_togliere} | {None}
    github.salva(lambda dati: {'tempo': dati['tempo'], 'casi': [_caso(c) for c in dati['casi'] if _caso(c) not in via]},
                 'Test: casi tolti dal sito')


def imposta(tempo):
    """Il tempo di ogni caso, in secondi."""
    if not 1 <= tempo <= MAX_SECONDI:
        raise ValueError('Il tempo di un caso va da 1 a %d secondi.' % MAX_SECONDI)
    github.salva(lambda dati: {'tempo': tempo, 'casi': dati['casi']},
                 'Test: %d secondi per caso (dal sito)' % tempo)
