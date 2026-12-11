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
from itertools import chain

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import coo_matrix

from .scuola import (BUCA, OBBLIGO, PREFERENZA, QUALUNQUE, costo as costo_di, docenti_della_voce, fissa,
                     giornate_dopo_l_uscita, giornate_fuori_regola, giornate_prima_dell_entrata, ha_preferenze)

TROVATO, IMPOSSIBILE, LIMITE_DI_TEMPO = 'trovato', 'impossibile', 'limite di tempo'
# le richieste della scuola che spiega() puo' togliere: quelle che si cambiano nei dati (vedi _Conti.rinuncia). Le
# altre regole (al massimo tante ore al giorno, tante materie, di seguito in una classe...) restano sempre
SI_CAMBIANO = ('ore', 'entrata', 'uscita', 'libero', 'obbligatorie', 'aule', 'bloccata', 'buche')
NIENTE, TETTO = 'niente', 'tetto'   # altri due modi di scrivere le ore buche nei conti (oltre a OBBLIGO e PREFERENZA)


class _Conti:
    """Il caso scritto come conti: il posto di ogni incognita, le righe delle regole, le incognite vietate."""

    def __init__(self, scuola, buche=OBBLIGO, entrata=OBBLIGO, uscita=OBBLIGO, obbligati=(), spiega=False):
        """PASSO 1: un posto (un numero, da 0) per ogni incognita. Prima tutte le x, poi le b, le c e le f.
        `buche` dice come si scrivono le ore buche dei docenti (regola 6): OBBLIGO (la regola intera, tassativa),
        NIENTE (non si chiede niente: vedi risolvi), TETTO (solo «mai piu' di tetto_buche in un giorno») o PREFERENZA
        (il tetto, e la regola intera come preferenza: ogni giornata che non la rispetta costa 1).
        `entrata` dice come si scrive l'ora di ingresso dei docenti (regola 3): OBBLIGO (prima non c'e' lezione),
        NIENTE (non si chiede) o PREFERENZA (ogni giornata con una lezione prima dell'ingresso costa 1).
        `uscita`: lo stesso per l'ora di uscita.
        `obbligati`: i docenti per cui queste tre regole valgono comunque come OBBLIGO (vedi _buona_partenza).
        `spiega`: per spiega(). Le richieste della scuola che si cambiano nei dati (SI_CAMBIANO: le ore di ogni
        lezione, l'entrata di ogni docente...) si possono non rispettare: ognuna ha un'incognita «rinuncia» che, se
        vale 1, la toglie. Senza `spiega` i conti sono esattamente quelli di sempre."""
        self.buche, self.entrata, self.uscita, self.obbligati = buche, entrata, uscita, frozenset(obbligati)
        self.spiega = spiega
        self.rinunce = {}  # con `spiega`: la richiesta (un gruppo di righe, vedi rinuncia) -> il posto della sua incognita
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
        # le voci di ogni docente (da solo e in coppia)
        self.voci_del_docente = [[v for v in range(self.V) if t in self.docenti_di[v]] for t in range(self.T)]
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
        deve stare tra un minimo e un massimo. Ritorna (la tabella dei coefficienti, i minimi, i massimi).
        Le righe si scrivono una regola dopo l'altra, sempre in quest'ordine (cambiarlo non cambia la risposta, ma
        cambia quanto ci mette il risolutore: vedi in cima)."""
        # tutti i termini di tutte le righe uno dopo l'altro, e quanti ne ha ogni riga: la tabella si fa alla fine, in
        # una volta sola (tenere tre elenchi, un elemento per termine, era la parte lenta: decine di migliaia di righe)
        self._termini, self._lunghezze, self._minimi, self._massimi = [], [], [], []
        self._celle_e_docenti()      # regole 1 (una cosa per cella), 2 e 7 (dopo la buca)
        self._ore_delle_voci()       # regola 1
        self._in_una_classe()        # regola 4
        self._materie()              # regola 5
        self._entrata_e_uscita()     # regola 3, come preferenza
        self._lezioni_al_giorno()    # regola 6 (le ore di lezione) e regola 3 (il giorno libero qualunque)
        self._ore_buche()            # regola 6 (le ore buche)
        self._aule_bastano()         # regola 8
        self._bloccate()             # regola 9
        if self.spiega:
            # con `spiega`, le incognite vietate (vedi vietate) non hanno massimo 0: ognuna ha una riga «vale al
            # massimo quanto la rinuncia» per ogni richiesta che la vieta
            for incognita, richiesta in self._divieti():
                self._riga([(incognita, 1)], 0, 0, richiesta)
        # la tabella: i termini, appiattiti in (incognita, coefficiente, incognita, coefficiente...), e per ogni termine
        # il numero della sua riga. Gli indici gia' interi a 32 bit: scipy non deve scorrerli per scegliere il tipo
        righe = len(self._minimi)
        coppie = np.fromiter(chain.from_iterable(self._termini), dtype=np.float64, count=2 * len(self._termini))
        di_riga = np.repeat(np.arange(righe, dtype=np.int32), self._lunghezze)
        tabella = coo_matrix((coppie[1::2], (di_riga, coppie[0::2].astype(np.int32))),
                             shape=(righe, self.incognite)).tocsr()
        return tabella, self._minimi, self._massimi

    def _riga(self, termini, minimo, massimo, richiesta=None):
        """Una riga in piu': i suoi termini sono (incognita, coefficiente), e la somma deve stare tra minimo e massimo.
        `richiesta`: la richiesta della scuola di cui la riga fa parte (vedi rinuncia), se c'e'.
        Con `spiega`, una riga che fa parte di una richiesta che si puo' cambiare diventa due (quella del minimo e
        quella del massimo), ognuna con la rinuncia: se la rinuncia vale 1 la riga non chiede piu' niente (il termine
        in piu' copre tutta la distanza che la somma puo' avere dal suo minimo o dal suo massimo: le incognite valgono
        0 o 1)."""
        if self.spiega and richiesta is not None and richiesta[0] in SI_CAMBIANO:
            r = self.rinuncia(richiesta)
            piu = sum(k for _, k in termini if k > 0)   # il massimo che la somma puo' fare
            meno = sum(k for _, k in termini if k < 0)  # e il minimo
            if minimo > meno:
                self._riga(termini + [(r, minimo - meno)], minimo, np.inf)
            if massimo < piu:
                self._riga(termini + [(r, massimo - piu)], -np.inf, massimo)
            return
        self._termini.extend(termini)
        self._lunghezze.append(len(termini))
        self._minimi.append(minimo)
        self._massimi.append(massimo)

    def _nuova_incognita(self):
        """Il posto di un'incognita in piu' (in fondo a tutte le altre)."""
        self.incognite += 1
        return self.incognite - 1

    def _nuova_pagata(self, peso):
        """Un'incognita «pagata» in piu' (vale 1 se una giornata non rispetta una preferenza), con il suo peso."""
        pagata = self._nuova_incognita()
        self.pagate.append(pagata)
        self.pesi.append(peso)
        return pagata

    def _lezione(self, t, g, h):
        """I termini della somma «il docente t ha lezione nell'ora h del giorno g» (vale al massimo 1: regola 2)."""
        return [(self.x(v, g, h), 1) for v in self.voci_del_docente[t]]

    def _celle_e_docenti(self):
        """Ora per ora: ogni cella ha una cosa sola (regola 1), dopo un'ora buca solo ore buche (regola 7), e ogni
        docente e' in una classe per volta (regola 2)."""
        x, b = self.x, self.b
        for g in range(self.G):
            for h in range(self.O):
                for k in range(self.C):
                    # una voce della classe, oppure l'ora buca
                    self._riga([(x(v, g, h), 1) for v in self.voci_della_classe[k]] + [(b(k, g, h), 1)], 1, 1)
                    # se quest'ora e' buca lo e' anche la prossima
                    if h + 1 < self.O:
                        self._riga([(b(k, g, h + 1), 1), (b(k, g, h), -1)], 0, 1, ('dopo_la_buca', k))
                for t in range(self.T):
                    self._riga(self._lezione(t, g, h), 0, 1)

    def _ore_delle_voci(self):
        """Regola 1: ogni voce fa le sue ore nella settimana."""
        for v, voce in enumerate(self.voci):
            ore = voce[3]
            self._riga([(self.x(v, g, h), 1) for g in range(self.G) for h in range(self.O)], ore, ore, ('ore', v))

    def _in_una_classe(self):
        """Regola 4: in una classe, in un giorno, un docente fa al massimo `ore_di_seguito` ore, e di seguito: comincia
        al massimo una volta, e «comincia» vuol dire che c'e' adesso e non c'era nell'ora prima (c >= adesso - prima)."""
        x, c, O = self.x, self.c, self.O
        for coppia in self.coppie:
            sue = self.in_classe[coppia]
            t = coppia[0]
            for g in range(self.G):
                self._riga([(x(v, g, h), 1) for v in sue for h in range(O)], 0, self.scuola['ore_di_seguito'],
                           ('in_classe', t))
                self._riga([(c(coppia, g, h), 1) for h in range(O)], 0, 1, ('in_classe', t))
                for h in range(O):
                    adesso = [(x(v, g, h), -1) for v in sue]
                    prima = [(x(v, g, h - 1), 1) for v in sue] if h else []
                    self._riga([(c(coppia, g, h), 1)] + adesso + prima, 0, 1)

    def _materie(self):
        """Regola 5: in un giorno il docente insegna al massimo `materie_al_giorno` materie diverse. Per ogni sua
        materia e giorno un'incognita z, «quel giorno la insegna»: vale almeno quanto ogni sua lezione di quella
        materia; e la somma delle z del giorno non supera il massimo. (Solo per chi ha piu' materie del massimo.)"""
        massime = self.scuola['materie_al_giorno']
        for t in range(self.T):
            voci_di = {}   # la materia -> le sue voci di quella materia
            for v in self.voci_del_docente[t]:
                voci_di.setdefault(self.voci[v][4], []).append(v)
            if len(voci_di) <= massime:
                continue
            for g in range(self.G):
                insegna = []
                for _, sue in sorted(voci_di.items()):
                    z = self._nuova_incognita()
                    insegna.append((z, 1))
                    for h in range(self.O):
                        self._riga([(self.x(v, g, h), 1) for v in sue] + [(z, -1)], -1, 0)
                self._riga(insegna, 0, massime, ('materie', t))

    def _entrata_e_uscita(self):
        """Regola 3, l'ora di ingresso e quella di uscita come preferenza: per docente e giorno un'incognita «pagata»,
        che vale almeno quanto ogni sua lezione prima dell'ingresso (o dall'uscita in poi). In un'ora ne ha al massimo
        una (regola 2). Prima tutte quelle dell'ingresso, poi tutte quelle dell'uscita."""
        for regola in ('entrata', 'uscita'):
            for t in range(self.T):
                ingresso, uscita = self.scuola['docenti'][t][1:3]
                fuori = range(min(ingresso, self.O)) if regola == 'entrata' else range(uscita, self.O)
                if self.modo(regola, t) != PREFERENZA or not fuori:
                    continue
                for g in range(self.G):
                    ore_fuori = [self._lezione(t, g, h) for h in fuori]
                    if any(ore_fuori):
                        pagata = self._nuova_pagata(self.scuola['pesi'][regola])
                        for termini in ore_fuori:
                            self._riga(termini + [(pagata, -1)], -1, 0)

    def _lezioni_al_giorno(self):
        """Regola 6, le ore di lezione di un docente in un giorno, in tutte le classi: al massimo `lezioni`. E regola 3,
        il giorno libero qualunque, nella stessa riga: se f dice che il giorno e' libero, le lezioni sono zero
        (lezioni del giorno + lezioni * f <= lezioni), e di giorni liberi il docente ne segna uno solo.
        (Una riga per giorno invece di una per ora: sono meno righe, e il risolutore non va peggio.)"""
        lezioni, O = min(self.scuola['lezioni_al_giorno'], self.O), self.O
        for t in range(self.T):
            libero = t in self.inizio_f
            for g in range(self.G):
                # (voce per voce, e dentro la voce ora per ora)
                del_giorno = [(self.x(v, g, h), 1) for v in self.voci_del_docente[t] for h in range(O)]
                if self.spiega:
                    # per spiegare, le due richieste in due righe: le ore di lezione al giorno, e il giorno libero
                    if lezioni < O:
                        self._riga(del_giorno, 0, lezioni, ('giornata', t))
                    if libero:
                        self._riga(del_giorno + [(self.f(t, g), lezioni)], 0, lezioni, ('libero', t))
                elif lezioni < O or libero:   # (giornate corte e nessun giorno da scegliere: niente da chiedere)
                    self._riga(del_giorno + ([(self.f(t, g), lezioni)] if libero else []), 0, lezioni)
            if libero:
                self._riga([(self.f(t, g), 1) for g in range(self.G)], 1, 1)

    def _ore_buche(self):
        """Regola 6: le ore buche di un docente in un giorno. Le tre richieste della regola (a, b, c: vedi in cima) e,
        quando la regola e' una preferenza, il tetto. Con PREFERENZA ogni docente e giorno ha un'incognita «pagata»:
        se vale 1 le righe a, b e c di quel giorno non chiedono piu' niente (il termine in piu' le rende sempre
        vere), e si paga il peso."""
        O = self.O
        buche, massime = self.scuola['buche_al_giorno'], self.scuola['lezioni_al_giorno']
        altre = self.scuola['ore_per_una_buca'] - 2   # b: oltre alle due lezioni che fanno il buco, quante altre
        tetto = self.scuola['tetto_buche']
        for t in range(self.T):
            come = self.modo('buche', t)   # (come vale la regola per questo docente)
            if come == NIENTE:
                continue
            for g in range(self.G):
                lezione = [self._lezione(t, g, h) for h in range(O)]
                if not any(lezione):
                    continue
                pagata = self._nuova_pagata(self.scuola['pesi']['ore_buche']) if come == PREFERENZA else None
                # paga(quanto): il termine della pagata nella riga (niente se la regola non e' una preferenza)
                paga = lambda quanto: [(pagata, quanto)] if pagata is not None else []
                for a in range(O):
                    for b in range(a + 2, O):
                        # le lezioni nelle due ore a e b, quelle tra le due, e quelle fuori
                        estremi = lezione[a] + lezione[b]
                        in_mezzo = [termine for h in range(a + 1, b) for termine in lezione[h]]
                        fuori = [termine for h in range(O) if h < a or h > b for termine in lezione[h]]
                        saltate = b - a - 1   # le ore tra a e b
                        # il tetto (tassativo): tra a e b ne puo' saltare al massimo `tetto`
                        if come in (TETTO, PREFERENZA) and saltate > tetto:
                            oltre = saltate - tetto
                            self._riga(in_mezzo + [(i, -oltre * k) for i, k in estremi], -oltre, O)
                        if come == TETTO:
                            continue
                        # a. mai piu' di `buche` ore buche: tra a e b ne puo' saltare solo `buche`
                        troppe = saltate - buche
                        if troppe > 0:
                            self._riga(in_mezzo + [(i, -troppe * k) for i, k in estremi] + paga(troppe),
                                       -troppe, 2 * O, ('buche', t))
                        # b. un buco tra a e b solo se quel giorno le lezioni sono almeno `ore_per_una_buca`: oltre a
                        #    quelle due deve averne almeno `altre`
                        if altre > 0:
                            self._riga(fuori + [(i, (altre + 1) * k) for i, k in in_mezzo]
                                       + [(i, -altre * k) for i, k in estremi] + paga(altre),
                                       -altre, O * (altre + 2), ('buche', t))
                # c. chi fa il massimo delle ore deve avere la pausa: mai `massime` ore tutte di seguito
                if buche and come != TETTO:
                    for a in range(O - massime + 1):
                        di_seguito = [termine for h in range(a, a + massime) for termine in lezione[h]]
                        self._riga(di_seguito + paga(-1), -1, massime - 1, ('buche', t))

    def _aule_bastano(self):
        """Regola 8: in ogni ora, per ogni tipo di aula, le lezioni che lo chiedono non sono piu' delle aule. (Se le
        classi che usano quel tipo non sono piu' delle aule, bastano sempre: niente righe.)"""
        for tipo, sue_aule in sorted(self.aule_del_tipo.items()):
            sue = [v for v in range(self.V) if self.tipo_della_voce[v] == tipo]
            if len({self.voci[v][0] for v in sue}) <= len(sue_aule):
                continue
            for g in range(self.G):
                for h in range(self.O):
                    self._riga([(self.x(v, g, h), 1) for v in sue], 0, len(sue_aule), ('aule', tipo))

    def _bloccate(self):
        """Regola 9: ogni lezione bloccata e' nella sua cella. (Se li' i suoi docenti non possono esserci, la x ha
        massimo 0, e il caso risulta impossibile.)"""
        for i, (v, g, h) in enumerate(self.scuola.get('bloccate', [])):
            self._riga([(self.x(v, g, h), 1)], 1, 1, ('bloccata', i))

    def _divieti(self):
        """Le incognite che una richiesta della scuola vieta (devono valere 0), con la richiesta che le vieta: coppie
        (incognita, richiesta). Una x di una coppia di docenti puo' essere vietata da tutti e due."""
        # regola 3: nessuna voce prima dell'ingresso dei suoi docenti, ne' dalla loro uscita in poi (per una
        # coppia: di chi entra dopo, e di chi esce prima), ne' nel giorno libero di uno di loro. (L'ingresso e
        # l'uscita contano solo per i docenti per cui sono un obbligo: per gli altri prima e dopo si puo', e come
        # preferenza costa: vedi regole)
        for v in range(self.V):
            for t in self.docenti_di[v]:
                ingresso, uscita, libero = self.scuola['docenti'][t][1:4]
                for g in range(self.G):
                    for h in range(self.O):
                        # (tutte le richieste che la vietano: per spiegare, togliendone una le altre restano)
                        if g == libero:
                            yield self.x(v, g, h), ('libero', t)
                        if h < ingresso and self.modo('entrata', t) == OBBLIGO:
                            yield self.x(v, g, h), ('entrata', t)
                        if h >= uscita and self.modo('uscita', t) == OBBLIGO:
                            yield self.x(v, g, h), ('uscita', t)
        # regola 7: niente ora buca nelle prime ore
        for k in range(self.C):
            for g in range(self.G):
                for h in range(min(self.scuola['obbligatorie'], self.O)):
                    yield self.b(k, g, h), ('obbligatorie', k)

    def rinuncia(self, richiesta):
        """Con `spiega`: il posto dell'incognita che, se vale 1, toglie questa richiesta della scuola (la crea la
        prima volta). Le richieste: ('ore', voce), ('entrata', docente), ('uscita', docente), ('libero', docente),
        ('giornata', docente), ('in_classe', docente), ('materie', docente), ('buche', docente),
        ('obbligatorie', classe), ('dopo_la_buca', classe), ('aule', tipo), ('bloccata', numero)."""
        if richiesta not in self.rinunce:
            self.rinunce[richiesta] = self.incognite
            self.incognite += 1
        return self.rinunce[richiesta]

    def vietate(self):
        """PASSO 3: il massimo di ogni incognita. Di solito 1; 0 dove una regola dice «qui no» (_divieti). Con
        `spiega` tutte 1: i divieti sono righe (vedi regole)."""
        massimo = np.ones(self.incognite)
        if not self.spiega:
            for incognita, _ in self._divieti():
                massimo[incognita] = 0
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


RIPROVA = True   # in _buona_partenza, le domande rimaste senza risposta si rifanno con piu' tempo (False: per misurare)
# i secondi di una domanda di _buona_partenza, al primo giro. Misurato l'11 dicembre 2026 sul Mac, su 24 casi: le
# risposte vere arrivano presto (un si' sempre entro mezzo secondo, un no dimostrato entro un secondo), e con 4 secondi
# il 94% del tempo andava in domande che scadevano senza risposta. Su una macchina piu' lenta (il Raspberry, GitHub)
# quelle che scadono si rifanno con il doppio del tempo
PRIMA_DOMANDA = 1


def _buona_partenza(scuola, orario, fine, intanto, per_domanda=4):
    """Da un orario che rispetta le regole tassative a uno che rispetta anche le preferenze di piu' docenti possibile,
    a forza di domande si'/no (e' quello in cui questo risolutore e' veloce; a rendere minimo un costo e' lento).

    La domanda: «esiste un orario in cui per questi docenti le preferenze (ore buche, ingresso, uscita) sono
    obblighi?». Si tiene un insieme di docenti «obbligati», all'inizio vuoto, e si prova ad aggiungerne un gruppo: se
    l'orario esiste il gruppo entra (e quell'orario e' il migliore finora), se no il gruppo si divide a meta' e si
    riprova con le due meta'. Il primo gruppo sono tutti i docenti: se va bene l'orario rispetta tutto. Funziona
    perche' togliere un obbligo non rende mai impossibile un orario: quello che e' entrato resta buono. Non da' per
    forza l'insieme piu' grande (dipende dall'ordine): per questo prima vengono i docenti che nell'orario di adesso
    hanno meno giornate fuori. Una domanda senza risposta in `per_domanda` secondi vale un no, ma non e' un no
    dimostrato (11 dicembre 2026, richiesta di Alb): con RIPROVA un docente solo rimasto senza risposta si rimette da
    parte, e quando la coda e' finita, se resta tempo, si riprova con il doppio del tempo (e poi il quadruplo...). Un
    «impossibile» dimostrato resta un no: con piu' obblighi di allora non puo' diventare un si'.
    Ritorna (l'orario migliore, se rispetta tutte le preferenze). `intanto(orario)` a ogni orario migliore."""
    fuori = _giornate_fuori(scuola, orario)
    obbligati, coda, rimandati = set(), [sorted(range(len(scuola['docenti'])), key=lambda t: fuori[t])], []
    while time.time() < fine:
        if not coda:
            if not rimandati:
                break
            coda, rimandati, per_domanda = rimandati, [], per_domanda * 2   # (un altro giro, con piu' tempo)
        gruppo = coda.pop(0)
        conti = _Conti(scuola, *_modi(scuola, 'fisse'), obbligati=obbligati | set(gruppo))
        esito, nuovo, _ = _chiedi(conti, min(per_domanda, fine - time.time()))
        if nuovo:
            obbligati |= set(gruppo)
            if costo_di(scuola, nuovo) < costo_di(scuola, orario):
                orario = nuovo
                if intanto and (coda or rimandati):   # (l'ultimo lo da' chi ha chiamato)
                    intanto(orario)
        elif len(gruppo) > 1:
            coda[:0] = [gruppo[:len(gruppo) // 2], gruppo[len(gruppo) // 2:]]
        elif esito == LIMITE_DI_TEMPO and RIPROVA:
            rimandati.append(gruppo)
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
            # (per ogni domanda all'inizio PRIMA_DOMANDA secondi; quelle senza risposta si rifanno con il doppio: vedi
            # _buona_partenza. Fino all'11 dicembre 2026 erano un trentesimo del tempo e almeno 4 secondi)
            orario, ottimo = _buona_partenza(scuola, orario, partenza + tempo, passa, PRIMA_DOMANDA)   # B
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


def _richiesta_in_parole(scuola, richiesta):
    """Una richiesta della scuola (vedi _Conti.rinuncia) detta in parole, come la si cambia nei dati."""
    che, quale = richiesta
    docenti, ore, giorni = scuola['docenti'], scuola['ore'], scuola['giorni']
    if che == 'ore':
        k, a, b, quante, m = scuola['voci'][quale]
        return '%s di %s con %s in %s' % ('l\'ora' if quante == 1 else 'le %d ore' % quante, scuola['materie'][m][0],
                                                docenti[a][0] + (' e ' + docenti[b][0] if b >= 0 else ''),
                                                scuola['classi'][k])
    if che == 'entrata':
        return 'l\'entrata di %s alle %s' % (docenti[quale][0], ore[docenti[quale][1]])
    if che == 'uscita':
        return 'l\'uscita di %s dopo le %s' % (docenti[quale][0], ore[docenti[quale][2] - 1])
    if che == 'libero':
        libero = docenti[quale][3]
        return 'il giorno libero di %s (%s)' % (docenti[quale][0], 'uno qualunque' if libero == QUALUNQUE else giorni[libero])
    if che == 'giornata':
        return 'per %s, al massimo %d ore di lezione al giorno' % (docenti[quale][0], scuola['lezioni_al_giorno'])
    if che == 'in_classe':
        return 'per %s, in una classe al massimo %d ore al giorno, di seguito' % (docenti[quale][0], scuola['ore_di_seguito'])
    if che == 'materie':
        return 'per %s, al massimo %d materie al giorno' % (docenti[quale][0], scuola['materie_al_giorno'])
    if che == 'buche':
        return 'per %s, la regola sulle ore buche%s' % (
            docenti[quale][0], '' if scuola['ore_buche'] == OBBLIGO else ' (mai più di %d al giorno)' % scuola['tetto_buche'])
    if che == 'obbligatorie':
        return 'in %s, lezione nelle prime %d ore di ogni giorno' % (scuola['classi'][quale], scuola['obbligatorie'])
    if che == 'dopo_la_buca':
        return 'in %s, niente lezione dopo un\'ora buca' % scuola['classi'][quale]
    if che == 'aule':
        quante = sum(1 for _, tipo in scuola['aule'] if tipo == quale)
        return 'le aule di tipo «%s» (%d)' % (quale, quante)
    v, g, h = scuola['bloccate'][quale]
    k, a, b, _, m = scuola['voci'][v]
    return 'la lezione bloccata di %s con %s in %s, %s alle %s' % (
        scuola['materie'][m][0], docenti[a][0] + (' e ' + docenti[b][0] if b >= 0 else ''), scuola['classi'][k],
        giorni[g], ore[h])


def spiega(scuola, tempo=60, quanti=3):
    """Perche' un orario non c'e': le richieste della scuola che, cambiate insieme, lo rendono possibile. Le richieste
    sono le cose scritte nei dati (SI_CAMBIANO): le ore di una lezione, l'entrata, l'uscita e il giorno libero di un
    docente, le prime ore con lezione in una classe, le aule di un tipo, una lezione bloccata, le ore buche di un
    docente (quando sono un obbligo). Le altre regole restano sempre.

    Come (si fanno solo domande si'/no, in cui HiGHS e' veloce; rendere minimo il numero delle rinunce sarebbe lento):
    1. i conti di sempre con le sole regole tassative (_modi 'fisse'), ma ogni richiesta con la sua «rinuncia» (_Conti
       con `spiega`); per qualche secondo si cerca un orario con poche rinunce. Le richieste rispettate da quell'orario
       si tengono; le altre sono i candidati;
    2. si rimette un candidato alla volta (prima le lezioni bloccate e i giorni liberi, per ultime le ore delle
       lezioni): se un orario c'e' ancora, resta rimesso. Quelli che restano tolti sono il modo: rimettendone uno
       qualunque l'orario torna impossibile (nessuno e' di troppo; un altro modo puo' averne meno);
    3. altri modi, fino a `quanti`: da capo, chiedendo che almeno una richiesta di ogni modo gia' trovato resti.
    Una domanda senza risposta nel suo tempo vale un no: la richiesta resta tolta (e il modo potrebbe averne una di
    troppo: "sicuro" e' falso).

    Ritorna {"modi": [[richiesta in parole, ...], ...], "sicuro": nessuna domanda e' rimasta senza risposta,
    "secondi"}."""
    partenza = time.time()
    resta = lambda: tempo - (time.time() - partenza)
    conti = _Conti(scuola, *_modi(scuola, 'fisse'), spiega=True)
    tabella, minimi, massimi = conti.regole()
    massimo = conti.vietate()
    n, rinunce = conti.incognite, conti.rinunce
    ordine = {che: i for i, che in enumerate(('bloccata', 'libero', 'entrata', 'uscita', 'buche', 'aule',
                                              'obbligatorie', 'ore'))}
    vincoli, modi, sicuro = [LinearConstraint(tabella, minimi, massimi)], [], True

    def c_e(tolte, costo=None, secondi=None):
        """Un orario con al massimo queste rinunce c'e'? Ritorna la risposta del risolutore (x: None se non c'e' o se
        non ha risposto in tempo)."""
        alto = massimo.copy()
        alto[[i for q, i in rinunce.items() if q not in tolte]] = 0
        return milp(np.zeros(n) if costo is None else costo, constraints=vincoli, integrality=np.ones(n),
                    bounds=Bounds(np.zeros(n), alto), options={'time_limit': max(1, min(resta(), secondi or resta()))})

    while len(modi) < quanti and resta() > 1:
        # 1. un orario con poche rinunce, in pochi secondi
        costo = np.zeros(n)
        costo[list(rinunce.values())] = 1
        r = c_e(set(rinunce), costo, max(5, tempo / 6))
        if r.x is None:
            break   # (nemmeno togliendo tutto: con i modi gia' trovati non ce ne sono altri)
        tolte = sorted((q for q, i in rinunce.items() if r.x[i] > .5), key=lambda q: (ordine[q[0]], str(q[1])))
        # 2. si rimettono una alla volta
        for q in list(tolte):
            if resta() <= 1:
                sicuro = False
                break
            prova = c_e(set(tolte) - {q}, secondi=max(4, tempo / 15))
            if prova.x is not None:
                tolte.remove(q)
            elif prova.status != 2:   # (non ha risposto in tempo: resta tolta, ma non e' sicuro che serva)
                sicuro = False
        modi.append(tolte)
        if not tolte:
            break   # (un orario c'e' senza togliere niente)
        # 3. il prossimo modo: almeno una di queste resta
        riga = np.zeros(n)
        riga[[rinunce[q] for q in tolte]] = 1
        vincoli.append(LinearConstraint(riga.reshape(1, -1), -np.inf, len(tolte) - 1))
    # (si tengono i modi con poche richieste: uno che ne chiede tante piu' del piu' corto non aiuta)
    modi = [modo for modo in sorted(modi, key=len) if len(modo) <= max(2, 2 * len(min(modi, key=len, default=[])))]
    return {'modi': [[_richiesta_in_parole(scuola, q) for q in modo] for modo in modi], 'sicuro': sicuro,
            'secondi': round(time.time() - partenza, 2)}

