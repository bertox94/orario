"""I test: un elenco di casi casuali (seme, classi, con o senza ritardi) di cui si rifa' l'orario, per vedere se i
risultati cambiano quando cambia il programma, e i test delle regole. (Fino al 30 novembre 2026 si chiamavano «test
notturni», e questo file notturni.py: partivano ogni notte.)

Dal 29 novembre 2026 (richiesta di Alb) non li esegue piu' questo computer: li esegue GitHub
(.github/workflows/test.yml), su quattro macchine sue. Qui si fanno due cose (github.py):
- si cambia l'elenco dei casi e il tempo di ogni caso: e' il file prove/casi.json del repository, quello che
  GitHub legge a ogni esecuzione. Ogni cambiamento e' un commit in main, fatto con il token di GitHub;
- si mostrano i risultati dell'ultima esecuzione, e che cosa e' cambiato rispetto a quella prima.
"""
from . import github

MAX_SECONDI = 3600   # il tempo massimo che un caso puo' avere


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
     "casi": [{"seme", "classi", "ritardi", "ultimo": la riga dell'ultima esecuzione o None, "prima": idem}, ...]}"""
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
        righe.append({tuple(r['caso']): r for r in esecuzione['righe']} if esecuzione else {})
        if esecuzione:
            s[nome] = {k: esecuzione.get(k) for k in ('quando', 'commit', 'esecuzione', 'tempo')}
    regole_prima = _test_delle_regole((prima or {}).get('regole'))
    s['regole'] = [dict(r, prima=regole_prima.get(nome, {}).get('esito'))
                   for nome, r in _test_delle_regole((ultima or {}).get('regole')).items()]
    for seme, classi, ritardi in dati['casi']:
        chiave = (seme, classi, ritardi)
        s['casi'].append({'seme': seme, 'classi': classi, 'ritardi': ritardi,
                          'ultimo': righe[0].get(chiave), 'prima': righe[1].get(chiave)})
    return s


def aggiungi(nuovi):
    """Aggiunge i casi (seme, classi, ritardi) che non ci sono gia'. Ritorna quanti ne ha aggiunti."""
    aggiunti = []

    def cambia(dati):
        presenti = {tuple(c) for c in dati['casi']}
        aggiunti.extend(sorted({(s, k, int(r)) for s, k, r in nuovi} - presenti))
        return {'tempo': dati['tempo'], 'casi': list(presenti) + aggiunti}
    github.salva(cambia, 'Test: casi aggiunti dal sito')
    return len(aggiunti)


def togli(da_togliere):
    """Toglie i casi (seme, classi, ritardi)."""
    via = {tuple(c) for c in da_togliere}
    github.salva(lambda dati: {'tempo': dati['tempo'], 'casi': [c for c in dati['casi'] if tuple(c) not in via]},
                 'Test: casi tolti dal sito')


def imposta(tempo):
    """Il tempo di ogni caso, in secondi."""
    if not 1 <= tempo <= MAX_SECONDI:
        raise ValueError('Il tempo di un caso va da 1 a %d secondi.' % MAX_SECONDI)
    github.salva(lambda dati: {'tempo': tempo, 'casi': dati['casi']},
                 'Test: %d secondi per caso (dal sito)' % tempo)
