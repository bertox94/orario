"""Il metodo che fa l'orario: tutto il caso scritto come un sistema di conti con incognite 0/1, risolto da un risolutore
generico di programmi lineari interi (HiGHS, dentro scipy: e' compilato, il lavoro pesante lo fa lui).

Non riempie le celle una alla volta tornando indietro: guarda tutte le regole di tutta la settimana insieme. Da'
l'orario, oppure dimostra che non esiste.

LE INCOGNITE, tutte 0 o 1:
- x[v, g, h]      la voce v e' nell'ora h del giorno g (nella sua classe);
- b[k, g, h]      la classe k in quell'ora ha l'ora buca;
- c[t, k, g, h]   il docente t COMINCIA a insegnare nella classe k in quell'ora (nell'ora prima non c'era);
- f[t, g]         il giorno g e' il giorno libero del docente t (solo per chi non ne ha uno preciso).

LE REGOLE (le otto di scuola.py), ognuna come somme che devono stare tra due numeri:
1. le ore: la somma delle x di una voce nella settimana fa le sue ore; e ogni cella ha una cosa sola: la somma delle
   x delle voci della classe, piu' b, fa 1;
2. una classe per volta: la somma delle x delle voci di un docente, in un'ora, fa al massimo 1;
3. a scuola: le x di una voce prima dell'ingresso dei suoi docenti, dalla loro uscita in poi e nel loro giorno libero
   preciso non possono valere 1 (il loro massimo e' 0). Chi ha un giorno libero qualunque: la somma delle sue f nella
   settimana fa 1 (ne segna uno), e in ogni giorno (lezioni del giorno) + L * f del giorno e' al massimo L: nel
   giorno segnato come libero non puo' avere lezione (e' la riga delle ore di lezione della regola 6, con f in piu');
4. in una classe: la somma delle x del docente in quella classe quel giorno e' al massimo N; e sono di seguito:
   c >= (c'e' adesso) - (c'era prima), e in un giorno comincia al massimo una volta;
5. le classi: gli inizi del docente in un giorno, in tutte le classi, sono al massimo M (in ogni classe comincia al
   piu' una volta, quindi contare gli inizi e' contare le classi);
6. la giornata del docente. Le ore di lezione: la somma delle x delle sue voci in un giorno e' al massimo L. Le ore
   buche: nessuna se insegna meno di M ore, al massimo B da M in su, esattamente B (la pausa) se ne insegna L. Tre
   richieste:
   a. mai piu' di B: per ogni coppia di ore a < b con in mezzo piu' di B ore, se ha lezione in tutte e due in mezzo
      deve avere almeno (ore in mezzo - B) lezioni:
      (lezioni in mezzo) >= (ore in mezzo - B) * (lezione in a + lezione in b - 1);
   b. un buco solo con almeno M lezioni: per ogni coppia a < b con almeno un'ora in mezzo, se ha lezione in tutte e
      due e in mezzo nessuna, oltre a quelle due deve avere almeno M - 2 altre lezioni:
      (lezioni nelle altre ore) + (M - 1) * (lezioni in mezzo) >= (M - 2) * (lezione in a + lezione in b - 1);
   c. chi fa L ore ha la pausa: in L ore di seguito le lezioni sono al massimo L - 1.
   Non servono incognite in piu';
7. la giornata della classe: le b delle prime ore non possono valere 1; e dopo un'ora buca solo ore buche: b dell'ora
   dopo >= b di quest'ora;
9. le lezioni bloccate: la x di una lezione bloccata vale 1 (una riga con minimo e massimo 1);
8. le aule: in ogni ora le lezioni che chiedono un tipo di aula sono al massimo quante le aule di quel tipo. Quale
   aula tocca a ogni lezione non serve deciderlo nei conti: se le aule bastano, in ogni ora le si distribuisce dopo
   (_Conti.aule).

Con le ore buche come obbligo non c'e' niente da rendere massimo o minimo: si cerca solo una risposta che rispetti
tutto. Come preferenza (scuola.py), per ogni docente e giorno c'e' un'incognita in piu', «pagata»: vale 1 se quella
giornata non rispetta la regola, e si rende minima la loro somma.

I PASSAGGI (uno per funzione, nell'ordine in cui risolvi() li fa):
1. _Conti.__init__    si da' un posto a ogni incognita;
2. _Conti.regole      si scrive una riga per ogni regola;
3. _Conti.vietate     si segnano le incognite che devono valere 0 (regole 3 e 7);
4. _chiedi            si da' tutto al risolutore;
5. _Conti.orario      dalla sua risposta si legge l'orario;
6. _Conti.aule        a ogni lezione dell'orario si da' la sua aula.
risolvi() li fa due volte, se serve: prima senza le ore buche dei docenti (regola 6), poi con (il perche' e' scritto
li'). Quando le ore buche sono una preferenza c'e' anche qualcosa da rendere minimo: le giornate che non rispettano
la regola.

ATTENZIONE: l'ordine delle incognite e delle righe non cambia la risposta (trovato o impossibile), ma cambia quanto
il risolutore ci mette, anche di molto.
"""
import time

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import coo_matrix

from .scuola import (BUCA, OBBLIGO, PREFERENZA, QUALUNQUE, costo as costo_di, docenti_della_voce, fissa,
                     giornate_dopo_l_uscita, giornate_fuori_regola, giornate_prima_dell_entrata, ha_preferenze)

TROVATO, IMPOSSIBILE, LIMITE_DI_TEMPO = 'trovato', 'impossibile', 'limite di tempo'
NIENTE, TETTO = 'niente', 'tetto'   # altri due modi di scrivere le ore buche nei conti (oltre a OBBLIGO e PREFERENZA)


class _Conti:
    """Il caso scritto come conti: il posto di ogni incognita, le righe delle regole, le incognite vietate."""

    def __init__(self, scuola, buche=OBBLIGO, entrata=OBBLIGO, uscita=OBBLIGO, obbligati=()):
        """PASSO 1: un posto (un numero, da 0) per ogni incognita. Prima tutte le x, poi le b, le c e le f.
        `buche` dice come si scrivono le ore buche dei docenti (regola 6): OBBLIGO (la regola intera, tassativa),
        NIENTE (non si chiede niente: vedi risolvi), TETTO (solo «mai piu' di tetto_buche in un giorno») o PREFERENZA
        (il tetto, e la regola intera come preferenza: ogni giornata che non la rispetta costa 1).
        `entrata` dice come si scrive l'ora di ingresso dei docenti (regola 3): OBBLIGO (prima non c'e' lezione),
        NIENTE (non si chiede) o PREFERENZA (ogni giornata con una lezione prima dell'ingresso costa 1).
        `uscita`: lo stesso per l'ora di uscita.
        `obbligati`: i docenti per cui queste tre regole valgono comunque come OBBLIGO (vedi _buona_partenza)."""
        self.buche, self.entrata, self.uscita, self.obbligati = buche, entrata, uscita, frozenset(obbligati)
        self.pagate = []   # con PREFERENZA: il posto delle incognite «questa giornata non rispetta la regola»...
        self.pesi = []     # ...e quanto pesa ognuna (il peso della sua preferenza: scuola['pesi'])
        self.scuola = scuola
        self.G, self.O, self.C = len(scuola['giorni']), len(scuola['ore']), len(scuola['classi'])
        self.H = self.G * self.O                       # le ore della settimana
        self.voci = scuola['voci']
        self.V = len(self.voci)
        # le voci di ogni classe, e i docenti di ogni voce
        self.voci_della_classe = [[v for v in range(self.V) if self.voci[v][0] == k] for k in range(self.C)]
        self.docenti_di = [docenti_della_voce(voce) for voce in self.voci]
        # per ogni coppia (docente, classe) in cui il docente insegna: le sue voci li' (da solo e in coppia)
        self.in_classe = {}
        for v, voce in enumerate(self.voci):
            for t in self.docenti_di[v]:
                self.in_classe.setdefault((t, voce[0]), []).append(v)
        self.coppie = sorted(self.in_classe)
        # dove cominciano le c di ogni coppia (docente, classe), e quante incognite ci sono in tutto
        self.inizio_c = {coppia: (self.V + self.C + i) * self.H for i, coppia in enumerate(self.coppie)}
        self.T = len(scuola['docenti'])
        # il tipo di aula che ogni voce chiede (quello della sua materia), e le aule di ogni tipo
        self.tipo_della_voce = [scuola['materie'][voce[4]][1] for voce in self.voci]
        self.aule_del_tipo = {}
        for a, (_, tipo) in enumerate(scuola['aule']):
            self.aule_del_tipo.setdefault(tipo, []).append(a)
        self.incognite = (self.V + self.C + len(self.coppie)) * self.H
        # i docenti con un giorno libero qualunque, e dove cominciano le loro f (in fondo a tutte le altre)
        self.con_un_libero = [t for t in range(self.T) if scuola['docenti'][t][3] == QUALUNQUE]
        self.inizio_f = {t: self.incognite + i * self.G for i, t in enumerate(self.con_un_libero)}
        self.incognite += len(self.con_un_libero) * self.G

    def modo(self, regola, t):
        """Come vale per il docente t una delle tre regole che si possono allentare ('buche', 'entrata', 'uscita'):
        un obbligo se lui e' tra gli obbligati, o se quell'ora e' un vincolo suo (scuola.fissa)."""
        if t in self.obbligati or (regola != 'buche' and fissa(self.scuola, regola, t)):
            return OBBLIGO
        return getattr(self, regola)

    # il posto di un'incognita
    def x(self, v, g, h): return v * self.H + g * self.O + h                  # la voce v in quell'ora
    def b(self, k, g, h): return (self.V + k) * self.H + g * self.O + h       # l'ora buca della classe k
    def c(self, coppia, g, h): return self.inizio_c[coppia] + g * self.O + h  # il docente comincia nella classe
    def f(self, t, g): return self.inizio_f[t] + g                            # il giorno libero del docente

    def regole(self):
        """PASSO 2: le regole. Ogni regola e' una riga: una somma di incognite (ognuna con il suo coefficiente) che
        deve stare tra un minimo e un massimo. Ritorna (la tabella dei coefficienti, i minimi, i massimi)."""
        G, O, C, x, b, c = self.G, self.O, self.C, self.x, self.b, self.c
        righe, colonne, valori, minimi, massimi = [], [], [], [], []

        def regola(termini, minimo, massimo):
            # una riga in piu': i suoi termini sono (incognita, coefficiente)
            for incognita, coefficiente in termini:
                righe.append(len(minimi)), colonne.append(incognita), valori.append(coefficiente)
            minimi.append(minimo), massimi.append(massimo)

        T = self.T
        voci_del_docente = [[v for v in range(self.V) if t in self.docenti_di[v]] for t in range(T)]
        # ora per ora
        for g in range(G):
            for h in range(O):
                for k in range(C):
                    # ogni cella ha una cosa sola: una voce della classe, oppure l'ora buca
                    regola([(x(v, g, h), 1) for v in self.voci_della_classe[k]] + [(b(k, g, h), 1)], 1, 1)
                    # regola 7: se quest'ora e' buca lo e' anche la prossima
                    if h + 1 < O:
                        regola([(b(k, g, h + 1), 1), (b(k, g, h), -1)], 0, 1)
                for t in range(T):
                    # regola 2: il docente e' in una classe per volta
                    regola([(x(v, g, h), 1) for v in voci_del_docente[t]], 0, 1)
        # regola 1: ogni voce fa le sue ore nella settimana
        for v in range(self.V):
            regola([(x(v, g, h), 1) for g in range(G) for h in range(O)], self.voci[v][3], self.voci[v][3])
        # la giornata di un docente in una classe
        for coppia in self.coppie:
            sue = self.in_classe[coppia]
            for g in range(G):
                # regola 4: al massimo tante ore al giorno
                regola([(x(v, g, h), 1) for v in sue for h in range(O)], 0, self.scuola['ore_di_seguito'])
                # regola 4, di seguito: comincia al massimo una volta al giorno...
                regola([(c(coppia, g, h), 1) for h in range(O)], 0, 1)
                # ...e «comincia» vuol dire: c'e' adesso e non c'era nell'ora prima (c >= adesso - prima)
                for h in range(O):
                    regola([(c(coppia, g, h), 1)] + [(x(v, g, h), -1) for v in sue]
                           + ([(x(v, g, h - 1), 1) for v in sue] if h else []), 0, 1)
        # regola 5: in un giorno il docente insegna al massimo `massime` materie diverse. Per ogni sua materia e
        # giorno un'incognita z, «quel giorno la insegna»: vale almeno quanto ogni sua lezione di quella materia; e
        # la somma delle z del giorno non supera il massimo. (Solo per chi ha piu' materie del massimo.)
        massime = self.scuola['materie_al_giorno']
        for t in range(T):
            voci_di = {}   # la materia -> le sue voci di quella materia
            for v in voci_del_docente[t]:
                voci_di.setdefault(self.voci[v][4], []).append(v)
            if len(voci_di) <= massime:
                continue
            for g in range(G):
                insegna = []
                for _, sue in sorted(voci_di.items()):
                    z = self.incognite
                    self.incognite += 1
                    insegna.append((z, 1))
                    for h in range(O):
                        regola([(x(v, g, h), 1) for v in sue] + [(z, -1)], -1, 0)
                regola(insegna, 0, massime)
        # regola 3, l'ora di ingresso come preferenza: un'incognita «pagata» per docente e giorno, che vale almeno
        # quanto ogni sua lezione prima dell'ingresso (in un'ora ne ha al massimo una: regola 2)
        for t in range(T):
            for g in range(G if self.modo('entrata', t) == PREFERENZA and self.scuola['docenti'][t][1] > 0 else 0):
                presto = [[(x(v, g, h), 1) for v in voci_del_docente[t]] for h in range(min(self.scuola['docenti'][t][1], O))]
                if any(presto):
                    for termini in presto:
                        regola(termini + [(self.incognite, -1)], -1, 0)
                    self.pagate.append(self.incognite)
                    self.pesi.append(self.scuola['pesi']['entrata'])
                    self.incognite += 1
        # regola 3, l'ora di uscita come preferenza: allo stesso modo, per le lezioni dall'uscita in poi
        for t in range(T):
            for g in range(G if self.modo('uscita', t) == PREFERENZA and self.scuola['docenti'][t][2] < O else 0):
                tardi = [[(x(v, g, h), 1) for v in voci_del_docente[t]] for h in range(self.scuola['docenti'][t][2], O)]
                if any(tardi):
                    for termini in tardi:
                        regola(termini + [(self.incognite, -1)], -1, 0)
                    self.pagate.append(self.incognite)
                    self.pesi.append(self.scuola['pesi']['uscita'])
                    self.incognite += 1
        # regola 6, le ore di lezione di un docente in un giorno, in tutte le classi: al massimo `lezioni`. E regola 3,
        # il giorno libero qualunque, nella stessa riga: se f dice che il giorno e' libero, le lezioni sono zero
        # (lezioni del giorno + lezioni * f <= lezioni), e di giorni liberi il docente ne segna uno solo.
        # (Una riga per giorno invece di una per ora: sono meno righe, e il risolutore non va peggio.)
        lezioni = min(self.scuola['lezioni_al_giorno'], O)
        for t in range(T):
            libero = t in self.inizio_f
            if lezioni < O or libero:   # (con giornate corte e senza giorno da scegliere non c'e' niente da chiedere)
                for g in range(G):
                    regola([(x(v, g, h), 1) for v in voci_del_docente[t] for h in range(O)]
                           + ([(self.f(t, g), lezioni)] if libero else []), 0, lezioni)
            if libero:
                regola([(self.f(t, g), 1) for g in range(G)], 1, 1)
        # regola 6: le ore buche di un docente in un giorno. `lezione[h]` sono i termini della somma «ha lezione
        # nell'ora h». Le tre richieste della regola (a, b, c: vedi in cima) e, quando la regola e' una preferenza,
        # il tetto. Con PREFERENZA ogni docente e giorno ha un'incognita «pagata»: se vale 1 le righe a, b e c di quel
        # giorno non chiedono piu' niente (il termine in piu' le rende sempre vere), e si paga 1.
        buche, massime = self.scuola['buche_al_giorno'], self.scuola['lezioni_al_giorno']
        minime, tetto = self.scuola['ore_per_una_buca'], self.scuola['tetto_buche']
        for t in range(T):
            come = self.modo('buche', t)   # (come vale la regola per questo docente)
            for g in range(G if come != NIENTE else 0):
                lezione = [[(x(v, g, h), 1) for v in voci_del_docente[t]] for h in range(O)]
                if not any(lezione):
                    continue
                pagata = None
                if come == PREFERENZA:
                    pagata = self.incognite
                    self.incognite += 1
                    self.pagate.append(pagata)
                    self.pesi.append(self.scuola['pesi']['ore_buche'])
                for a in range(O):
                    for b in range(a + 2, O):
                        estremi = lezione[a] + lezione[b]
                        in_mezzo = [termine for h in range(a + 1, b) for termine in lezione[h]]
                        fuori = [termine for h in range(O) if h < a or h > b for termine in lezione[h]]
                        # il tetto (tassativo): tra a e b ne puo' saltare al massimo `tetto`
                        if come in (TETTO, PREFERENZA) and b - a - 1 > tetto:
                            oltre = b - a - 1 - tetto
                            regola(in_mezzo + [(i, -oltre * k) for i, k in estremi], -oltre, O)
                        if come == TETTO:
                            continue
                        paga = lambda quanto: [(pagata, quanto)] if pagata is not None else []
                        # a. mai piu' di `buche` ore buche: tra a e b ne puo' saltare solo `buche`
                        troppe = b - a - 1 - buche
                        if troppe > 0:
                            regola(in_mezzo + [(i, -troppe * k) for i, k in estremi] + paga(troppe), -troppe, 2 * O)
                        # b. un buco tra a e b solo se quel giorno le lezioni sono almeno `minime`: oltre a quelle
                        #    due deve averne almeno `minime - 2` altre
                        altre = minime - 2
                        if altre > 0:
                            regola(fuori + [(i, (altre + 1) * k) for i, k in in_mezzo]
                                   + [(i, -altre * k) for i, k in estremi] + paga(altre), -altre, O * (altre + 2))
                # c. chi fa il massimo delle ore deve avere la pausa: mai `massime` ore tutte di seguito
                if buche and come != TETTO:
                    for a in range(O - massime + 1):
                        regola([termine for h in range(a, a + massime) for termine in lezione[h]]
                               + ([(pagata, -1)] if pagata is not None else []), -1, massime - 1)
        # regola 8: in ogni ora, per ogni tipo di aula, le lezioni che lo chiedono non sono piu' delle aule
        for tipo, quante in sorted(self.aule_del_tipo.items()):
            sue = [v for v in range(self.V) if self.tipo_della_voce[v] == tipo]
            if len({self.voci[v][0] for v in sue}) > len(quante):   # (se le classi che lo usano sono poche, bastano)
                for g in range(G):
                    for h in range(O):
                        regola([(x(v, g, h), 1) for v in sue], 0, len(quante))
        # regola 9: ogni lezione bloccata e' nella sua cella (se li' i suoi docenti non possono esserci, la x ha
        # massimo 0, e il caso risulta impossibile)
        for v, g, h in self.scuola.get('bloccate', []):
            regola([(x(v, g, h), 1)], 1, 1)
        tabella = coo_matrix((valori, (righe, colonne)), shape=(len(minimi), self.incognite)).tocsr()
        return tabella, minimi, massimi

    def vietate(self):
        """PASSO 3: il massimo di ogni incognita. Di solito 1; 0 dove una regola dice «qui no»."""
        massimo = np.ones(self.incognite)
        # regola 3: nessuna voce prima dell'ingresso dei suoi docenti, ne' dalla loro uscita in poi (per una
        # coppia: di chi entra dopo, e di chi esce prima), ne' nel giorno libero di uno di loro
        for v in range(self.V):
            suoi = [self.scuola['docenti'][t] for t in self.docenti_di[v]]
            # (l'ingresso e l'uscita contano solo per i docenti per cui sono un obbligo: per gli altri prima e dopo
            # si puo', e come preferenza costa: vedi regole)
            ingresso = max([self.scuola['docenti'][t][1] for t in self.docenti_di[v] if self.modo('entrata', t) == OBBLIGO],
                           default=0)
            uscita = min([self.scuola['docenti'][t][2] for t in self.docenti_di[v] if self.modo('uscita', t) == OBBLIGO],
                         default=self.O)
            for g in range(self.G):
                libero = any(d[3] == g for d in suoi)
                for h in range(self.O):
                    if h < ingresso or h >= uscita or libero:
                        massimo[self.x(v, g, h)] = 0
        # regola 7: niente ora buca nelle prime ore
        for k in range(self.C):
            for g in range(self.G):
                for h in range(min(self.scuola['obbligatorie'], self.O)):
                    massimo[self.b(k, g, h)] = 0
        return massimo

    def orario(self, risposta):
        """PASSO 5: dalla risposta del risolutore all'orario: in ogni cella la voce la cui x vale 1, o l'ora buca."""
        risposta = np.round(risposta)   # (il risolutore puo' dare 0,9999999 al posto di 1)
        orario = []
        for g in range(self.G):
            for h in range(self.O):
                for k in range(self.C):
                    messa = [v for v in self.voci_della_classe[k] if risposta[self.x(v, g, h)] == 1]
                    orario.append(messa[0] if messa else BUCA)
        return orario

    def aule(self, orario):
        """PASSO 6: l'aula di ogni lezione dell'orario (una per cella; -1 per l'ora buca). In ogni ora le aule di ogni
        tipo bastano (regola 8): qui si decide solo quale tocca a chi, cercando di non far girare le classi. In
        ordine: l'aula dove la classe era l'ora prima; la «sua» aula (quella con il numero della classe, tra le aule
        di quel tipo); la prima libera."""
        aule = [BUCA] * len(orario)
        for ora in range(self.H):
            libere = {tipo: list(sue) for tipo, sue in self.aule_del_tipo.items()}
            da_fare = []   # le lezioni di quest'ora che non restano dov'erano: (cella, classe, tipo)
            for k in range(self.C):
                cella = ora * self.C + k
                if orario[cella] == BUCA:
                    continue
                tipo = self.tipo_della_voce[orario[cella]]
                prima = aule[cella - self.C] if ora % self.O else BUCA   # l'aula dell'ora prima, nello stesso giorno
                if prima in libere[tipo]:
                    aule[cella] = prima
                    libere[tipo].remove(prima)
                else:
                    da_fare.append((cella, k, tipo))
            for passata in (1, 2):   # prima chi trova libera la sua aula, poi gli altri
                for cella, k, tipo in da_fare:
                    sua = self.aule_del_tipo[tipo][k % len(self.aule_del_tipo[tipo])]
                    if aule[cella] == BUCA and (passata == 2 or sua in libere[tipo]):
                        aule[cella] = sua if sua in libere[tipo] else libere[tipo][0]
                        libere[tipo].remove(aule[cella])
        return aule


def _chiedi(conti, tempo):
    """PASSO 4: i conti al risolutore. Tutte le incognite intere, tra 0 e il loro massimo. Da rendere minimo c'e' solo,
    con le ore buche come preferenza, il numero delle giornate «pagate»; altrimenti niente (tutti zeri).
    Ritorna (esito, orario, ottimo): `ottimo` dice se il risolutore ha finito (con una preferenza: ha dimostrato che
    meno di cosi' non si paga)."""
    tabella, minimi, massimi = conti.regole()   # passo 2
    massimo = conti.vietate()                   # passo 3
    n = conti.incognite
    costo = np.zeros(n)
    costo[conti.pagate] = conti.pesi
    r = milp(costo, constraints=LinearConstraint(tabella, minimi, massimi), integrality=np.ones(n),
             bounds=Bounds(np.zeros(n), massimo), options={'time_limit': max(tempo, 1)})
    if r.status == 2:                  # nessuna risposta rispetta tutte le regole: e' dimostrato
        return IMPOSSIBILE, None, False
    if r.x is None:                    # non ha trovato niente in tempo
        return LIMITE_DI_TEMPO, None, False
    if r.status != 0 and not conti.pagate:
        return LIMITE_DI_TEMPO, None, False
    return TROVATO, conti.orario(r.x), r.status == 0  # passo 5 (con una preferenza: anche il migliore trovato finora)


def _modi(scuola, come):
    """Come scrivere nei conti le regole che una scuola puo' avere come preferenza (ore buche, ora di ingresso, ora di
    uscita): ritorna i modi, in quest'ordine. `come`:
    - 'fisse': solo quello che e' tassativo. Una regola che e' una preferenza non si chiede (delle ore buche resta
      il tetto);
    - 'tutte': tutte come obbligo, anche le preferenze;
    - 'costo': gli obblighi come obbligo, le preferenze come preferenza, con il loro costo."""
    buche, *altre = (scuola[voce] == PREFERENZA for voce in ('ore_buche', 'entrata', 'uscita'))
    if come == 'fisse':
        return ((TETTO if buche else OBBLIGO),) + tuple(NIENTE if preferenza else OBBLIGO for preferenza in altre)
    if come == 'tutte':
        return OBBLIGO, OBBLIGO, OBBLIGO
    return tuple(PREFERENZA if preferenza else OBBLIGO for preferenza in [buche] + altre)


def _giornate_fuori(scuola, orario):
    """Per ogni docente, quante sue giornate sono fuori da una preferenza in questo orario."""
    quante = [0] * len(scuola['docenti'])
    for voce, conta in (('ore_buche', lambda: giornate_fuori_regola(scuola, orario)[0]),
                        ('entrata', lambda: giornate_prima_dell_entrata(scuola, orario)),
                        ('uscita', lambda: giornate_dopo_l_uscita(scuola, orario))):
        if scuola[voce] == PREFERENZA:
            for giornata in conta():
                quante[giornata[0]] += 1
    return quante


def _buona_partenza(scuola, orario, fine, intanto, per_domanda=4):
    """Da un orario che rispetta le regole tassative a uno che rispetta anche le preferenze di piu' docenti possibile,
    a forza di domande si'/no (e' quello in cui questo risolutore e' veloce; a rendere minimo un costo e' lento).

    La domanda: «esiste un orario in cui per questi docenti le preferenze (ore buche, ingresso, uscita) sono
    obblighi?». Si tiene un insieme di docenti «obbligati», all'inizio vuoto, e si prova ad aggiungerne un gruppo: se
    l'orario esiste il gruppo entra (e quell'orario e' il migliore finora), se no il gruppo si divide a meta' e si
    riprova con le due meta'. Il primo gruppo sono tutti i docenti: se va bene l'orario rispetta tutto. Funziona
    perche' togliere un obbligo non rende mai impossibile un orario: quello che e' entrato resta buono. Non da' per
    forza l'insieme piu' grande (dipende dall'ordine): per questo prima vengono i docenti che nell'orario di adesso
    hanno meno giornate fuori. Una domanda senza risposta in `per_domanda` secondi vale un no.
    Ritorna (l'orario migliore, se rispetta tutte le preferenze). `intanto(orario)` a ogni orario migliore."""
    fuori = _giornate_fuori(scuola, orario)
    obbligati, coda = set(), [sorted(range(len(scuola['docenti'])), key=lambda t: fuori[t])]
    while coda and time.time() < fine:
        gruppo = coda.pop(0)
        conti = _Conti(scuola, *_modi(scuola, 'fisse'), obbligati=obbligati | set(gruppo))
        _, nuovo, _ = _chiedi(conti, min(per_domanda, fine - time.time()))
        if nuovo:
            obbligati |= set(gruppo)
            if costo_di(scuola, nuovo) < costo_di(scuola, orario):
                orario = nuovo
                if intanto and coda:   # (l'ultimo lo da' chi ha chiamato)
                    intanto(orario)
        elif len(gruppo) > 1:
            coda[:0] = [gruppo[:len(gruppo) // 2], gruppo[len(gruppo) // 2:]]
    return orario, len(obbligati) == len(scuola['docenti'])


def risolvi(scuola, tempo=300, intanto=None, migliora=True):
    """Cerca un orario per la scuola (scuola.py), in al massimo `tempo` secondi. Ritorna (esito, orario, aule,
    secondi, ottimo): l'esito e' TROVATO, IMPOSSIBILE (dimostrato: un orario non esiste) o LIMITE_DI_TEMPO; l'orario,
    se c'e', ha una voce per cella (-1: ora buca) e `aule` l'aula di ogni cella (-1: ora buca); `ottimo` dice, quando
    la scuola ha delle preferenze, che e' dimostrato che non si puo' fare meglio. `intanto`, se c'e', e' chiamata
    con (orario, aule) a ogni orario migliore trovato strada facendo.

    Senza preferenze (tutte le regole sono obblighi).
    A. prima senza la regola sulle ore buche, che e' quella che pesa di piu'. Se gia' cosi' un orario non esiste, non
       esiste nemmeno con una regola in piu': e' gia' la risposta. Se l'orario trovato la rispetta per caso, e' gia'
       la risposta.
    B. altrimenti da capo, con tutte le regole.

    Con delle preferenze (le ore buche, l'ora di ingresso, l'ora di uscita).
    A. prima un orario qualunque che rispetti le regole tassative: arriva presto, e dice subito se il caso e'
       impossibile. Se rispetta anche le preferenze e' gia' il migliore.
    B. poi, a domande si'/no, un orario che rispetti le preferenze di piu' docenti possibile (_buona_partenza). La
       prima domanda e' «tutte le preferenze come obbligo»: se va bene l'orario non paga niente ed e' il migliore.
    C. solo se `migliora` (cioe' se non c'e' un altro metodo che lo fa meglio: insieme.py): nel tempo che resta,
       l'orario che costa meno. Questo risolutore a rendere minimo il costo e' lento: quando CP-SAT c'e', riparte
       lui dagli orari trovati qui e li migliora, e qui ci si ferma dopo B."""
    partenza = time.time()
    resta = lambda: tempo - (time.time() - partenza)
    conti = _Conti(scuola)   # (per le aule dell'orario trovato: non dipendono da come si scrivono le regole)
    if not ha_preferenze(scuola):
        esito, orario, _ = _chiedi(_Conti(scuola, NIENTE), tempo)                           # A
        if orario and giornate_fuori_regola(scuola, orario)[0]:
            esito, orario, _ = _chiedi(_Conti(scuola, OBBLIGO), resta())                    # B
        return esito, orario, conti.aule(orario) if orario else None, time.time() - partenza, bool(orario)
    esito, orario, _ = _chiedi(_Conti(scuola, *_modi(scuola, 'fisse')), tempo)              # A
    ottimo = False
    if orario:
        ottimo = costo_di(scuola, orario) == 0
        if not ottimo:
            passa = (lambda o: intanto(o, conti.aule(o))) if intanto else None
            if passa:
                passa(orario)
            # (per ogni domanda un trentesimo del tempo, e almeno 4 secondi: su una macchina lenta, con piu' tempo a
            # disposizione, una domanda che avrebbe risposta si' non deve passare per un no)
            orario, ottimo = _buona_partenza(scuola, orario, partenza + tempo, passa, max(4, tempo / 30))   # B
            if not ottimo and migliora and resta() > 1:
                if passa:
                    passa(orario)
                _, meglio, finito = _chiedi(_Conti(scuola, *_modi(scuola, 'costo')), resta())   # C
                if meglio and costo_di(scuola, meglio) <= costo_di(scuola, orario):
                    orario = meglio
                ottimo = finito and meglio is not None
    aule = conti.aule(orario) if orario else None                                           # passo 6
    return esito, orario, aule, time.time() - partenza, bool(orario) and ottimo


def accetta(scuola, orario):
    """Per i test delle regole (prove/regole.py): questi conti accettano questo orario? Si fissano le x e le b ai
    valori dell'orario e si chiede al risolutore se il resto si puo' completare. Ritorna (accettato, costo): con le
    ore buche come preferenza si guardano le regole tassative, e il costo e' quello che i conti danno all'orario
    (None se non e' accettato, o se le ore buche sono un obbligo)."""
    preferenza = ha_preferenze(scuola)
    conti = _Conti(scuola, *_modi(scuola, 'costo'))
    tabella, minimi, massimi = conti.regole()
    massimo = conti.vietate()
    fisso = np.zeros(conti.incognite)
    for cella, v in enumerate(orario):
        g, h, k = cella // conti.C // conti.O, cella // conti.C % conti.O, cella % conti.C
        if v != BUCA and v not in conti.voci_della_classe[k]:
            return False, None                      # una lezione che non e' di quella classe: non ha nemmeno un posto
        fisso[conti.b(k, g, h) if v == BUCA else conti.x(v, g, h)] = 1
    scelte = (conti.V + conti.C) * conti.H          # le x e le b sono le prime incognite
    if np.any(fisso[:scelte] > massimo[:scelte]):
        return False, None                          # una x o una b vietata (regola 3, o regola 7)
    minimo = np.zeros(conti.incognite)
    minimo[:scelte] = massimo[:scelte] = fisso[:scelte]
    costo = np.zeros(conti.incognite)
    costo[conti.pagate] = conti.pesi
    r = milp(costo, constraints=LinearConstraint(tabella, minimi, massimi), integrality=np.ones(conti.incognite),
             bounds=Bounds(minimo, massimo), options={'time_limit': 60})
    if r.status != 0:
        return False, None
    return True, int(round(r.fun)) if preferenza else None


def possibile(scuola, tempo=15):
    """Un orario per questa scuola esiste? Si guardano solo le regole tassative (le ore buche come preferenza: il
    tetto). Ritorna True (c'e': ne ha trovato uno), False (dimostrato: non esiste) o None (non si sa: tempo finito).
    Serve al sito, per non creare scuole a caso senza orario; di solito risponde in un secondo."""
    esito, _, _ = _chiedi(_Conti(scuola, *_modi(scuola, 'fisse')), tempo)
    return {TROVATO: True, IMPOSSIBILE: False}.get(esito)
