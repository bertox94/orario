"""Il secondo metodo che fa l'orario: lo stesso caso chiesto a un altro risolutore, CP-SAT di OR-Tools
(pip install ortools). Le regole sono le otto di scuola.py, le stesse di esatto.py; cambia chi le risolve.

CP-SAT e' una ricerca che impara dai vicoli ciechi: fissa delle scelte, ne tira le conseguenze, e quando arriva a una
contraddizione ricava quali poche scelte l'hanno causata e non le rifa' piu' insieme. HiGHS (esatto.py) invece fa i
conti su tutta la settimana insieme. I due inciampano su casi diversi: per questo girano tutti e due (insieme.py).
Qui le regole si scrivono in modo piu' diretto che in esatto.py:
- «esattamente uno», «al massimo uno», «se questo allora quello» sono richieste gia' pronte;
- la giornata di un docente (regola 6) e' una tabella: l'elenco delle giornate consentite, e la sua deve essere una
  di quelle.

Misurato il 27 novembre 2026 sul Raspberry, 480 casi con 60 secondi: risponde in 472 (HiGHS, su una macchina piu'
veloce, in 476), mai in contraddizione con HiGHS; insieme rispondono in 479.

Le incognite, tutte si'/no:
- x[v, g, h]      la voce v e' nell'ora h del giorno g (solo dove i suoi docenti sono a scuola: le altre non esistono);
- b[k, g, h]      la classe k in quell'ora ha l'ora buca (solo dopo le ore obbligatorie);
- y[t, g, h]      il docente t ha lezione in quell'ora (in una classe qualunque);
- q[t, k, g, h]   il docente t ha lezione nella classe k in quell'ora;
- e[t, k, g]      il docente t quel giorno entra nella classe k;
- w[t, g]         il docente t quel giorno insegna.
"""
import itertools
import os
import threading
import time

from ortools.sat.python import cp_model

from .scuola import BUCA, PREFERENZA, QUALUNQUE, buche_consentite, docenti_della_voce, fissa, ha_preferenze

TROVATO, IMPOSSIBILE, LIMITE_DI_TEMPO = 'trovato', 'impossibile', 'limite di tempo'


def modello(scuola, cp=cp_model):
    """Il caso scritto per CP-SAT. Ritorna (il modello, le x, le b): x e b sono dizionari, e una cella che manca vuol
    dire «qui no». (`cp` si puo' sostituire nelle prove con un finto risolutore che controlla solo le regole.)"""
    G, O, C = len(scuola['giorni']), len(scuola['ore']), len(scuola['classi'])
    voci, docenti = scuola['voci'], scuola['docenti']
    V, T = len(voci), len(docenti)
    m = cp.CpModel()
    docenti_di = [docenti_della_voce(voce) for voce in voci]

    # ---- le x: solo dove tutti i docenti della voce sono a scuola (regola 3: ingresso, uscita, giorno preciso) ----
    x = {}
    for v in range(V):
        suoi = [docenti[t] for t in docenti_di[v]]
        # (l'ingresso e l'uscita contano qui solo per i docenti per cui sono un obbligo; per gli altri sono una
        # preferenza: prima e dopo si puo', e costa: vedi sotto)
        ingresso = max([docenti[t][1] for t in docenti_di[v] if fissa(scuola, 'entrata', t)], default=0)
        uscita = min([docenti[t][2] for t in docenti_di[v] if fissa(scuola, 'uscita', t)], default=O)
        for g in range(G):
            if any(d[3] == g for d in suoi):
                continue
            for h in range(ingresso, min(uscita, O)):
                x[v, g, h] = m.NewBoolVar('x_%d_%d_%d' % (v, g, h))
    # ---- le b: solo dopo le ore obbligatorie (regola 7) ----
    b = {(k, g, h): m.NewBoolVar('b_%d_%d_%d' % (k, g, h))
         for k in range(C) for g in range(G) for h in range(scuola['obbligatorie'], O)}

    voci_della_classe = [[v for v in range(V) if voci[v][0] == k] for k in range(C)]
    voci_del_docente = [[v for v in range(V) if t in docenti_di[v]] for t in range(T)]

    def uguale_alla_somma(nome, termini):
        """Un'incognita si'/no che vale quanto la somma dei termini (che e' al massimo 1). None se non ce ne sono."""
        if not termini:
            return None
        if len(termini) == 1:
            return termini[0]
        nuova = m.NewBoolVar(nome)
        m.Add(nuova == sum(termini))
        return nuova

    # ---- regola 1 (le ore) e regola 7 (la giornata della classe) ----
    for k in range(C):
        for g in range(G):
            for h in range(O):
                # in ogni cella una cosa sola: una voce della classe, o l'ora buca
                m.AddExactlyOne([x[v, g, h] for v in voci_della_classe[k] if (v, g, h) in x]
                                + ([b[k, g, h]] if (k, g, h) in b else []))
                # dopo un'ora buca solo ore buche
                if (k, g, h) in b and h + 1 < O:
                    m.AddImplication(b[k, g, h], b[k, g, h + 1])
    for v in range(V):
        # ogni voce fa le sue ore nella settimana (se non ha nessun posto dove stare, il caso e' impossibile)
        posti = [x[v, g, h] for g in range(G) for h in range(O) if (v, g, h) in x]
        if posti:
            m.Add(sum(posti) == voci[v][3])
        else:
            m.AddBoolOr([])

    # ---- regola 6: le giornate che un docente puo' avere. Ogni giornata e' scritta come una riga di 0 e 1, uno per
    #      ora, con in fondo quanto «costa»: 0 se rispetta la regola sulle ore buche (scuola.buche_consentite), 1 se no.
    #      Con le ore buche come obbligo si tengono solo quelle che costano 0; come preferenza anche le altre, purche'
    #      stiano sotto il tetto delle ore buche, e si rende minimo il costo. ----
    preferenza = scuola['ore_buche'] == PREFERENZA
    giornate = []
    for quante in range(min(O, scuola['lezioni_al_giorno']) + 1):
        for ore in itertools.combinations(range(O), quante):
            buche = ore[-1] - ore[0] + 1 - quante if ore else 0
            poche, tante = buche_consentite(scuola, quante)
            costa = int(bool(ore) and not poche <= buche <= tante)
            if not costa or (preferenza and buche <= scuola['tetto_buche']):
                giornate.append(tuple(int(h in ore) for h in range(O)) + (costa,))
    # con delle preferenze: per ogni docente e giorno l'incognita «questa giornata non rispetta la regola», per il
    # peso di quella preferenza
    pagate = []

    for t in range(T):
        classi_sue = sorted({voci[v][0] for v in voci_del_docente[t]})
        materie_sue = sorted({voci[v][4] for v in voci_del_docente[t]})
        giorni_di_lezione = []
        for g in range(G):
            # y: in ogni ora la somma delle x delle sue voci; al massimo una (regola 2: una classe per volta)
            y = []
            for h in range(O):
                termini = [x[v, g, h] for v in voci_del_docente[t] if (v, g, h) in x]
                if len(termini) > 1:
                    m.AddAtMostOne(termini)
                y.append(uguale_alla_somma('y_%d_%d_%d' % (t, g, h), termini))
            if not any(i is not None for i in y):
                continue   # quel giorno non puo' insegnare
            # regola 6: la sua giornata e' una di quelle della tabella (le ore in cui non puo' insegnare valgono 0)
            presenti = [h for h in range(O) if y[h] is not None]
            possibili = [gi for gi in giornate if not any(gi[h] for h in range(O) if h not in presenti)]
            if preferenza:
                paga = m.NewBoolVar('p_%d_%d' % (t, g))
                pagate.append(scuola['pesi']['ore_buche'] * paga)
                m.AddAllowedAssignments([y[h] for h in presenti] + [paga],
                                        sorted({tuple(gi[h] for h in presenti) + (gi[O],) for gi in possibili}))
            else:
                m.AddAllowedAssignments([y[h] for h in presenti],
                                        sorted({tuple(gi[h] for h in presenti) for gi in possibili}))
            # regola 3, l'ora di ingresso come preferenza: «pagata» se quel giorno ha una lezione prima dell'ingresso
            presto = [y[h] for h in range(min(docenti[t][1], O)) if y[h] is not None]
            if presto and not fissa(scuola, 'entrata', t):
                paga = m.NewBoolVar('pe_%d_%d' % (t, g))
                m.AddMaxEquality(paga, presto)
                pagate.append(scuola['pesi']['entrata'] * paga)
            # e l'ora di uscita, allo stesso modo: «pagata» se quel giorno ha una lezione dall'uscita in poi
            tardi = [y[h] for h in range(docenti[t][2], O) if y[h] is not None]
            if tardi and not fissa(scuola, 'uscita', t):
                paga = m.NewBoolVar('pu_%d_%d' % (t, g))
                m.AddMaxEquality(paga, tardi)
                pagate.append(scuola['pesi']['uscita'] * paga)
            # w: quel giorno insegna (per il giorno libero qualunque)
            w = m.NewBoolVar('w_%d_%d' % (t, g))
            m.AddMaxEquality(w, [y[h] for h in presenti])
            giorni_di_lezione.append(w)
            # regola 4 (in una classe: al massimo tante ore, di seguito)
            for k in classi_sue:
                q = [uguale_alla_somma('q_%d_%d_%d_%d' % (t, k, g, h),
                                       [x[v, g, h] for v in voci_del_docente[t] if voci[v][0] == k and (v, g, h) in x])
                     for h in range(O)]
                ci_sono = [i for i in q if i is not None]
                if not ci_sono:
                    continue
                m.Add(sum(ci_sono) <= scuola['ore_di_seguito'])
                # di seguito: se c'e' in due ore c'e' anche in tutte quelle in mezzo
                for a in range(O):
                    for c in range(a + 2, O):
                        if q[a] is not None and q[c] is not None:
                            for h in range(a + 1, c):
                                if q[h] is None:
                                    m.AddBoolOr([q[a].Not(), q[c].Not()])
                                else:
                                    m.AddBoolOr([q[a].Not(), q[c].Not(), q[h]])
            # regola 5: al massimo tante materie diverse nel giorno. z: quel giorno insegna quella materia.
            # (Solo per chi ha piu' materie del massimo.)
            if len(materie_sue) > scuola['materie_al_giorno']:
                insegna = []
                for materia in materie_sue:
                    lezioni = [x[v, g, h] for v in voci_del_docente[t] if voci[v][4] == materia
                               for h in range(O) if (v, g, h) in x]
                    if lezioni:
                        z = m.NewBoolVar('z_%d_%d_%d' % (t, materia, g))
                        m.AddMaxEquality(z, lezioni)
                        insegna.append(z)
                if len(insegna) > scuola['materie_al_giorno']:
                    m.Add(sum(insegna) <= scuola['materie_al_giorno'])
        # regola 3, il giorno libero qualunque: almeno un giorno senza lezioni
        if docenti[t][3] == QUALUNQUE:
            m.Add(sum(giorni_di_lezione) <= G - 1)

    # ---- regola 8: in ogni ora le lezioni di un tipo di aula non sono piu' delle aule di quel tipo ----
    quante_aule = {}
    for _, tipo in scuola['aule']:
        quante_aule[tipo] = quante_aule.get(tipo, 0) + 1
    for tipo, quante in sorted(quante_aule.items()):
        sue = [v for v in range(V) if scuola['materie'][voci[v][4]][1] == tipo]
        if len({voci[v][0] for v in sue}) > quante:
            for g in range(G):
                for h in range(O):
                    insieme = [x[v, g, h] for v in sue if (v, g, h) in x]
                    if len(insieme) > quante:
                        m.Add(sum(insieme) <= quante)
    # ---- regola 9: ogni lezione bloccata e' nella sua cella (se la' i suoi docenti non ci possono essere, la x non
    #      esiste: il caso e' impossibile) ----
    for v, g, h in scuola.get('bloccate', []):
        if (v, g, h) in x:
            m.Add(x[v, g, h] == 1)
        else:
            m.AddBoolOr([])
    # con la preferenza: meno giornate pagate possibile
    if pagate:
        m.Minimize(sum(pagate))
    return m, x, b


class _A_ogni_orario(cp_model.CpSolverSolutionCallback):
    """Quello che CP-SAT chiama ogni volta che trova un orario (con delle preferenze: ogni volta che ne trova uno
    migliore). Tiene il migliore trovato (`orario`, e `costo`: quanto costa), e lo passa avanti, ma non piu' di una
    volta ogni due secondi dopo il primo."""

    def __init__(self, orario_da, quanto_costa, passa):
        cp_model.CpSolverSolutionCallback.__init__(self)
        self.orario_da, self.quanto_costa, self.passa = orario_da, quanto_costa, passa
        self.ultima, self.orario, self.costo = 0, None, None

    def on_solution_callback(self):
        self.orario = self.orario_da(self.Value)
        self.costo = self.quanto_costa(self.orario)
        if self.passa and time.time() - self.ultima >= 2:
            self.ultima = time.time()
            self.passa(self.orario)


def risolvi(scuola, tempo=300, intanto=None, fili=None, partenza_da=None, partito=None):
    """Come esatto.risolvi: ritorna (esito, orario, aule, secondi, ottimo), e chiama `intanto(orario, aule)` con gli
    orari che trova strada facendo, quando la scuola ha delle preferenze. `fili`: quanti processori usa (se non e'
    detto: fino a quattro, lasciandone uno libero per l'altro metodo, che gira insieme a questo).

    La staffetta (solo con delle preferenze). `partenza_da` e' una coda da cui possono arrivare, a ricerca gia'
    cominciata, orari validi trovati da qualcun altro (insieme.py ci mette quelli di HiGHS). Quando ne arriva uno
    che costa meno del migliore che CP-SAT ha in mano (o CP-SAT non ne ha ancora nessuno), CP-SAT si ferma e riparte
    da quello, nel tempo che resta: trovare il primo orario e' dove fa piu' fatica, migliorarne uno e' dove va
    meglio. `partito()`, se c'e', e' chiamata ogni volta che succede."""
    from . import esatto   # (solo per dare le aule all'orario trovato: e' lo stesso passaggio)
    from .scuola import costo as quanto_costa
    G, O, C = len(scuola['giorni']), len(scuola['ore']), len(scuola['classi'])
    partenza = time.time()
    m, x, buche = modello(scuola)
    voci_della_classe = [[v for v in range(len(scuola['voci'])) if scuola['voci'][v][0] == k] for k in range(C)]
    conti = esatto._Conti(scuola)

    def orario_da(valore):
        # dalla risposta all'orario: in ogni cella la voce la cui x vale 1, o l'ora buca
        orario = []
        for g in range(G):
            for h in range(O):
                for k in range(C):
                    messa = [v for v in voci_della_classe[k] if (v, g, h) in x and valore(x[v, g, h])]
                    orario.append(messa[0] if messa else BUCA)
        return orario

    risolutore = cp_model.CpSolver()
    risolutore.parameters.max_time_in_seconds = float(tempo)
    risolutore.parameters.num_search_workers = fili or max(1, min(4, (os.cpu_count() or 2) - 1))
    if not ha_preferenze(scuola):
        stato = risolutore.Solve(m)
        secondi = time.time() - partenza
        if stato == cp_model.INFEASIBLE:
            return IMPOSSIBILE, None, None, secondi, False
        if stato not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
            return LIMITE_DI_TEMPO, None, None, secondi, False
        orario = orario_da(risolutore.Value)
        return TROVATO, orario, conti.aule(orario), secondi, True

    a_ogni_orario = _A_ogni_orario(orario_da, lambda orario: quanto_costa(scuola, orario),
                                   (lambda orario: intanto(orario, conti.aule(orario))) if intanto else None)
    arrivato = [None]   # l'orario da cui ripartire, quando ne arriva uno migliore di quello che c'e'
    finito = []         # (non vuoto: la ricerca e' finita, il filo che ascolta puo' smettere)

    def ascolta():
        # in un filo a parte: aspetta gli orari degli altri; se uno costa meno del migliore di qui, ferma la ricerca
        # (insistendo finche' non si e' fermata davvero: potrebbe non essere ancora partita)
        while not finito:
            orario = partenza_da.get()
            if orario and (a_ogni_orario.costo is None or quanto_costa(scuola, orario) < a_ogni_orario.costo):
                arrivato[0] = orario
                while arrivato[0] is orario and not finito:
                    try:
                        risolutore.StopSearch()
                    except Exception:
                        pass
                    time.sleep(0.2)
    if partenza_da is not None:
        threading.Thread(target=ascolta, daemon=True).start()
    while True:
        stato = risolutore.Solve(m, a_ogni_orario)
        da_qui, resta = arrivato[0], tempo - (time.time() - partenza)
        if da_qui is None or stato in (cp_model.OPTIMAL, cp_model.INFEASIBLE) or resta <= 0:
            break
        # da capo, con l'orario arrivato come suggerimento: le x e le b; le altre incognite ne discendono
        try:
            m.ClearHints()
        except AttributeError:   # (versioni di OR-Tools senza ClearHints)
            m.Proto().ClearField('solution_hint')
        for (v, g, h), incognita in x.items():
            m.AddHint(incognita, int(da_qui[(g * O + h) * C + scuola['voci'][v][0]] == v))
        for (k, g, h), incognita in buche.items():
            m.AddHint(incognita, int(da_qui[(g * O + h) * C + k] == BUCA))
        # (l'orario arrivato e' da adesso il migliore che c'e' qui: se la ricerca nuova non trova niente, resta lui)
        a_ogni_orario.orario, a_ogni_orario.costo = da_qui, quanto_costa(scuola, da_qui)
        arrivato[0] = None
        if partito:
            partito()
        risolutore.parameters.max_time_in_seconds = float(resta)
    finito.append(True)
    secondi = time.time() - partenza
    if stato == cp_model.INFEASIBLE:
        return IMPOSSIBILE, None, None, secondi, False
    if stato in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        orario = orario_da(risolutore.Value)
    elif a_ogni_orario.orario:
        orario = a_ogni_orario.orario   # (l'ultima ricerca non ha trovato niente: resta il migliore di prima)
    else:
        return LIMITE_DI_TEMPO, None, None, secondi, False
    # «ottimo»: CP-SAT ha finito, cioe' ha dimostrato che meno di cosi' non si paga
    return TROVATO, orario, conti.aule(orario), secondi, stato == cp_model.OPTIMAL


def accetta(scuola, orario):
    """Per i test delle regole (prove/regole.py): questo modello accetta questo orario? Si fissano le x e le b ai
    valori dell'orario e si chiede a CP-SAT se il resto si puo' completare. Ritorna (accettato, costo), come
    esatto.accetta."""
    G, O, C = len(scuola['giorni']), len(scuola['ore']), len(scuola['classi'])
    m, x, b = modello(scuola)
    messe = set()
    for cella, v in enumerate(orario):
        g, h, k = cella // C // O, cella // C % O, cella % C
        chiave = (k, g, h) if v == BUCA else (v, g, h)
        if chiave not in (b if v == BUCA else x) or (v != BUCA and scuola['voci'][v][0] != k):
            return False, None   # una cosa che il modello non prevede nemmeno (regola 3, regola 7, o un'altra classe)
        messe.add((v == BUCA, chiave))
    for chiave, incognita in x.items():
        m.Add(incognita == int((False, chiave) in messe))
    for chiave, incognita in b.items():
        m.Add(incognita == int((True, chiave) in messe))
    risolutore = cp_model.CpSolver()
    risolutore.parameters.max_time_in_seconds = 60.0
    risolutore.parameters.num_search_workers = 1
    stato = risolutore.Solve(m)
    if stato not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        return False, None
    return True, int(round(risolutore.ObjectiveValue())) if ha_preferenze(scuola) else None
