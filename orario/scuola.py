"""La scuola: giorni, ore, classi, docenti, materie, aule e le lezioni da mettere in orario; e la lettura di un caso
da file.

LE PAROLE
- cella: un posto dell'orario, cioe' una classe in un'ora di un giorno. Le celle sono numerate un'ora dopo l'altra, e
  dentro l'ora una classe dopo l'altra: (giorno * ore + ora) * classi + classe.
- voce: una lezione di una classe: una materia, fatta da un docente da solo oppure da una coppia (docente e codocente
  insieme), con le ore che devono fare in una settimana. In una cella va una voce, oppure un'ora buca.
- materia: quello che si insegna in una lezione. Un docente puo' insegnare piu' materie: nella stessa classe sono voci
  separate. Ogni materia chiede un tipo di aula (normale, laboratorio, palestra...: un nome qualunque).
- aula: ogni lezione si fa in un'aula, del tipo che la sua materia chiede. Tutte le aule della scuola sono contate,
  anche quelle normali.
- ingresso: l'ora (indice, da 0) da cui un docente e' a scuola; prima non puo' insegnare. Vale per tutti i giorni.
  Al piu' tardi la terza ora (INGRESSO_MASSIMO): un docente non comincia piu' tardi di cosi'.
- uscita: l'ora (indice) da cui un docente non e' piu' a scuola: insegna solo nelle ore prima. Vale per tutti i
  giorni. Chi resta fino alla fine ha come uscita il numero delle ore. Al piu' presto la penultima ora
  (USCITA_IN_ANTICIPO): un docente puo' mancare nelle ultime due ore, non prima.
- giorno libero: un giorno in cui il docente non insegna. Ogni docente ne ha uno: un giorno preciso, oppure, quando
  non e' specificato, «uno qualunque»: quale sia lo sceglie il programma.
- ore obbligatorie: le prime ore di ogni giorno, che in ogni classe hanno sempre lezione.
- lezione bloccata: un'ora di una voce che la scuola mette a mano in una cella precisa (un giorno e un'ora); il
  programma fa il resto intorno (7 dicembre 2026, richiesta di Alb).

LE REGOLE DI UN ORARIO (le controlla verifica.py; esatto.py le scrive come conti). Sono otto:
1. LE ORE: ogni voce fa esattamente le sue ore, nella sua classe;
2. UNA CLASSE PER VOLTA: un docente e' in una sola classe per volta;
3. A SCUOLA: un docente insegna solo quando e' a scuola: non prima della sua ora di ingresso, non dalla sua ora di
   uscita in poi, non nel suo giorno libero. L'ora di ingresso puo' essere un OBBLIGO o una PREFERENZA (la scuola
   lo dice in "entrata"; se non lo dice e' una preferenza): come preferenza un docente puo' avere lezione prima
   della sua ora di ingresso, ma ogni giornata in cui succede «costa» (vedi giornate_prima_dell_entrata). Lo stesso
   per l'ora di uscita ("uscita"; giornate_dopo_l_uscita): come preferenza puo' avere lezione anche dopo. Ogni docente ha un giorno libero: chi non ne ha uno preciso ha almeno
   un giorno senza lezioni, uno qualunque;
4. IN UNA CLASSE: in una classe, in un giorno, un docente fa al massimo ORE_DI_SEGUITO ore, e le fa di seguito, senza
   buchi (contando insieme tutte le sue voci li': da solo, in coppia, di tutte le sue materie);
5. LE MATERIE: in un giorno un docente insegna al massimo MATERIE_AL_GIORNO materie diverse, in tutte le sue classi
   insieme. (Fino al 30 novembre 2026 la regola 5 era «al massimo 3 classi al giorno»: cambiata su richiesta di
   Alb.)
6. LA GIORNATA DEL DOCENTE: in un giorno un docente insegna al massimo LEZIONI_AL_GIORNO ore, in tutte le sue classi
   insieme. Le sue ore buche (ore senza lezione tra la sua prima e la sua ultima lezione del giorno: quelle prima
   della prima e dopo l'ultima non contano) dipendono da quante ore insegna quel giorno: con meno di
   ORE_PER_UNA_BUCA ore, nessuna; da ORE_PER_UNA_BUCA in su, al massimo BUCHE_AL_GIORNO; e se insegna il massimo
   (LEZIONI_AL_GIORNO) la pausa e' obbligatoria: esattamente BUCHE_AL_GIORNO (vedi buche_consentite). Con i numeri
   di adesso: fino a 3 ore nessuna, con 4 nessuna o una, con 5 una.
   Questa parte sulle ore buche puo' essere un OBBLIGO oppure una PREFERENZA (la scuola lo dice in "ore_buche"; se
   non lo dice e' una preferenza). Come preferenza: e' tassativo solo che le ore buche di un giorno non siano piu'
   di TETTO_BUCHE; ogni giornata di un docente che non rispetta la regola qui sopra si puo' fare, ma «costa», e si
   cerca l'orario con meno giornate cosi' (vedi giornate_fuori_regola);
7. LA GIORNATA DELLA CLASSE: in ogni classe le prime ore di ogni giorno (le obbligatorie) hanno lezione, e dopo
   un'ora buca la classe quel giorno non ha piu' lezione;
8. LE AULE: ogni lezione si fa in un'aula del tipo che la sua materia chiede, e in un'aula c'e' una classe per volta.
Quando la scuola blocca delle lezioni a mano c'e' una regola in piu':
9. LE LEZIONI BLOCCATE: ogni lezione bloccata e' nella sua cella (le altre ore della stessa voce le mette il programma).
(Fino al 27 novembre 2026 erano scritte come tredici regole: le stesse, una per frase. Sono state raggruppate su
richiesta di Alb; gli orari non cambiano.)

LA SCUOLA e' un dizionario:
    {"giorni": [nomi], "ore": [nomi], "classi": [nomi], "obbligatorie": N,
     "ore_di_seguito": 3, "materie_al_giorno": 4, "buche_al_giorno": 1, "ore_per_una_buca": 4, "tetto_buche": 2,
     "ore_buche": "preferenza" | "obbligo",
     "entrata": "preferenza" | "obbligo", "uscita": "preferenza" | "obbligo",
     "lezioni_al_giorno": 5,
     "pesi": {"ore_buche": 1, "entrata": 1, "uscita": 1},          quanto pesa ogni preferenza non rispettata
     "docenti": [[nome, ingresso, uscita, giorno libero, vincoli], ...],
                        giorno libero: un giorno, o QUALUNQUE; vincoli: ENTRATA_FISSA + USCITA_FISSA (o 0)
     "materie": [[nome, tipo di aula], ...], "aule": [[nome, tipo], ...],
     "voci": [[classe, docente, codocente o -1, ore, materia], ...],
     "bloccate": [[voce, giorno, ora], ...]}       le lezioni bloccate (regola 9), in ordine; una per cella
Classi, docenti, materie e aule sono numerati nell'ordine in cui compaiono nel file. Le voci sono in ordine di classe,
poi di docente, di codocente e di materia; in una coppia il docente con il numero piu' basso viene per primo, cosi' la stessa coppia
nella stessa classe, con la stessa materia, e' sempre la stessa voce.

IL FILE DI UN CASO: testo, una riga per cosa, con i campi separati da TAB (le righe vuote e quelle che cominciano con
# si saltano):
    giorni  Lun  Mar  ...            i nomi dei giorni, nell'ordine
    ore  08  09  ...                 i nomi delle ore
    obbligatorie  5                  quante prime ore hanno sempre lezione
    ore_buche  preferenza            le ore buche dei docenti: «preferenza» (anche se la riga manca) od «obbligo»
    entrata  preferenza              l'ora di ingresso dei docenti: «preferenza» (anche se la riga manca) od
                                     «obbligo»
    uscita  preferenza               l'ora di uscita dei docenti, allo stesso modo
    materia  NOME  TIPO              il tipo di aula che la materia chiede
    aula  NOME  TIPO
    peso  REGOLA  N                  quanto pesa una preferenza non rispettata (REGOLA: ore_buche, entrata o
                                     uscita; N da 1 a 5; se manca: 1)
    docente  NOME  INGRESSO [USCITA [LIBERO [VINCOLI]]]
                                     ingresso e uscita sono indici di ore (ingresso 0: dalla prima; senza uscita:
                                     fino alla fine); LIBERO e' il nome di un giorno, o «qualunque» (anche se manca);
                                     VINCOLI: «entrata», «uscita» o «entrata+uscita»: per questo docente quell'ora
                                     e' un obbligo anche se per la scuola e' una preferenza
    lezione  CLASSE  ORE  MATERIA  DOCENTE [CODOCENTE]
    blocca  CLASSE  GIORNO  ORA  MATERIA  DOCENTE [CODOCENTE]
                                     un'ora di quella lezione e' in quella cella (GIORNO e ORA sono nomi); la
                                     lezione ci deve essere (anche scritta dopo), e una cella ha al massimo una
                                     lezione bloccata; di una lezione se ne bloccano al massimo le sue ore
Una classe nasce la prima volta che compare in una lezione; la materia e i docenti di una lezione devono essere gia'
stati dichiarati; piu' righe con la stessa classe, la stessa materia e gli stessi docenti si sommano in una voce sola.
Per ogni materia usata in una lezione ci deve essere almeno un'aula del suo tipo.
"""

# quanto puo' essere grande una scuola: un caso che supera questi numeri viene rifiutato
MAX_GIORNI, MAX_ORE, MAX_CLASSI, MAX_DOCENTI, MAX_VOCI, MAX_NOME = 7, 10, 120, 250, 4000, 47
MAX_MATERIE, MAX_AULE = 60, 300
# le regole della giornata di un docente: ore di seguito in una classe, classi, ore buche, ore di lezione in tutto
ORE_DI_SEGUITO, MATERIE_AL_GIORNO, BUCHE_AL_GIORNO, ORE_PER_UNA_BUCA, LEZIONI_AL_GIORNO = 3, 4, 1, 4, 5
INGRESSO_MASSIMO = 2   # l'ingresso piu' tardo che un docente puo' avere: la terza ora (indice 2)
USCITA_IN_ANTICIPO = 2   # l'uscita piu' presto: dalla penultima ora (puo' non esserci nelle ultime due ore)
TETTO_BUCHE = 2   # quando le ore buche sono una preferenza: quante al massimo in un giorno, in ogni caso
PREFERENZA, OBBLIGO = 'preferenza', 'obbligo'   # i due modi in cui puo' valere una regola che la scuola puo' allentare
# le regole che una scuola puo' avere come preferenza: la voce della scuola che lo dice
ALLENTABILI = ('ore_buche', 'entrata', 'uscita')
PESO_MASSIMO = 5   # il peso di una preferenza va da 1 a tanto
# i vincoli di un docente: per lui l'ora di ingresso, o quella di uscita, e' un obbligo anche se per la scuola e' una
# preferenza (arriva da un'altra scuola, deve andare via). Si sommano.
ENTRATA_FISSA, USCITA_FISSA = 1, 2
BUCA = -1   # in una cella dell'orario: l'ora buca
QUALUNQUE = -2   # il giorno libero di un docente, quando non e' un giorno preciso: lo sceglie il programma


def celle(scuola):
    """Quante celle ha l'orario della scuola."""
    return len(scuola['giorni']) * len(scuola['ore']) * len(scuola['classi'])


def buche_consentite(scuola, ore_di_lezione):
    """Quante ore buche puo' avere un docente in un giorno in cui insegna `ore_di_lezione` ore (regola 6): ritorna
    (il minimo, il massimo). Con poche ore nessuna; da `ore_per_una_buca` in su fino al massimo consentito; chi fa il
    massimo delle ore deve avere la pausa, quindi minimo e massimo coincidono."""
    if ore_di_lezione < scuola['ore_per_una_buca']:
        return 0, 0
    massimo = scuola['buche_al_giorno']
    return (massimo if ore_di_lezione >= scuola['lezioni_al_giorno'] else 0), massimo


def giornate_fuori_regola(scuola, orario):
    """Le giornate di un docente che non rispettano la regola sulle ore buche (regola 6, buche_consentite): ritorna
    (l'elenco, quante giornate di lezione ci sono in tutto). Ogni elemento dell'elenco e' (docente, giorno, ore di
    lezione, ore buche). Quando le ore buche sono una preferenza, la lunghezza dell'elenco e' il «costo» dell'orario."""
    O, C = len(scuola['ore']), len(scuola['classi'])
    ore = {}   # (docente, giorno) -> le ore in cui insegna
    for cella, v in enumerate(orario):
        if v >= 0:
            for t in docenti_della_voce(scuola['voci'][v]):
                ore.setdefault((t, cella // C // O), set()).add(cella // C % O)
    fuori = []
    for (t, g), sue in sorted(ore.items()):
        buche = max(sue) - min(sue) + 1 - len(sue)
        poche, tante = buche_consentite(scuola, len(sue))
        if not poche <= buche <= tante:
            fuori.append((t, g, len(sue), buche))
    return fuori, len(ore)


def fissa(scuola, regola, t):
    """Per il docente t l'ora di ingresso (regola = 'entrata') o di uscita ('uscita') e' un obbligo: lo e' per tutta
    la scuola, oppure e' un vincolo suo."""
    return scuola[regola] == OBBLIGO or bool(scuola['docenti'][t][4] & (ENTRATA_FISSA if regola == 'entrata' else USCITA_FISSA))


def giornate_prima_dell_entrata(scuola, orario):
    """Le giornate in cui un docente ha lezione prima della sua ora di ingresso (regola 3), per i docenti per cui
    l'ingresso e' una preferenza: l'elenco di (docente, giorno, la prima ora in cui ha lezione). Ognuna costa il
    peso della preferenza."""
    O, C = len(scuola['ore']), len(scuola['classi'])
    prima = {}   # (docente, giorno) -> la prima ora in cui ha lezione, se e' prima del suo ingresso
    for cella, v in enumerate(orario):
        if v >= 0:
            for t in docenti_della_voce(scuola['voci'][v]):
                ora = cella // C % O
                if ora < scuola['docenti'][t][1] and not fissa(scuola, 'entrata', t):
                    prima[t, cella // C // O] = min(ora, prima.get((t, cella // C // O), ora))
    return [(t, g, ora) for (t, g), ora in sorted(prima.items())]


def giornate_dopo_l_uscita(scuola, orario):
    """Le giornate in cui un docente ha lezione dalla sua ora di uscita in poi (regola 3), per i docenti per cui
    l'uscita e' una preferenza: l'elenco di (docente, giorno, l'ultima ora in cui ha lezione)."""
    O, C = len(scuola['ore']), len(scuola['classi'])
    dopo = {}   # (docente, giorno) -> l'ultima ora in cui ha lezione, se e' dalla sua uscita in poi
    for cella, v in enumerate(orario):
        if v >= 0:
            for t in docenti_della_voce(scuola['voci'][v]):
                ora = cella // C % O
                if ora >= scuola['docenti'][t][2] and not fissa(scuola, 'uscita', t):
                    dopo[t, cella // C // O] = max(ora, dopo.get((t, cella // C // O), ora))
    return [(t, g, ora) for (t, g), ora in sorted(dopo.items())]


def ha_preferenze(scuola):
    """La scuola ha almeno una regola come preferenza: allora un orario ha un costo, e si cerca quello che costa meno."""
    return any(scuola[voce] == PREFERENZA for voce in ALLENTABILI)


def costo(scuola, orario):
    """Quanto costa un orario: le giornate di docente che non rispettano una preferenza, ognuna con il peso di
    quella preferenza (una giornata che ne viola due conta per tutte e due). Zero: le rispetta tutte."""
    pesi = scuola['pesi']
    return (pesi['ore_buche'] * len(giornate_fuori_regola(scuola, orario)[0]) if scuola['ore_buche'] == PREFERENZA else 0) + \
        pesi['entrata'] * len(giornate_prima_dell_entrata(scuola, orario)) + \
        pesi['uscita'] * len(giornate_dopo_l_uscita(scuola, orario))


def controlli_immediati(scuola):
    """I conti che si fanno a occhio, senza nessun risolutore: se uno non torna, un orario non puo' esistere. Ritorna
    l'elenco di quello che non torna, in parole (vuoto: a occhio puo' andare; se un orario c'e' davvero lo dice solo
    il metodo). Servono al sito per le scuole a caso (7 dicembre 2026, richiesta di Alb: prima chiedeva a HiGHS).
    Ogni conto e' una condizione necessaria: un orario giusto le rispetta tutte (regole 1, 3, 4, 6, 7 e 8).
    1. una classe: le sue ore stanno nella settimana, e bastano a riempire le prime ore di ogni giorno (regola 7);
    2. un docente: le sue ore stanno nei giorni in cui c'e' (tutti meno quello libero: regola 3), con al massimo
       `lezioni_al_giorno` ore al giorno (regola 6) e solo nelle ore in cui e' a scuola, quando ingresso e uscita
       sono un obbligo per lui;
    3. un docente in una classe: le sue ore li' stanno in quei giorni, al massimo `ore_di_seguito` al giorno (regola 4);
    4. un tipo di aula: le ore che lo chiedono stanno nelle sue aule, in tutte le ore della settimana (regola 8)."""
    G, O = len(scuola['giorni']), len(scuola['ore'])
    docenti, classi, voci = scuola['docenti'], scuola['classi'], scuola['voci']
    p = []
    # le ore di ogni classe, di ogni docente, di ogni docente in ogni classe, di ogni tipo di aula
    della_classe, del_docente, in_classe, del_tipo = [0] * len(classi), [0] * len(docenti), {}, {}
    for voce in voci:
        k, ore, tipo = voce[0], voce[3], scuola['materie'][voce[4]][1]
        della_classe[k] += ore
        del_tipo[tipo] = del_tipo.get(tipo, 0) + ore
        for t in docenti_della_voce(voce):
            del_docente[t] += ore
            in_classe[t, k] = in_classe.get((t, k), 0) + ore
    # 1. le classi
    for k, ore in enumerate(della_classe):
        if ore > G * O:
            p.append('%s ha %d ore, e la settimana ne ha %d' % (classi[k], ore, G * O))
        elif ore < G * scuola['obbligatorie']:
            p.append('%s ha %d ore: non bastano a riempire le prime %d ore di ogni giorno (%d)'
                     % (classi[k], ore, scuola['obbligatorie'], G * scuola['obbligatorie']))
    # 2. e 3. i docenti: i giorni in cui c'e' (ognuno ha un giorno libero, preciso o qualunque) e le ore in cui e' a
    # scuola ogni giorno (tutte, se ingresso e uscita sono per lui una preferenza: le puo' non rispettare)
    giorni = G - 1
    for t, (nome, ingresso, uscita, _, _) in enumerate(docenti):
        prima = ingresso if fissa(scuola, 'entrata', t) else 0
        fino = uscita if fissa(scuola, 'uscita', t) else O
        al_giorno = min(scuola['lezioni_al_giorno'], fino - prima)
        if del_docente[t] > giorni * al_giorno:
            p.append('%s ha %d ore, e ne puo\' fare al massimo %d (%d giorni, %d ore al giorno)'
                     % (nome, del_docente[t], giorni * al_giorno, giorni, al_giorno))
    for (t, k), ore in sorted(in_classe.items()):
        if ore > giorni * scuola['ore_di_seguito']:
            p.append('%s ha %d ore in %s, e in una classe ne puo\' fare al massimo %d (%d al giorno)'
                     % (docenti[t][0], ore, classi[k], giorni * scuola['ore_di_seguito'], scuola['ore_di_seguito']))
    # 4. le aule
    for tipo, ore in sorted(del_tipo.items()):
        aule = sum(1 for _, suo in scuola['aule'] if suo == tipo)
        if ore > aule * G * O:
            p.append('le lezioni in aule di tipo «%s» sono %d ore, e %d aule ne hanno %d'
                     % (tipo, ore, aule, aule * G * O))
    return p


def docenti_della_voce(voce):
    """I docenti di una voce: uno, o i due della coppia."""
    return [t for t in voce[1:3] if t >= 0]


def _posto(nomi, nome, massimo, aggiungi):
    """Il numero di un nome in un elenco, aggiungendolo in fondo se manca (-1: non c'e', l'elenco e' pieno, o il nome
    e' troppo lungo)."""
    if nome in nomi:
        return nomi.index(nome)
    if not aggiungi or len(nomi) == massimo or len(nome.encode()) > MAX_NOME:
        return -1
    nomi.append(nome)
    return len(nomi) - 1


def leggi(percorso):
    """Legge un caso da file e ritorna la scuola. ValueError, con il motivo, se il file non si legge o non e' scritto
    bene."""
    try:
        with open(percorso, encoding='utf-8') as f:
            testo = f.read()
    except OSError:
        raise ValueError('non riesco a leggere %s' % percorso)
    return leggi_testo(testo, percorso)


def leggi_testo(testo, nome='il caso'):
    """La scuola scritta in un testo (il contenuto di un file di un caso). ValueError, con il motivo, se non e'
    scritto bene; `nome` serve solo ai messaggi."""
    giorni, ore, classi, docenti, ingresso, obbligatorie = [], [], [], [], [], 0
    ore_buche = entrata = come_uscita = PREFERENZA
    uscita, libero, vincoli = [], [], []   # (l'uscita None: fino alla fine; il giorno libero ancora come e' scritto)
    pesi = {voce: 1 for voce in ALLENTABILI}
    materie, tipo_materia, aule, tipo_aula = [], [], [], []
    voci = {}   # (classe, docente, codocente, materia) -> ore
    da_bloccare = []   # le righe «blocca», come sono scritte (si guardano alla fine: la lezione puo' venire dopo)

    # PASSO 1: una riga alla volta. La prima parola dice che cosa c'e' nella riga.
    for numero, riga in enumerate(testo.split('\n'), 1):
        campi = [c for c in riga.replace('\r', '\t').split('\t') if c]   # i campi, saltando quelli vuoti
        if not campi or campi[0].startswith('#'):
            continue
        cosa, n = campi[0], len(campi)
        try:
            if cosa == 'giorni':
                ok = all(_posto(giorni, c, MAX_GIORNI, True) >= 0 for c in campi[1:])
            elif cosa == 'ore':
                ok = all(_posto(ore, c, MAX_ORE, True) >= 0 for c in campi[1:])
            elif cosa == 'obbligatorie' and n == 2:
                obbligatorie, ok = int(campi[1]), True
            elif cosa == 'ore_buche' and n == 2:
                ore_buche, ok = campi[1], campi[1] in (PREFERENZA, OBBLIGO)
            elif cosa == 'entrata' and n == 2:
                entrata, ok = campi[1], campi[1] in (PREFERENZA, OBBLIGO)
            elif cosa == 'uscita' and n == 2:
                come_uscita, ok = campi[1], campi[1] in (PREFERENZA, OBBLIGO)
            elif cosa in ('materia', 'aula') and n == 3:
                # una materia o un'aula, con il suo tipo (ridichiararla cambia il tipo)
                nomi, tipi, massimo = (materie, tipo_materia, MAX_MATERIE) if cosa == 'materia' else \
                                      (aule, tipo_aula, MAX_AULE)
                i = _posto(nomi, campi[1], massimo, True)
                ok = i >= 0 and len(campi[2].encode()) <= MAX_NOME
                if ok:
                    tipi[i:i + 1] = [campi[2]]
            elif cosa == 'peso' and n == 3:
                ok = campi[1] in pesi and 1 <= int(campi[2]) <= PESO_MASSIMO
                if ok:
                    pesi[campi[1]] = int(campi[2])
            elif cosa == 'docente' and n in (3, 4, 5, 6):
                # un docente nuovo, oppure uno gia' visto a cui si cambiano ingresso, uscita e giorno libero
                t = _posto(docenti, campi[1], MAX_DOCENTI, True)
                ok = t >= 0
                if ok:
                    ingresso[t:t + 1] = [int(campi[2])]
                    uscita[t:t + 1] = [int(campi[3]) if n > 3 else None]
                    libero[t:t + 1] = [campi[4] if n > 4 else 'qualunque']
                    suoi = campi[5].split('+') if n > 5 else []
                    ok = all(x in ('entrata', 'uscita') for x in suoi)
                    vincoli[t:t + 1] = [ENTRATA_FISSA * ('entrata' in suoi) + USCITA_FISSA * ('uscita' in suoi)]
            elif cosa == 'lezione' and n in (5, 6):
                # classe, ore, materia, docente e forse codocente: i due di una coppia devono essere diversi
                k = _posto(classi, campi[1], MAX_CLASSI, True)
                m = _posto(materie, campi[3], MAX_MATERIE, False)
                a = _posto(docenti, campi[4], MAX_DOCENTI, False)
                b = _posto(docenti, campi[5], MAX_DOCENTI, False) if n == 6 else -1
                quante = int(campi[2])
                ok = k >= 0 and m >= 0 and a >= 0 and (n == 5 or (b >= 0 and b != a)) and quante > 0
                if ok:
                    if 0 <= b < a:   # la coppia in ordine di numero: e' sempre la stessa voce
                        a, b = b, a
                    ok = (k, a, b, m) in voci or len(voci) < MAX_VOCI
                    if ok:
                        voci[(k, a, b, m)] = voci.get((k, a, b, m), 0) + quante   # righe uguali si sommano
            elif cosa == 'blocca' and n in (6, 7):
                da_bloccare.append((numero, campi[1:]))
                ok = True
            else:
                ok = False
        except ValueError:   # dove ci voleva un numero c'e' altro
            ok = False
        if not ok:
            raise ValueError('%s, riga %d: non la capisco, o supera i limiti di scuola.py' % (nome, numero))

    # PASSO 2: il caso deve essere intero, ogni ingresso deve essere un'ora della giornata, e per ogni materia che si
    # insegna ci deve essere almeno un'aula del suo tipo
    if not giorni or not ore or not classi or not voci:
        raise ValueError('%s: mancano giorni, ore o lezioni' % nome)
    for t, docente in enumerate(docenti):
        if not 0 <= ingresso[t] < len(ore):
            raise ValueError('%s: l\'ingresso di %s non è un\'ora della giornata' % (nome, docente))
        if ingresso[t] > INGRESSO_MASSIMO:
            raise ValueError('%s: %s entra alla %dª ora: un docente entra al più tardi alla %dª'
                             % (nome, docente, ingresso[t] + 1, INGRESSO_MASSIMO + 1))
        # l'uscita: dopo l'ingresso, e al piu' la fine della giornata
        if uscita[t] is None:
            uscita[t] = len(ore)
        if not ingresso[t] < uscita[t] <= len(ore):
            raise ValueError('%s: l\'uscita di %s deve venire dopo il suo ingresso' % (nome, docente))
        if uscita[t] < len(ore) - USCITA_IN_ANTICIPO:
            raise ValueError('%s: %s esce prima della penultima ora: un docente esce al più presto dalla penultima'
                             % (nome, docente))
        # il giorno libero: dal nome al numero
        if libero[t] not in giorni and libero[t] != 'qualunque':
            raise ValueError('%s: il giorno libero di %s («%s») non è un giorno' % (nome, docente, libero[t]))
        libero[t] = QUALUNQUE if libero[t] == 'qualunque' else giorni.index(libero[t])

    for m in sorted({m for (_, _, _, m) in voci}):
        if tipo_materia[m] not in tipo_aula:
            raise ValueError('%s: per %s serve un\'aula di tipo «%s», e non ce n\'è nessuna'
                             % (nome, materie[m], tipo_materia[m]))

    # PASSO 3: le voci in ordine di classe, docente, codocente, materia; e le lezioni bloccate, con il numero della
    # loro voce (la lezione ci deve essere, una cella ha al massimo una lezione bloccata, e di una voce non se ne
    # bloccano piu' delle sue ore)
    elenco = sorted(voci.items())
    numero_della = {chiave: v for v, (chiave, _) in enumerate(elenco)}
    bloccate, celle_bloccate = [], set()
    for numero, (classe, giorno, ora, materia, docente, *codocente) in da_bloccare:
        a = docenti.index(docente) if docente in docenti else -1
        b = docenti.index(codocente[0]) if codocente and codocente[0] in docenti else -1
        if 0 <= b < a:
            a, b = b, a
        chiave = (classi.index(classe) if classe in classi else -1, a, b,
                  materie.index(materia) if materia in materie else -1)
        if chiave not in numero_della or giorno not in giorni or ora not in ore or (codocente and b < 0):
            raise ValueError('%s, riga %d: la lezione bloccata non è una lezione della scuola, o il giorno o l\'ora '
                             'non ci sono' % (nome, numero))
        g, h = giorni.index(giorno), ore.index(ora)
        if (chiave[0], g, h) in celle_bloccate:
            raise ValueError('%s, riga %d: in %s, %s alle %s c\'è già un\'altra lezione bloccata'
                             % (nome, numero, classe, giorno, ora))
        celle_bloccate.add((chiave[0], g, h))
        bloccate.append([numero_della[chiave], g, h])
    for v, (_, quante) in enumerate(elenco):
        if sum(1 for b in bloccate if b[0] == v) > quante:
            raise ValueError('%s: di %s in %s sono bloccate più ore di quante ne ha' % (
                nome, materie[elenco[v][0][3]], classi[elenco[v][0][0]]))
    return {'giorni': giorni, 'ore': ore, 'classi': classi, 'obbligatorie': max(0, min(obbligatorie, len(ore))),
            'ore_di_seguito': ORE_DI_SEGUITO, 'materie_al_giorno': MATERIE_AL_GIORNO, 'buche_al_giorno': BUCHE_AL_GIORNO,
            'ore_per_una_buca': ORE_PER_UNA_BUCA, 'lezioni_al_giorno': LEZIONI_AL_GIORNO,
            'tetto_buche': TETTO_BUCHE, 'ore_buche': ore_buche, 'entrata': entrata,
            'uscita': come_uscita,
            'pesi': pesi,
            'docenti': [[docente, ingresso[t], uscita[t], libero[t], vincoli[t]] for t, docente in enumerate(docenti)],
            'materie': [list(x) for x in zip(materie, tipo_materia)], 'aule': [list(x) for x in zip(aule, tipo_aula)],
            'voci': [[k, a, b, quante, m] for (k, a, b, m), quante in elenco], 'bloccate': sorted(bloccate)}


def scrivi(scuola):
    """Il contrario di leggi_testo: il testo del caso di una scuola. Rileggendolo si ottiene la stessa scuola."""
    giorni, docenti = scuola['giorni'], scuola['docenti']
    righe = ['giorni\t' + '\t'.join(giorni), 'ore\t' + '\t'.join(scuola['ore']), 'obbligatorie\t%d' % scuola['obbligatorie'],
             'ore_buche\t%s' % scuola['ore_buche'], 'entrata\t%s' % scuola['entrata'], 'uscita\t%s' % scuola['uscita']]
    righe += ['materia\t%s\t%s' % tuple(m) for m in scuola['materie']]
    righe += ['aula\t%s\t%s' % tuple(a) for a in scuola['aule']]
    righe += ['peso\t%s\t%d' % (voce, scuola['pesi'][voce]) for voce in ALLENTABILI if scuola['pesi'][voce] != 1]
    for nome, ingresso, uscita, libero, suoi in docenti:
        giorno = 'qualunque' if libero == QUALUNQUE else giorni[libero]
        suoi = '+'.join(x for x, bit in (('entrata', ENTRATA_FISSA), ('uscita', USCITA_FISSA)) if suoi & bit)
        righe.append('docente\t%s\t%d\t%d\t%s' % (nome, ingresso, uscita, giorno) + ('\t' + suoi if suoi else ''))
    for k, a, b, ore, m in scuola['voci']:
        righe.append('\t'.join(['lezione', scuola['classi'][k], str(ore), scuola['materie'][m][0], docenti[a][0]]
                               + ([docenti[b][0]] if b >= 0 else [])))
    for v, g, h in scuola.get('bloccate', []):
        k, a, b, _, m = scuola['voci'][v]
        righe.append('\t'.join(['blocca', scuola['classi'][k], giorni[g], scuola['ore'][h], scuola['materie'][m][0],
                                 docenti[a][0]] + ([docenti[b][0]] if b >= 0 else [])))
    return '\n'.join(righe) + '\n'
