# Orario scolastico: descrizione completa

Questo documento descrive tutto il programma e il sito con il dettaglio che serve per rifarli da zero senza avere il
codice: che cosa fanno, con quali dati, con quali regole e numeri, che cosa mostrano, quali comandi e quali indirizzi
hanno. Dove un numero o un ordine conta (perché cambiandolo cambiano i risultati) è scritto.

Stato descritto: `main` al 7 dicembre 2026. È tutto in Python.

Indice

1. A che cosa serve, e le parole
2. La scuola e le regole dell'orario
3. Il file di un caso
4. Il generatore dei casi casuali
5. Il metodo: l'orario come sistema di conti
6. La verifica dell'orario trovato
7. I comandi
8. Lo stato (JSON)
9. Il sito: com'è fatto
10. Le prove: l'orario di una scuola in tempo reale
11. La pagina di una prova
12. La pagina «Test»
13. Tutti gli indirizzi del sito
14. I limiti e i numeri fissi, in un posto solo
15. La prova automatica e le verifiche da rifare dopo una modifica
16. Installazione e avvio
17. I file del repository
18. Che cosa c'era prima, e dov'è
19. Le scuole scritte a mano: le pagine «Scuole»
20. I due metodi insieme: HiGHS e CP-SAT
21. I test su GitHub
22. Le ore buche dei docenti come preferenza
23. I test delle regole
24. Le regole che una scuola può avere come preferenza
25. Le lezioni bloccate a mano
26. Perché un orario è impossibile
27. Il database e la copia delle scuole

---

## 1. A che cosa serve, e le parole

Dato l'elenco delle lezioni di una scuola (quale docente, o quale coppia di docenti, fa quante ore in quale classe),
il **programma** (`orario/`) trova un orario settimanale che rispetta le regole del capitolo 2, oppure dimostra che
non esiste. Lo cerca con due metodi insieme (capitoli 5 e 20).

Il **sito** (`sito/`) non calcola niente: lancia il programma e ne mostra i risultati. Ha due parti: le **scuole**
(i loro dati, scritti a mano o generati a caso, e le **prove**: l'orario di una scuola, fatto mentre si guarda) e i
**test su GitHub** (un elenco di casi rifatti tutti insieme, per vedere che cosa cambia quando cambia il
programma).

I casi sono **casuali ma riproducibili**: un caso è identificato da due cose (un seme e il numero di classi) e le
stesse due danno sempre la stessa scuola. In ogni caso alcuni docenti entrano tardi (i «ritardi»). Fino al 7
dicembre 2026 i ritardi erano una terza scelta, con o senza; da allora, su richiesta di Alb, ci sono sempre (capitolo
4).

| Parola | Che cosa vuol dire |
|---|---|
| cella | Un posto dell'orario: una classe, in un'ora, in un giorno. |
| voce | Una lezione di una classe: una materia, fatta da un docente da solo oppure da una coppia (docente e codocente insieme), con le ore che devono fare in una settimana. |
| materia | Quello che si insegna in una lezione. Un docente può insegnare più materie: nella stessa classe sono voci separate. Ogni materia chiede un tipo di aula. |
| aula | Dove si fa una lezione. Ogni aula ha un tipo (normale, laboratorio, palestra…: un nome qualunque); tutte le aule della scuola sono contate, anche quelle normali. |
| ora buca | Una cella senza lezione. |
| ingresso | L'ora (indice, da 0) da cui un docente è a scuola. Prima non può insegnare. Vale per tutti i giorni. Al più tardi la terza ora. |
| uscita | L'ora (indice) da cui un docente non è più a scuola: insegna solo nelle ore prima. Vale per tutti i giorni. Chi resta fino alla fine ha come uscita il numero delle ore. Al più presto la penultima ora. |
| preferenza | Una regola che si può non rispettare, ma ogni giornata di docente che non la rispetta «costa»: si cerca l'orario che costa meno (capitoli 22 e 24). Il contrario è una regola **fissa** (un obbligo). |
| giorno libero | Un giorno in cui il docente non insegna. Ogni docente ne ha uno: un giorno preciso, oppure, quando non è specificato, «uno qualunque» (quale, lo sceglie il programma). |
| ore obbligatorie | Le prime ore di ogni giorno, che in ogni classe hanno sempre lezione. |

Numerazione. Giorni, ore, classi, docenti e voci sono numerati da 0. La cella di (giorno, ora, classe) ha il numero
`(giorno × ore + ora) × classi + classe`: le celle sono in ordine di tempo, e dentro la stessa ora in ordine di
classe. Un orario è un elenco con un numero per cella: il numero di una voce, oppure −1 per l'ora buca. Le aule
dell'orario sono un secondo elenco, anche lui con un numero per cella: l'aula della lezione, oppure −1.

## 2. La scuola e le regole dell'orario

Una scuola ha: i giorni e le ore (con i loro nomi), le classi, i docenti (ognuno con ingresso, uscita, giorno libero
e i suoi vincoli), le materie, le aule, le voci, le lezioni bloccate, il numero di ore obbligatorie, e come valgono
le tre regole che possono essere preferenze (con il loro peso).

Limiti di grandezza: al massimo 7 giorni, 10 ore al giorno, 120 classi, 250 docenti, 4000 voci, 60 materie, 300
aule; nomi lunghi al massimo 47 byte (in UTF-8: 47 caratteri senza accenti).

Le voci sono tenute in ordine di classe (poi di docente, di codocente e di materia); in una coppia il docente con l'indice
più basso viene per primo, così la stessa coppia nella stessa classe è sempre la stessa voce.

Le regole di un orario valido:

1. **Le ore.** Ogni voce fa esattamente le sue ore, nella sua classe.
2. **Una classe per volta.** Un docente è in una sola classe per volta.
3. **A scuola.** Un docente insegna solo quando è a scuola: non prima della sua ora di ingresso, non dalla sua ora
   di uscita in poi, non nel suo giorno libero. Ogni docente ha un giorno libero (dal 27 novembre 2026, richiesta di Alb): chi
   non ne ha uno preciso ha almeno un giorno senza lezioni, uno qualunque. L'ingresso e l'uscita possono essere, se
   non si dice altro, **preferenze**, e per un singolo docente un vincolo (capitolo 24); il giorno libero è sempre
   fisso.
4. **In una classe.** In una classe, in un giorno, un docente fa al massimo **3** ore (`ORE_DI_SEGUITO`), e le fa
   di seguito, senza buchi. Si contano insieme tutte le sue voci lì: da solo, in coppia, di tutte le sue materie.
5. **Le materie.** In un giorno un docente insegna al massimo **4** materie diverse (`MATERIE_AL_GIORNO`), in tutte
   le sue classi insieme. (Fino al 30 novembre 2026 la regola 5 era «al massimo 3 classi al giorno»: cambiata su
   richiesta di Alb.)
6. **La giornata del docente.** In un giorno un docente insegna al massimo **5** ore (`LEZIONI_AL_GIORNO`), in tutte
   le sue classi insieme. Le sue ore buche (ore senza lezione tra la sua prima e la sua ultima lezione del giorno:
   quelle prima della prima e dopo l'ultima non contano) dipendono da quante ore insegna quel giorno: fino a 3 ore,
   nessuna; con 4 ore, nessuna o una; con 5 ore, esattamente una: la pausa è obbligatoria (`ORE_PER_UNA_BUCA` = 4,
   `BUCHE_AL_GIORNO` = 1). Chi entra alle 10, fa due ore di seguito ed esce non ne ha nessuna. Questa parte sulle
   ore buche può essere un obbligo o, se non si dice altro, una **preferenza** (capitolo 22).
7. **La giornata della classe.** In ogni classe le prime ore di ogni giorno (le obbligatorie) hanno lezione, e dopo
   un'ora buca la classe quel giorno non ha più lezione.
8. **Le aule.** Ogni lezione si fa in un'aula del tipo che la sua materia chiede, e in un'aula c'è una classe per
   volta.
9. **Le lezioni bloccate** (solo se la scuola ne ha: 7 dicembre 2026, richiesta di Alb). Ogni lezione bloccata a
   mano è nella sua cella (capitolo 25).

Fino al 27 novembre 2026 erano scritte come tredici regole, una per frase; sono state raggruppate in otto su
richiesta di Alb, senza cambiare che cosa chiedono (gli orari sono gli stessi). Quando sono nate: aule, uscita e
giorno libero il 26 novembre 2026; le ore buche dei docenti il 26 (al massimo 2 al giorno); il massimo di 5 ore al
giorno e il giorno libero per ogni docente il 27. Il 27 novembre le ore buche erano diventate più strette (nessuna con
meno di 4 ore di lezione, al massimo 1 con 4 o 5), ma così circa un caso su nove restava senza risposta, e sono
tornate «al massimo 2 al giorno»; poi, la sera stessa, «al massimo 1 al giorno», con la pausa obbligatoria per chi
fa 5 ore, e infine com'è adesso: nessuna fino a 3 ore, una possibile con 4, obbligatoria con 5 (richieste di Alb).

Una scuola, nel programma e nello stato, è scritta così:

```
{"giorni": [nomi], "ore": [nomi], "classi": [nomi], "obbligatorie": N,
 "ore_di_seguito": 3, "materie_al_giorno": 4, "buche_al_giorno": 1, "ore_per_una_buca": 4, "tetto_buche": 2,
 "ore_buche": "preferenza" | "obbligo", "entrata": "preferenza" | "obbligo", "uscita": "preferenza" | "obbligo",
 "lezioni_al_giorno": 5,
 "pesi": {"ore_buche": 1, "entrata": 1, "uscita": 1},
 "docenti": [[nome, ingresso, uscita, giorno libero, vincoli], ...],
 "materie": [[nome, tipo di aula], ...], "aule": [[nome, tipo], ...],
 "voci": [[classe, docente, codocente o -1, ore, materia], ...],
 "bloccate": [[voce, giorno, ora], ...]}
```

Il giorno libero è il numero di un giorno, o −2 (uno qualunque). I vincoli: 0, oppure 1 (l'ingresso è un obbligo
per lui), 2 (l'uscita), 3 (tutti e due): capitolo 24. I pesi vanno da 1 a 5. Classi, docenti, materie e aule sono
numerati nell'ordine in cui compaiono nel file del caso. Le voci sono in ordine
di classe, poi di docente, di codocente e di materia.

## 3. Il file di un caso

Un file di testo, una riga per cosa, con i campi separati da TAB. Le righe vuote e quelle che cominciano con `#`
si saltano.

```
giorni	Lun	Mar	Mer	Gio	Ven	Sab
ore	08	09	10	11	12	13
obbligatorie	5
materia	Italiano	normale
materia	Scienze	laboratorio
aula	A01	normale
aula	Lab 1	laboratorio
docente	Sirius	0
docente	Zelda	2	5	Ven
lezione	C01	4	Italiano	Sirius
lezione	C01	2	Scienze	Sirius	Zelda
```

- `giorni` e `ore`: i nomi, nell'ordine.
- `obbligatorie N`: le prime N ore di ogni giorno hanno sempre lezione (ridotto tra 0 e il numero di ore).
- `entrata preferenza` oppure `entrata obbligo`: come vale l'ora di entrata dei docenti (capitolo 24). Se la riga
  manca: preferenza. Lo stesso per `uscita`.
- `ore_buche preferenza` oppure `ore_buche obbligo`: come vale la regola sulle ore buche dei docenti (capitolo 22).
  Se la riga manca: preferenza. Il generatore dei casi casuali non la scrive.
- `peso REGOLA N`: il peso di una preferenza (capitolo 24); se manca, 1.
- `docente NOME INGRESSO [USCITA [LIBERO [VINCOLI]]]`: ingresso e uscita sono indici di ore (ingresso 0 = dalla prima; senza
  uscita = fino alla fine); il docente insegna nelle ore da INGRESSO a USCITA − 1, e l'uscita deve venire dopo
  l'ingresso. LIBERO è il nome di un giorno o `qualunque` (se manca: qualunque). Nell'esempio Zelda entra
  alla terza ora, esce dopo la quinta e ha il venerdì libero.
  VINCOLI (`entrata`, `uscita` o `entrata+uscita`): per quel docente quell'ora è un obbligo anche se per la scuola
  è una preferenza (capitolo 24).
- `materia NOME TIPO`: una materia e il tipo di aula che chiede. `aula NOME TIPO`: un'aula e il suo tipo. Il tipo è un
  nome qualunque: conta solo che sia scritto uguale.
- `lezione CLASSE ORE MATERIA DOCENTE [CODOCENTE]`: la classe nasce la prima volta che compare; la materia e i docenti
  devono essere già stati dichiarati; i due di una coppia devono essere diversi; le ore devono essere più di 0. Più
  righe con la stessa classe, la stessa materia e gli stessi docenti si sommano in una voce sola.
- `blocca CLASSE GIORNO ORA MATERIA DOCENTE [CODOCENTE]`: un'ora di quella lezione è in quella cella (capitolo 25).
  GIORNO e ORA sono nomi. La lezione ci deve essere (anche scritta dopo); una cella ha al massimo una lezione
  bloccata; di una lezione non se ne bloccano più delle sue ore.

Il file è rifiutato (con la riga dell'errore, quando c'è) se una riga non si capisce o supera i limiti; se mancano
giorni, ore o lezioni; se un ingresso non è un'ora della giornata o è dopo la terza ora; se un'uscita non viene dopo
l'ingresso, è oltre la fine o è prima della penultima ora; se un giorno libero non è un giorno; se per una materia
usata in una lezione non c'è nessuna aula del suo tipo; se una lezione bloccata non va (capitolo 25).

## 4. Il generatore dei casi casuali

`python3 -m orario genera SEME CLASSI` scrive un caso nel formato del capitolo 3. Lo stesso seme e lo stesso numero di
classi danno **sempre lo stesso caso**: i test su GitHub e la prova automatica
rigenerano i casi dai semi, quindi cambiare qualunque cosa qui sotto (anche l'ordine in cui si chiedono i numeri
casuali) cambia tutti i casi e tutti i risultati di riferimento.

La scuola generata: 6 giorni (Lun … Sab), 6 ore (08 … 13), 5 ore obbligatorie. Le classi si chiamano C01, C02, …
I docenti prendono i nomi, nell'ordine, da un elenco fisso di personaggi di fantasia (`orario/nomi.py`, 432 nomi, tutti diversi); oltre la fine dell'elenco il docente numero d si chiama `D` seguito da d + 1 su tre cifre.

**I numeri casuali.** Generatore xorshift64*: lo stato è un intero a 64 bit; per il prossimo numero
`x ^= x >> 12; x ^= x << 25; x ^= x >> 27;` lo stato diventa x e il numero è `x × 2685821657736338717` (modulo
2^64). `tra(da, a)` = `da + numero mod (a − da + 1)`. Seminare: `stato = seme × 0x9E3779B97F4A7C15 + 0x1234567`
(modulo 2^64; se viene 0 si usa 1), poi si buttano i primi 8 numeri.

**Un tentativo.** Si ripete, continuando con gli stessi numeri casuali, finché un tentativo riesce (al massimo
20.000; se nessuno riesce il caso «non si riesce a generare»).

1. `percento_in_coppia = tra(15, 60)`.
2. Per ogni classe, in ordine: `resto = tra(30, 36)` ore; finché resto > 0: `lunga = tra(1, 6)`,
   `ore = min(lunga, resto)`, si toglie da resto, e nasce una lezione di quelle ore; se
   `tra(1, 100) ≤ percento_in_coppia` la lezione è in coppia per `insieme = tra(1, ore)` delle sue ore. Si sommano
   `ore + insieme` nel totale delle ore di tutti i docenti. (Al massimo 4000 lezioni.)
3. Quanti docenti: `pochi = ceil(totale / 24)`, `tanti = totale div 5`; `da = max(ceil(totale / 20), pochi)`,
   `a = min(totale div 10, tanti)`; se da > a allora da = pochi, a = tanti; se ancora da > a, o a ≥ 250, il
   tentativo fallisce. `docenti = tra(da, a)`. (Cioè: in media tra 10 e 20 ore l'uno, mai meno di 5 né più di 24.)
4. Le lezioni si mescolano: per i da 0 all'ultima, si scambia la i con `tra(i, ultima)`.
5. Per ogni lezione, nell'ordine mescolato: il docente è «il meno carico fra tre»: tre volte `d = tra(0, docenti −
   1)`; si scarta d se è l'escluso o se con queste ore supererebbe 24; tra i rimasti quello con meno ore (a parità il
   primo estratto); se non ne resta nessuno il tentativo fallisce. Gli si aggiungono le ore. Se la lezione è in
   coppia, allo stesso modo si sceglie il codocente (escluso il docente) per le ore `insieme`.
6. Il tentativo riesce se nessun docente ha meno di 5 ore, e ci sono almeno una lezione in coppia e una da soli.

**I ritardi** (dopo il tentativo riuscito; fino al 7 dicembre 2026 solo se chiesti, da allora sempre: i casi sono
quelli che prima erano «con ritardi», carattere per carattere, controllato su 1.980 casi; quelli «senza» non ci sono
più). `quanti = tra(1, docenti)`; si prendono i primi
`quanti` di un ordine casuale (per i da 0: si scambia il posto i con `tra(i, docenti − 1)`). Per ogni docente, in
ordine di indice, se è tra quelli: `ingresso = tra(1, 2)` (la seconda o la terza ora; fino al 30 novembre 2026 `tra(1, 3)`), poi si anticipa di un'ora alla volta finché le sue ore
stanno in `(6 − ingresso) × 6`. Per i ritardi un caso può non avere nessun orario.

**Che cosa si scrive.** Una riga di commento con seme e classi (`# seme S, K classi, con ritardi`: le ultime due parole
restano da quando i ritardi erano una scelta, così il testo dei casi e la sua impronta non cambiano); giorni, ore,
obbligatorie; le materie e le aule (qui sotto); i docenti in ordine di indice, ognuno con ingresso, uscita e giorno
libero (qui sotto); poi, classe per classe, le lezioni nell'ordine mescolato: per ognuna una riga
con le ore da solo (`ore − insieme`, se sono più di 0) e una riga con le ore in coppia (`insieme`, se ci sono).

**Le materie e le aule** si aggiungono sopra al caso, con una serie di numeri casuali a parte (stesso generatore,
seminato con `stato = seme × 0x9E3779B97F4A7C15 + 0x7A5C3E1`): classi, docenti, lezioni e ritardi di ogni seme sono
quelli che erano prima che materie e aule esistessero (controllato su 672 casi). Nell'ordine:
1. per ogni docente una cattedra, a caso tra queste quattordici (alcune hanno due materie): Italiano e Storia (due
   volte nell'elenco, quindi esce il doppio); Matematica e Fisica; Matematica; Inglese; Scienze e Chimica; Scienze
   motorie; Informatica; Diritto ed Economia; Francese; Arte; Religione; Storia e Filosofia; Tecnologia;
2. per ogni lezione, nell'ordine (mescolato) in cui il generatore le tiene, una materia a caso della cattedra del suo
   docente (in coppia: del primo dei due). Le ore da solo e quelle in coppia della stessa lezione hanno la stessa
   materia;
3. le aule: una normale per classe (`A01`, `A02`…); poi i laboratori (`Lab 1`…, per Scienze, Chimica, Informatica,
   Tecnologia) e le palestre (`Palestra 1`…, per Scienze motorie): tanti quante le ore di lezione la settimana che
   li chiedono, divise per 24 e arrotondate in su.

Nel file si scrivono le materie usate (in ordine di nome) e le aule, prima dei docenti. Con le aule così contate
nessuno dei 1.032 casi di prova cambia esito: bastano sempre.

**I giorni liberi e le uscite** si aggiungono allo stesso modo, con un'altra serie di numeri casuali a parte
(`stato = seme × 0x9E3779B97F4A7C15 + 0x51F15E7`): il resto del caso non cambia (controllato su 434 casi). Per ogni
docente, nell'ordine, si chiedono sempre quattro numeri, anche quando non servono: `sorte` tra 1 e 100, `giorno` tra
0 e 5, `sorte dell'uscita` tra 1 e 100, `uscita` tra 4 e 5.
- **L'ingresso anticipato.** Con un giorno libero le ore di un docente devono stare in cinque giorni: chi entra
  tardi viene fatto entrare un'ora prima, finché `ore ≤ min(6 − ingresso, 5) × 5` (in un giorno fa al massimo 5
  ore). Tocca circa un docente su quaranta.
- **Il giorno libero**, in tutti i casi, per tutti i docenti: con `sorte` fino a 25 il giorno preciso `giorno`;
  oltre, uno qualunque.
- **L'uscita**, solo per chi (dopo l'eventuale anticipo) entra alla prima ora, con
  `sorte dell'uscita` fino a 30: esce dopo la quarta o la quinta ora (`uscita`), ritardata di un'ora alla volta
  finché `ore + 6 > min(uscita, 5) × 5` (6 è il margine). Tutti gli altri restano fino alla fine.

**Quando non si riesce.** Con tante classi i docenti sarebbero più di 250 e il caso non si genera: in pratica fino a
circa 70 classi si riesce, da 75 in su no. Da 84 classi in su è certo (almeno 30 ore per classe vuol dire almeno 3
docenti per classe) e il programma lo dice subito; tra 75 e 83 fa comunque i suoi 20.000 tentativi, e ci mette una
ventina di secondi.

Il generatore è lo stesso che c'era nel programma in C: i due sono stati confrontati su 3.556 casi (semi 0–39 e
altri, da 1 a 70 classi, senza e con ritardi) e danno lo stesso testo, carattere per carattere.

## 5. Il metodo: l'orario come sistema di conti

Il programma non riempie le celle una alla volta tornando indietro. Scrive tutto il caso come un sistema di conti con
incognite che valgono 0 o 1, e lo dà a un risolutore generico di programmi lineari interi: HiGHS, dentro la libreria
scipy di Python (`scipy.optimize.milp`). Il risolutore è compilato: il lavoro pesante lo fa lui. Dà l'orario, oppure
dimostra che non esiste.

**Le incognite**, tutte 0 o 1:
- `x[v, g, h]`: la voce v è nell'ora h del giorno g (nella sua classe);
- `b[k, g, h]`: la classe k in quell'ora ha l'ora buca;
- `c[t, k, g, h]`: il docente t comincia a insegnare nella classe k in quell'ora (nell'ora prima non c'era). Ce n'è
  una serie per ogni coppia (docente, classe) in cui il docente ha almeno una voce;
- `f[t, g]`: il giorno g è il giorno libero del docente t. Ci sono solo per i docenti che non hanno un giorno libero
  preciso.

**Le regole** (le otto del capitolo 2, e la nona se la scuola ha lezioni bloccate), ognuna come somme che devono stare tra due numeri:

| Regola | Come conto |
|---|---|
| Ogni cella ha una cosa sola | per ogni classe e ora: la somma delle x delle voci della classe, più b, fa 1 |
| 1. Le ore | la somma delle sue x nella settimana fa le sue ore |
| 2. Una classe per volta | per ogni docente e ora: la somma delle x delle sue voci è al massimo 1 |
| 3. A scuola | le x di una voce hanno massimo 0 prima dell'ingresso dei suoi docenti, dalla loro uscita in poi (per una coppia: l'ingresso di chi entra dopo, l'uscita di chi esce prima) e nel giorno libero preciso di uno di loro. Giorno libero qualunque: la somma delle f del docente nella settimana fa 1 (ne segna uno solo), e per ogni giorno `(lezioni del giorno) + 5 × f[t, g] ≤ 5`: è la riga delle ore di lezione della regola 6, con f in più. (Una riga per giorno invece di una per ora: sono meno righe, e su 480 casi il risolutore non va peggio: 55 al limite di tempo contro 58.) |
| 4. In una classe | **al massimo 3 ore**: per ogni docente, classe e giorno: la somma delle x è al massimo 3. **Di seguito**: `c[h] ≥ (somma delle x in h) − (somma delle x in h − 1)`, e in un giorno la somma delle c è al massimo 1 |
| 5. Le materie | per ogni docente, sua materia e giorno un'incognita z («quel giorno la insegna»): in ogni ora, la somma delle x delle sue voci di quella materia è al massimo z; e per ogni giorno la somma delle z è al massimo 4. Si scrive solo per i docenti che hanno più di 4 materie. |
| 6. La giornata del docente | **al massimo 5 ore di lezione**: per ogni docente e giorno: la somma delle x delle sue voci è al massimo 5 (per chi ha un giorno libero qualunque, più `5 × f`: vedi la regola 3). **Le ore buche**, tre richieste, per ogni docente e giorno. *Mai più di 1*: per ogni coppia di ore a < b con in mezzo più di 1 ora: `(lezioni in mezzo) ≥ (ore in mezzo − 1) × (lezione in a + lezione in b − 1)`. *Un buco solo con almeno 4 lezioni*: per ogni coppia a < b con almeno un'ora in mezzo: `(lezioni nelle ore fuori da a…b) + 3 × (lezioni in mezzo) ≥ 2 × (lezione in a + lezione in b − 1)`, cioè: se ha lezione in a e in b e in mezzo nessuna, quel giorno deve averne almeno altre due. *Con 5 ore la pausa*: in 5 ore di seguito le lezioni sono al massimo 4. «Lezione in h» è la somma delle x delle voci del docente in quell'ora. Con 6 ore sono 18 righe per docente e giorno; non servono incognite in più. Controllato su tutte le giornate possibili (da 4 a 8 ore): le righe accettano esattamente quelle consentite. |
| 7. La giornata della classe | **le prime ore hanno lezione**: b ha massimo 0 nelle ore obbligatorie. **Dopo la buca solo buche**: `b[h + 1] ≥ b[h]` |
| 8. Le aule | per ogni tipo di aula e ogni ora: la somma delle x delle voci che chiedono quel tipo è al massimo il numero delle aule di quel tipo. Si scrive solo se le classi che hanno voci di quel tipo sono più delle aule. |
| 9. Le lezioni bloccate | per ogni lezione bloccata: la x della sua voce nella sua cella vale 1 (capitolo 25) |

Con le sole regole fisse non c'è niente da rendere massimo o minimo: si cerca una risposta qualunque che rispetti
tutto. Con delle preferenze c'è anche un costo da rendere minimo, con un'incognita «pagata» per ogni giornata che può
non rispettarle (capitoli 22 e 24). Dalla risposta all'orario: in ogni cella la voce la cui x vale 1, altrimenti l'ora buca.

**I passaggi**, nell'ordine (`orario/esatto.py`, uno per funzione): si dà un posto a ogni incognita (prima le x, poi
le b, le c e le f); si scrive una riga per ogni regola; si segnano le incognite che devono valere 0 (regole 3 e
7); si dà
tutto al risolutore; dalla sua risposta si legge l'orario; a ogni lezione si dà la sua aula.

**Le righe, regola per regola** (dal 7 dicembre 2026, richiesta di Alb: prima erano in una funzione sola).
`_Conti.regole` chiama, sempre in quest'ordine, un metodo per regola: `_celle_e_docenti` (ora per ora: una cosa per
cella, dopo la buca, una classe per volta), `_ore_delle_voci` (regola 1), `_in_una_classe` (4), `_materie` (5),
`_entrata_e_uscita` (3, come preferenza), `_lezioni_al_giorno` (6, le ore di lezione, e 3, il giorno libero
qualunque), `_ore_buche` (6), `_aule_bastano` (8), `_bloccate` (9); con `spiega`, in fondo, i divieti come righe
(capitolo 26). Ognuno scrive le sue righe con `_riga(termini, minimo, massimo, richiesta)`. L'ordine non cambia la
risposta ma cambia quanto ci mette il risolutore: per questo non si cambia (dividere la funzione non l'ha cambiato:
tabelle identiche su 1.600 casi e modi). **La tabella** si costruisce alla fine in una volta: i termini di tutte le
righe uno dopo l'altro, e quanti ne ha ogni riga; con numpy diventano la tabella sparsa (indici a 32 bit). Prima ogni
termine si aggiungeva a tre elenchi: su una scuola da 60 classi i conti si scrivevano in 0,53 secondi, adesso in
0,32, e `_buona_partenza` li riscrive a ogni domanda.

Le aule non sono incognite: i conti chiedono solo che in ogni ora bastino. Quale aula tocca a ogni lezione si decide
dopo, ora per ora (passaggio 6): la classe resta nell'aula dove era l'ora prima, se è del tipo giusto e libera;
altrimenti va nella «sua» (tra le aule di quel tipo, quella con il numero della classe, ricominciando da capo se
sono meno delle classi), se è libera; altrimenti nella prima libera. Prima si sistemano tutte le classi che restano
dove erano, poi quelle che trovano libera la loro, poi le altre.

**In due tempi** (per una scuola senza preferenze; con delle preferenze i passi sono quelli del capitolo 24). Le ore
buche dei docenti (regola 6) rendono più lento dimostrare che un caso è impossibile. Per questo il programma chiede
due volte: prima **senza le ore buche dei docenti**: se già così un orario non esiste,
non esiste nemmeno con una richiesta in più, ed è la risposta; se l'orario trovato le rispetta per caso, è la
risposta. Altrimenti chiede da capo **con tutte le regole**, nel tempo che resta.

**Quasi tutti i casi hanno una risposta.** Quanto il risolutore ce la fa dipende molto da quanto sono strette le ore
buche dei docenti. Su 480 casi (semi 0–19, da 3 a 14 classi, senza e con ritardi), con 60 secondi l'uno e il solo
HiGHS:

| Ore buche dei docenti | Trovati | Impossibili | Al limite di tempo |
|---|---|---|---|
| al massimo 2 al giorno | 328 | 148 | 4 |
| al massimo 1 al giorno | 316 | 148 | 16 |
| al massimo 1 al giorno, obbligatoria con 5 ore di lezione | 290 | 151 | 39 |
| nessuna con meno di 4 ore di lezione, al massimo 1 con 4 o 5 (provata il 27 novembre) | 277 | 148 | 55 |

La regola di adesso (nessuna fino a 3 ore, una possibile con 4, obbligatoria con 5) non è stata misurata qui: i
numeri li danno i test su GitHub (capitolo 21), con tutti e due i metodi.

Con i due metodi insieme (capitolo 20) i casi al limite sono meno: inciampano su casi diversi. Per la versione più
stretta sono state provate altre scritture (un'incognita per ogni giornata consentita; le incognite «ha già
cominciato» e «deve ancora finire»; il giorno libero con una riga per ora): nessuna andava meglio.

**Che cosa fa ogni richiesta** (27 novembre 2026, su 128 casi, togliendone una alla volta; misurato con le ore buche
nella versione stretta e prima che ogni docente avesse un giorno libero). Le regole non si
contraddicono: 87 casi su 128 hanno un orario che le rispetta tutte. E nessuna è di troppo: tolta una richiesta, tra
gli orari trovati quelli che la violano sono: l'ingresso, 62 su 125; l'uscita, 22 su 88; il giorno libero, 88 su 89;
le 3 ore in una classe, 88 su 88; le 3 classi al giorno, 51 su 87; le 5 ore al giorno, 46 su 87; le ore buche dei
docenti, 88 su 88; le prime ore con lezione, 85 su 90; le aule, 40 su 85. (Misure fatte quando la regola 5 era «3
classi al giorno».) L'unica che le altre garantiscono già è
«dopo un'ora buca la classe non ha più lezione», e solo nelle scuole dove le ore non obbligatorie sono al più una
per giorno (come nei casi casuali: 5 obbligatorie su 6): lì l'unica ora buca possibile è l'ultima.

**Come ragiona il risolutore**, in breve. Prima tira tutte le conseguenze obbligate delle regole (chi ha tante ore
quanti posti è fisso; e così via, a catena). Poi fa finta che le risposte possano essere «a metà»: così il problema
diventa un sistema di conti normale, che si risolve tutto insieme; se nemmeno a metà esiste una risposta, il caso è
impossibile. Dove restano risposte a metà ne sceglie una, prova 1 e poi 0, e ricomincia. La differenza con una
ricerca che riempie le celle in ordine è che guarda tutte le regole di tutta la settimana insieme.

**Gli esiti**: «trovato», «impossibile» (dimostrato: un orario non esiste), «limite di tempo» (non ha finito nei
secondi che aveva: non si sa).

**Quanto è affidabile.** È stato confrontato, su 1.032 casi (semi 0–19 e 20–39 con 3–14 classi, semi 0–5 con 20–25
classi, senza e con ritardi), con la ricerca in C che c'era prima (capitolo 18), a cui si davano 2 milioni di nodi:
nessuna contraddizione. Tutti i 707 casi in cui la ricerca trovava un orario li trova anche lui; tutti i 288 che la
ricerca dichiarava impossibili li dichiara impossibili anche lui; e decide tutti i 37 che la ricerca lasciava al
limite: 33 hanno un orario, 4 sono impossibili. Ogni suo orario passa la verifica. Tempo per caso: mediana 0,2
secondi, massimo 19; un caso da 60 classi circa 1 secondo. Il tempo cambia molto da un caso all'altro, e anche con
l'ordine in cui sono scritti i conti.

**Che cosa non dà.** Non c'è un percorso da rivedere passo per passo. Perché un caso è impossibile lo cerca a parte,
con altre domande allo stesso risolutore (`esatto.spiega`, capitolo 26).

## 6. La verifica dell'orario trovato

Quando il programma trova un orario lo ricontrolla subito una parte che **non usa niente del metodo**: legge solo la
scuola e le celle, e controlla da capo le otto regole del capitolo 2 (nove se la scuola ha lezioni bloccate). Per ogni regola dice se è rispettata e, se no,
il primo punto in cui non lo è (per esempio «Ven 10: Zelda è in C01 e in C03»). Nello stato finisce sotto
`verifica`; il sito la mostra in un riquadro. Un orario che non passa la verifica è un errore del programma, e nei
test su GitHub è un allarme.

Come guarda: un giorno alla volta, e dentro il giorno un'ora alla volta e una classe alla volta. Quello che riguarda
una cella (prime ore, ora buca, ingresso e uscita, giorno libero preciso, una classe per volta, voce della classe
giusta, l'aula) si controlla lì; quello che riguarda la giornata di un docente (le ore in una classe e se sono di
seguito, le materie, le ore di lezione, le ore buche) alla fine di ogni giorno; il giorno libero qualunque e le ore di
ogni voce alla fine.

Le regole compaiono nel risultato nell'ordine del capitolo 2, da 1 a 8 (e la 9 se la scuola ha lezioni bloccate). Di
una regola che chiede più cose si scrive il primo punto, qualunque delle sue richieste riguardi. Con delle preferenze,
quelle non rendono l'orario non valido: la verifica le conta a parte, in `preferenze` (capitolo 24).

La verifica è la stessa che c'era nel programma in C: le due sono state confrontate su 372 orari, 10 validi e 362
rovinati apposta in vari modi, e danno lo stesso risultato regola per regola, con le stesse frasi.

## 7. I comandi

```
python3 -m orario genera SEME CLASSI
python3 -m orario risolvi CASO [--stato FILE] [--tempo SECONDI]
python3 -m orario verifica CASO < ORARIO
```

| Comando | Che cosa fa |
|---|---|
| `genera` | Scrive su stdout un caso casuale (capitolo 4), sempre con alcuni docenti che entrano tardi. |
| `risolvi` | Cerca un orario per il caso e scrive lo stato (capitolo 8): su stdout alla fine, oppure in FILE, subito «in corso» e poi il risultato; il file si scrive a parte (`FILE.tmp`) e poi si rinomina, così chi legge trova sempre un file intero. `--tempo`: i secondi a disposizione (300 se non c'è). |
| `verifica` | Ricontrolla un orario fatto da altri: su stdin un numero per cella (la voce; −1: ora buca), nell'ordine delle celle, e poi un altro numero per cella (l'aula; −1: ora buca). Scrive `{"orario": [...], "aule": [...], "verifica": {...}}`. |

Escono con 0, o con 2 (e una riga su stderr) se il comando non va, il caso non si legge o non si genera, o quello che
arriva a `verifica` non è un orario di quel caso.

## 8. Lo stato (JSON)

```
{"in_corso": 0 | 1,                    1 finché i metodi non hanno finito tutti
 "esito": "in corso" | "trovato" | "impossibile" | "limite di tempo" | "contraddizione",
 "risolto_da": "highs" | "cpsat",       chi ha dato per primo una risposta certa (se c'è)
 "secondi": S,                          quando è arrivata quella risposta (se non c'è: quando hanno finito tutti)
 "celle": C,
 "scuola": {...},                       come nel capitolo 2
 "trovato_a": S, "trovato_da": metodo,  quando è arrivato il primo orario valido, e di chi
 "costo": N, "fuori": F, "giornate": M, "ottimo": true | false,
                                        con delle preferenze (capitoli 22 e 24): il costo dell'orario (le
                                        giornate fuori da una preferenza, pesate), quante sono, su quante
                                        giornate di lezione, e se è dimostrato che meno non si può
 "metodi": {"highs": {"esito", "secondi", "verificato", "costo", "ottimo", "partito_da"}, "cpsat": {...}},
                                        capitolo 20 («partito_da»: "highs" se CP-SAT è ripartito da un suo orario)
 "orario": [voce | -1, ...],            solo con «trovato»: un numero per cella
 "aule": [aula | -1, ...],              solo con «trovato»: l'aula di ogni cella
 "verifica": {"ok": 0 | 1, "controlli": [[regola, 0 | 1, dove], ...]},   solo con «trovato»
 "perche": {"modi": [[richiesta, ...], ...], "sicuro": true | false, "secondi": S}}
                                        solo con «impossibile»: che cosa cambiare (capitolo 26); «in corso»
                                        mentre lo cerca
```

## 9. Il sito: com'è fatto

- Python con Flask; server waitress (4 fili) se c'è, altrimenti quello di Flask. Niente login.
- Le scuole, le prove e le scelte della notte stanno in un **database** Postgres se c'è il suo indirizzo, altrimenti
  in file JSON nella **cartella di lavoro** (capitolo 27). La cartella di lavoro (`sito/lavoro/`, o quella della
  variabile `SITO_LAVORO`) serve comunque: token di GitHub, indirizzo del database, lavoro della prova che gira. I
  file JSON si scrivono a parte e poi si rinominano.
- Il sito genera i casi da solo (chiamando `orario.genera`) e lancia `python3 -m orario risolvi` in un processo a
  parte, che scrive lo stato in un file: così il sito resta libero e la prova si può fermare.
- Gira **una prova alla volta**. I test su GitHub non girano qui: li esegue GitHub (capitoli 12 e 21).
- Aspetto: fondo rosa cipria, testo prugna, un accento rosa lampone e il lilla; titoli con le grazie, il nome del
  sito in corsivo; tasti a pillola. In cima a ogni pagina il nome («Orario scolastico») e due schede: «Scuole» e
  «Test» (dal 29 novembre 2026, richiesta di Alb: la scheda «Prove» sui casi casuali non c'è più; un caso
  casuale è una scuola generata a caso, e l'orario in tempo reale si fa dalla pagina di ogni scuola). I messaggi (errori, conferme) compaiono sotto, in un riquadro.
- I numeri sono scritti all'italiana (punti per le migliaia).

La cartella di lavoro:

```
github_token                    il token di GitHub, una riga: serve a cambiare i casi dei test su GitHub dal sito
database_url                    l'indirizzo del database, una riga (oppure la variabile DATABASE_URL); se manca, i
                                file qui sotto
in_corso/<numero>/caso.txt      la prova che gira: il caso, come lo legge il programma...
in_corso/<numero>/stato.json    ...e lo stato, che il programma riscrive a ogni novità; finita la prova va
                                nell'archivio e la cartella sparisce
--- solo senza database:
prove/<numero>/info.json        di che scuola si tratta (numero e nome), il tempo, quando è partita, se è stata
                                fermata
prove/<numero>/caso.txt         il caso
prove/<numero>/stato.json       lo stato finale
scuole/<numero>.json            una scuola: numero, nome, quando è stata modificata, i dati
notte.json                      le scuole di cui fare l'orario stanotte
```

(La cartella `notti/`, dei giri che fino al 29 novembre 2026 si facevano su questo computer, non si usa più.
All'avvio il sito butta le prove che non sono di una scuola: quelle della vecchia scheda «Prove».)

## 10. Le prove: l'orario di una scuola in tempo reale

Una **prova** è una ricerca dell'orario di una scuola, fatta dal sito e mostrata mentre va. (Fino al 29 novembre 2026
c'era una pagina «Prove», all'indirizzo `/`, dove si provava un caso casuale scrivendo seme e classi: ora `/` porta
alle scuole, e un caso casuale si prova creando una scuola generata a caso: capitolo 19.)

- Si avvia dalla pagina della scuola, con **Fai l'orario** (spento se una prova sta girando): si salvano i dati, se
  non hanno problemi si scrive il caso, si lancia il programma con 300 secondi, e si passa alla pagina della prova.
  Il numero di una prova è il più alto esistente più uno.
- In fondo alla pagina della scuola, **Gli orari fatti**: le sue prove dalla più recente, con numero (collegamento),
  quando è partita, esito (etichetta colorata; «non valido» se l'orario non passa la verifica; le giornate di docente
  fuori dalle preferenze), il tempo del primo orario, e «Elimina» (chiede conferma; non per la prova che
  gira).
- Nell'elenco delle scuole, la colonna **Ultimo orario**: l'esito dell'ultima prova, che porta alla sua pagina.
- Eliminare una scuola elimina anche le sue prove.
- **Fai l'orario stanotte** (30 novembre 2026, richiesta di Alb; `sito/notte.py`). Sotto «Fai l'orario», un tasto
  mette la scuola tra quelle della notte: dalle 23 alle 6 il sito fa partire per ognuna, una dopo l'altra, una prova
  con **2 ore** di tempo (o i secondi della variabile `SITO_TEMPO_NOTTE`) invece dei 5 minuti di giorno. Vale per
  una notte sola (la scuola esce dall'elenco quando la sua prova parte) e con i dati salvati in quel momento; «Non
  farlo» la toglie. Un orologio guarda ogni mezzo minuto se è notte, se c'è una scuola in elenco e se nessuna prova
  sta girando. Una scuola scelta a notte già cominciata parte subito. La prova è come le altre: si ferma prima se
  arriva all'orario migliore possibile, si può fermare a mano, e tra «Gli orari fatti» è segnata «di notte».
  L'elenco sta in `notte.json`, nella cartella di lavoro. (È la strada in regola per dare più tempo a una scuola
  difficile: farlo sulle macchine di GitHub sarebbe contro le sue condizioni d'uso.)
- **Stampa l'orario** (stessa data; `/prova/N/stampa`). Dalla pagina di una prova che ha un orario: un foglio per
  classe (in ogni casella la materia, chi la insegna, l'aula) e uno per docente (la classe, la materia e con chi,
  l'aula; in cima le sue ore la settimana), con le ore in riga e i giorni in colonna. Due caselle scelgono se
  stampare le classi, i docenti o tutti e due; «Stampa» apre la finestra di stampa del browser, da cui si salva
  anche in PDF. Sulla carta ogni foglio è una pagina, senza menu né tasti.

Gli esiti che una prova può mostrare: quelli del programma («in corso», «trovato», «impossibile», «limite di
tempo»), più «fermata» (fermata a mano) e «interrotta» (il sito si è riavviato mentre girava, o il programma non è
partito, per esempio perché manca scipy).

## 11. La pagina di una prova (`/prova/N`)

Dall'alto in basso.

- «← nome della scuola: i dati e le altre prove»; il titolo «nome della scuola: prova N»; l'esito (etichetta), il
  tempo e quando è partita.
- I tasti: **Ferma** (solo mentre gira) e **Rifai** (una prova nuova con i dati che la scuola ha adesso).
- Un messaggio quando un orario non c'è: «Un orario non esiste: il programma lo dimostra…» per «impossibile»; che
  non si sa, per «limite di tempo»; che cosa è successo, per «fermata» e «interrotta». Con «impossibile», sotto,
  **che cosa lo rende impossibile** (capitolo 26).
- Il riquadro della **verifica**, quando l'orario c'è: «verificato» o «non valido», le regole fisse (otto, nove con
  lezioni bloccate) con ✓ o ✗ e, per quelle non rispettate, dove; e le preferenze, con quante giornate non le
  rispettano (capitoli 22 e 24).
- **L'orario**, con due tasti per scegliere come guardarlo (lo stesso orario; si parte da «Per classe»):
  - **Per classe**: una riga per classe. In una cella tre righe: la materia; chi la insegna (in due: docente e
    codocente, separati da una virgola); più chiara, l'aula. «–» per l'ora buca.
  - **Per docente**: una riga per docente. In una cella tre righe: la classe dove insegna e, se sono in due, «con» e
    il nome dell'altro; la materia; più chiara, l'aula. Vuota se è libero; grigie le ore in cui non è a scuola
    (prima dell'ingresso, dall'uscita in poi, nel suo giorno libero preciso).

  In tutti e due una colonna per ogni ora della settimana, raggruppate per giorno; la colonna dei nomi resta ferma
  mentre si scorre di lato; tutte le celle larghe uguali. Anche i giorni e le ore restano in
  vista, in cima alla finestra, mentre si scorre in giù (una copia dell'intestazione, messa sopra quella vera e
  spostata di lato insieme alla tabella). Per spostare la tabella di lato c'è una **barra sempre
  visibile** (13 dicembre 2026, richiesta di Alb): sta sotto la tabella e, finché il fondo della tabella è più in
  basso della finestra, resta attaccata in fondo alla finestra. Si trascina o si tocca nel punto voluto; non c'è se la
  tabella si vede tutta. È disegnata dalla pagina, perché quella del browser su Mac e iPad sparisce da sola.
- **Il caso** (tre sezioni chiuse): le classi con le loro ore e le loro lezioni (materia, docenti, ore); i docenti
  con le ore, quando sono a scuola (solo se non è «sempre»: «dalle 10», «fino alle 12», «libero Ven» per chi ha un giorno
  libero preciso), le materie e le classi; le aule con il tipo e le materie che lo chiedono.
  Nelle prove fatte prima che ci fossero materie e aule queste mancano, e la sezione delle aule non si vede.

Mentre la prova gira la pagina chiede lo stato ogni secondo.

## 12. La pagina «Test» (`/test`)

(Si chiamava «Test notturni» finché i test partivano ogni notte. Dal 30 novembre 2026, richiesta di Alb, anche i
nomi sono cambiati: `sito/test.py`, `prove/casi.py`, `prove/casi.json`, `.github/workflows/test.yml`, il ramo
`test-risultati`, l'indirizzo `/test`. Il vecchio indirizzo `/notturni` porta a quello nuovo, e finché GitHub non ha
pubblicato nel ramo nuovo il sito legge i risultati dal ramo di prima, `notturni-risultati`.)

Dal 29 novembre 2026 (richiesta di Alb) i test su GitHub non li esegue più il computer del sito: li esegue GitHub
(capitolo 21). Partono una volta alla settimana, a ogni modifica del programma, e quando lo si chiede da qui.
La pagina **cambia i casi** che GitHub esegue, **avvia** un'esecuzione, e **mostra i risultati** dell'ultima:
i test delle regole (capitolo 23) e i casi. (`sito/test.py`, `sito/github.py`.)

- **Su GitHub.** Una riga sull'ultima esecuzione: quando, con quanti secondi per caso, su quale commit del
  programma (collegamento), e il collegamento al riepilogo su GitHub. «Ogni caso ha al massimo N secondi» (da 1 a
  3600) e «Salva». **Esegui adesso su GitHub**: chiede a GitHub di rifare subito tutti i test (la durata
  massima è scritta sopra la griglia dei casi).
- **I cambiamenti.** I test delle regole che hanno cambiato esito, e i casi che rispetto alla volta prima hanno un esito diverso, oppure lo stesso esito con un
  orario che ha più o meno giornate fuori dalla preferenza: seme, classi, prima, adesso (verde se è
  migliorato, rosso se è peggiorato). Si vedono dalla seconda esecuzione. Non c'è più la «presa visione»: il
  confronto è sempre con la volta prima.
- **Le regole.** Una tabella con gli undici test delle regole (capitolo 23): il nome, l'esito «superato» o «fallito»,
  per ogni metodo in quanti orari è d'accordo con la verifica, e il confronto con la volta prima.
- **I casi, per classe e per seme** (dal 12 dicembre 2026, richiesta di Alb; prima un elenco, una riga per caso). Una
  griglia: una riga per ogni numero di classi che ha almeno un caso, una colonna per seme, da 0 a 39. I limiti sono
  **40 semi** (da 0 a 39) e **70 classi** (da 1 a 70): `SEMI` e `MAX_CLASSI` in `sito/test.py`. In una casella: le
  giornate fuori dalle preferenze (verde se zero, gialla se no, sottolineata se è il minimo), ✕ impossibile, ? nessuna
  risposta in tempo, ! da controllare (orario non valido, o i metodi si contraddicono), – non ancora eseguito; vuota e
  tratteggiata se il caso non c'è.
  - Due moduli aggiungono una riga o una colonna intera: **un numero di classi con tutti i semi** (40 casi) e **un seme
    con tutte le classi** (70 casi). Quelli che ci sono già non si ripetono; se ci sono tutti, non si fa nessun commit.
  - Si sceglie una casella con un clic, o tutta una riga o una colonna dal suo numero. Delle caselle scelte, sotto la
    griglia: «Aggiungi» per quelle senza caso, «Togli» per quelle con un caso (chiede conferma), e i dettagli: esito,
    tempo del primo orario, HiGHS, CP-SAT («da HiGHS» nei casi della staffetta) e «rispetto alla volta prima».
  - Sopra: i casi per esito, quanti orari rispettano anche le preferenze e quante giornate restano fuori in tutto, in
    quanti casi ogni metodo ha dato una risposta certa, e quanto dura al massimo un'esecuzione (casi × secondi, diviso
    le quattro macchine). Oltre 280 minuti la pagina avvisa: GitHub ferma ogni macchina a 300 minuti, e i risultati si
    perderebbero. La griglia intera (2800 casi) con 30 secondi per caso ne chiede 350.

**Dove stanno i casi.** Nel file `prove/casi.json` del repository, ramo `main`:
`{"tempo": secondi per caso, "casi": [[seme, classi], ...]}` (una riga per seme). Fino al 7 dicembre 2026 un caso
era `[seme, classi, ritardi 0 | 1]`: nei risultati scritti prima (e in un file dei casi scritto prima) un caso con 1
è lo stesso caso di adesso, uno con 0 non si guarda più (`_caso` in `sito/test.py`, `caso` in `prove/casi.py`); così
il confronto con la volta prima funziona anche a cavallo del cambiamento. È il file che GitHub
legge a ogni esecuzione. Ogni cambiamento fatto dalla pagina (casi aggiunti, casi tolti, il tempo) è **un commit in `main`**
fatto dal sito, con il messaggio «Test: … dal sito»: GitHub lo usa dall'esecuzione dopo (un cambiamento
ai casi non ne fa partire una: per quello c'è «Esegui adesso»). Il sito rilegge
sempre il file da GitHub prima di riscriverlo.

**Il token.** Per scrivere serve un token di GitHub: la variabile `GITHUB_TOKEN`, oppure una riga nel file
`github_token` della cartella di lavoro (capitolo 16 per come farlo). Senza token la pagina mostra tutto ma i tasti
che cambiano i casi sono spenti, e lo dice. Leggere non chiede il token: il repository è pubblico.

**Dove stanno i risultati.** GitHub, finita l'esecuzione, li pubblica nel ramo `test-risultati` (fatto solo di
questi file, riscritto ogni volta): `risultati.json` (`{"quando", "commit", "esecuzione", "tempo", "righe"}`: le
righe sono quelle di `prove/casi.py`, una per caso; dentro c'è anche `"regole"`, il risultato di
`prove/regole.py`), `prima.json` (quello della volta prima) e `riepilogo.md`.
Il sito li legge da lì e li tiene in memoria due minuti. Se GitHub non si raggiunge la pagina lo dice.

## 13. Tutti gli indirizzi del sito

| Indirizzo | Metodo | Che cosa fa |
|---|---|---|
| `/` | GET | Porta a `/scuole`. |
| `/scuole` | GET | L'elenco delle scuole e il modulo per crearne una. |
| `/scuole/nuova` | POST | Crea una scuola (nome, partenza: `vuota` o `casuale`; con `casuale` anche seme e classi). |
| `/scuola/N` | GET | La pagina di una scuola: i dati e gli orari fatti. |
| `/scuola/N/salva` | POST | Salva: il corpo è JSON `{"nome", "dati"}`; risponde `{"problemi": [...]}`, o 400 con `{"errore"}`. |
| `/scuola/N/orario` | POST | Fa partire una prova con i dati salvati (se non hanno problemi). |
| `/scuola/N/elimina` | POST | Elimina la scuola e le sue prove. |
| `/prova/N` | GET | La pagina di una prova. |
| `/prova/N/stato.json` | GET | Lo stato (capitolo 8), più `gira`. |
| `/prova/N/elimina` | POST | Elimina la prova, e torna alla sua scuola. |
| `/prova/N/stampa` | GET | L'orario della prova da stampare: un foglio per classe e uno per docente. |
| `/scuola/N/notte` | POST | Mette la scuola tra quelle di cui fare l'orario stanotte (con `togli`: la toglie). |
| `/prova/N/blocca` | POST | Blocca nella scuola le lezioni di alcune celle dell'orario: corpo JSON `{"celle": [...]}`; risponde `{"bloccate", "problemi"}` (capitolo 25). |
| `/scuole/copia` | GET | Il file con tutte le scuole, da scaricare (capitolo 27). |
| `/scuole/carica` | POST | Aggiunge come scuole nuove quelle di un file di copia (`file`). |
| `/ferma` | POST | Ferma la prova che gira. |
| `/test` | GET | La pagina dei test su GitHub. |
| `/test/aggiungi` | POST | Aggiunge casi: `classi` (con tutti i semi), o `seme` (con tutte le classi), o `casi` («seme-classi», separati da virgole). Un commit su GitHub. |
| `/test/togli` | POST | Toglie casi (`casi`: «seme-classi», separati da virgole): un commit su GitHub. |
| `/test/impostazioni` | POST | Il tempo di ogni caso (secondi): un commit su GitHub. |
| `/test/esegui` | POST | Chiede a GitHub di eseguire i test adesso. |

## 14. I limiti e i numeri fissi, in un posto solo

| Che cosa | Valore |
|---|---|
| Giorni, ore al giorno, classi, docenti, voci (massimi) | 7, 10, 120, 250, 4000 |
| Materie, aule (massimi) | 60, 300 |
| Lunghezza di un nome | al massimo 47 byte |
| Ore di un docente in una classe in un giorno | al massimo 3, di seguito |
| Materie di un docente in un giorno | al massimo 4 (fino al 30 novembre 2026: al massimo 3 classi) |
| Laboratori e palestre dei casi casuali | uno ogni 24 ore di lezione la settimana che li chiedono |
| Ore buche di un docente in un giorno | fino a 3 ore di lezione nessuna; con 4, nessuna o una; con 5, esattamente una |
| Ore di lezione di un docente in un giorno | al massimo 5 |
| Ore buche come preferenza | tassativo solo il tetto: al massimo 2 in un giorno |
| Peso di una preferenza | da 1 a 5 (se la scuola non lo dice: 1) |
| Ingresso e uscita di un docente | entra al più tardi alla terza ora; esce al più presto dalla penultima |
| Casi casuali | 6 giorni × 6 ore, 5 obbligatorie; 30–36 ore per classe; lezioni da 1 a 6 ore; 5–24 ore per docente; sempre alcuni docenti in ritardo, che entrano al più alla terza ora |
| Tentativi del generatore | 20.000 |
| Classi di un caso casuale | in pratica fino a circa 70; da 84 in su mai |
| Tempo di una prova | 300 secondi (o quelli della variabile `SITO_TEMPO`) |
| Tempo di una scuola fatta di notte | 2 ore (o i secondi della variabile `SITO_TEMPO_NOTTE`), dalle 23 alle 6 |
| Tempo di un caso dei test su GitHub | da 1 a 3600 secondi (in partenza 30) |
| Casi dei test aggiunti per volta | al massimo 2000 |
| Aggiornamento delle pagine | prova: ogni 1 s, mentre gira; la pagina dei test non si aggiorna da sola (i test li fa GitHub) |
| Risposte di GitHub tenute in memoria dal sito | 120 secondi |
| Altre variabili del sito | `SITO_LAVORO` (la cartella dei dati), `SITO_SEGRETO` (la chiave dei messaggi tra una pagina e l'altra; se manca, una a caso a ogni avvio), `SITO_REPO` (il repository: `bertox94/orario`), `SITO_GITHUB_API` e `SITO_GITHUB_RAW` (gli indirizzi di GitHub: servono solo a provare il sito con un GitHub finto) |

Il programma non ha un limite di «nodi»: l'unico limite è il tempo.

## 15. La prova automatica e le verifiche da rifare dopo una modifica

`python3 prove/prova.py` genera **53 casi** e ne cerca l'orario, con 10 secondi l'uno: semi da 0 a 11 × classi 3, 5,
8, 12, più (37, 3), (4, 7), (1, 14), (2, 20), (3, 30). (Fino al 7 dicembre 2026 erano 54: semi da 0 a 5 senza e con
ritardi, più (10, 3) e gli altri, con (2, 20) senza.) Di ognuno confronta con `prove/attesi.json` tre cose: l'impronta del caso generato (i primi 12 caratteri dello
SHA-256 del testo: se cambia, è cambiato il generatore), l'esito, e se l'orario passa la verifica. «Limite di tempo»
non è una risposta (dipende dal computer): un caso che finisce al limite, nella prova o nei risultati attesi, si
confronta solo per l'impronta, e alla fine si dice quanti sono. I tempi non si confrontano. Con `--aggiorna`
riscrive il file: solo dopo una modifica voluta.

Dopo ogni modifica al programma:
1. `prove/prova.py` deve dire «tutto come atteso» (ci mette qualche minuto).
2. Se si tocca `genera.py`: i casi non devono cambiare (le impronte in `attesi.json`), a meno che non sia voluto. Se
   è voluto, cambiano tutti i casi di tutti i semi, e i risultati dei test su GitHub non sono più confrontabili.
3. Se si tocca `esatto.py`: ogni orario trovato deve passare la verifica, e nessun caso deve passare da «trovato» a
   «impossibile» o il contrario (sono risposte certe: una delle due sarebbe sbagliata). Va rifatto su tanti casi,
   non solo sui 53.
4. Se si tocca `verifica.py`: deve continuare a riconoscere gli orari rovinati (scambiare due celle, mettere una
   buca, una voce di un'altra classe…), regola per regola.
5. Se cambia una regola: va scritta nei due metodi (`esatto.py` e `cpsat.py`) e nella verifica, e `python3
   prove/regole.py` (capitolo 23) non deve trovare disaccordi (se gli orari giusti di
   `prove/regole_orari.json` non lo sono più, prima `python3 prove/regole.py --crea-orari`).

## 16. Installazione e avvio

Servono Python 3 e i pacchetti di `sito/requirements.txt`: flask, waitress, scipy, ortools, psycopg. Non serve un
compilatore. Senza ortools il programma va lo stesso, con il solo HiGHS (CP-SAT risulta «non installato»).
psycopg serve solo con il database (capitolo 27).

```
pip install -r sito/requirements.txt
python3 -m sito avvia --porta 8000                  # solo su questo computer
python3 -m sito avvia --host 0.0.0.0 --porta 8000   # visibile da tutta la rete locale (Raspberry)
```

A mano, senza il sito: `python3 -m orario genera 10 3 > caso.txt`, poi `python3 -m orario risolvi caso.txt`.

Sul Raspberry (`family@192.168.1.5`, servizio `orario-sito`, repository in `~/orario`, ambiente Python in
`~/orario-venv`), per aggiornare:
`cd ~/orario && git pull && ~/orario-venv/bin/pip install -r sito/requirements.txt && sudo systemctl restart orario-sito`,
poi Ctrl+F5 nel browser.

**Il token di GitHub**, per cambiare dal sito i casi dei test e avviarli (capitolo 12). Si fa una volta sola:
1. su GitHub: Settings → Developer settings → Personal access tokens → Fine-grained tokens → Generate new token;
   «Only select repositories»: `orario`; Repository permissions → **Contents: Read and write** (per cambiare i casi) e **Actions: Read and write** (per
   «Esegui adesso»); si copia il token;
2. sul Raspberry: `echo 'IL_TOKEN' > ~/orario/sito/lavoro/github_token && chmod 600 ~/orario/sito/lavoro/github_token`.
Non serve riavviare. Il file sta nella cartella di lavoro, che non fa parte del repository: il token non va mai in
un commit.

## 17. I file del repository

```
orario/__init__.py               che cos'è il programma
orario/scuola.py                 la scuola, le regole, i limiti di grandezza, la lettura di un caso
orario/genera.py                 il generatore dei casi casuali
orario/nomi.py                   i nomi dei docenti dei casi casuali
orario/esatto.py                 il primo metodo (HiGHS): il caso scritto come conti, e la sua soluzione
orario/cpsat.py                  il secondo metodo (CP-SAT di OR-Tools)
orario/insieme.py                i due metodi insieme, ognuno in un processo suo
orario/verifica.py               la verifica dell'orario trovato
orario/__main__.py               i comandi
sito/__main__.py                 l'avvio del sito
sito/app.py                      le pagine e gli indirizzi
sito/prove.py                    le prove: l'orario di una scuola in tempo reale
sito/notte.py                    le scuole di cui fare l'orario di notte, con più tempo
sito/scuole.py                   le scuole scritte a mano
sito/test.py                     i test su GitHub: i casi e i risultati di GitHub
sito/github.py                   leggere e scrivere su GitHub il file dei casi, leggere i risultati
sito/programma.py                generare un caso e lanciare il programma
sito/archivio.py                 dove stanno scuole, prove e notte: il database Postgres, o i file JSON
sito/templates/                  base, scuole, scuola, prova, stampa, test, errore (HTML, con il loro JavaScript)
sito/requirements.txt            i pacchetti Python del sito e del programma (pip install -r)
sito/static/stile.css            lo stile
prove/prova.py, attesi.json      la prova automatica
prove/casi.py                    i test su GitHub (li lancia GitHub)
prove/casi.json                  i casi dei test su GitHub e i secondi per caso (li cambia il sito)
prove/regole.py                  i test delle regole: orari giusti e rovinati, giudicati in tre modi (capitolo 23)
prove/regole_orari.json          gli orari giusti, fissi, da cui partono i test delle regole (capitolo 23)
.github/workflows/test.yml       quando e come GitHub li lancia
LEGGIMI.md                       la presentazione breve
DESCRIZIONE.md                   questo documento
CLAUDE.md                        le regole di lavoro su questo repository
bf_search/                       SQL di Alb, a parte
```

## 18. Che cosa c'era prima, e dov'è

Fino al 26 novembre 2026 il programma era in C e faceva l'orario con una **ricerca**: riempiva le celle un'ora alla
volta, la classe con meno scelte per prima, e tornava indietro quando un controllo non passava (sette controlli, da A
a G). Il sito registrava ogni passo e lo faceva rivedere: l'orario a ogni passo, il controllo che non passava con i
pezzi del suo conto e le celle colorate, i ritorni indietro contati per cella e per colpevole, il profilo della
ricerca, la possibilità di continuarla o di cambiare una scelta a mano.

Con il limite di 2 milioni di nodi la ricerca risolveva 707 casi su 1.032 e ne lasciava 37 senza risposta; il metodo
di adesso li decide tutti (capitolo 5). Per questo, su richiesta di Alb, `main` è passato al metodo esatto e tutto il
resto è stato riscritto in Python.

Dove sono le versioni di prima:

| Ramo | Che cosa c'è |
|---|---|
| `stabile/2026-11-26` | L'ultima versione con la ricerca in C: tutto quello che è descritto qui sopra, più il metodo esatto accanto. Ha il suo `DESCRIZIONE.md` completo. |
| `stabile/2026-11-21` | La ricerca in C com'era il 21 novembre. |
| `stabile/2026-11-18` e precedenti | Il programma ancora prima: un'altra ricerca in C, con le «potature», e il sito con Postgres. |

## 19. Le scuole scritte a mano: le pagine «Scuole»

Il sito tiene i dati delle scuole e ne fa fare l'orario. Una scuola si scrive a mano oppure si genera a caso (un
caso casuale: seme e classi) e poi, se si vuole, si cambia.

**I dati di una scuola** (`sito/scuole.py`; una riga della tabella `scuole`, o un file JSON per scuola), con i
nomi scritti per esteso:

```
{"giorni": [nomi], "ore": [nomi], "obbligatorie": N,
 "materie": [[nome, tipo di aula], ...], "aule": [[nome, tipo], ...],
 "ore_buche", "entrata", "uscita": "preferenza" | "obbligo", "pesi": {...},   come nel capitolo 2
 "docenti": [[nome, ingresso, uscita, giorno libero, vincoli], ...],
 "lezioni": [[classe, materia, docente, codocente o "", ore], ...],
 "bloccate": [[classe, giorno, ora, materia, docente, codocente o ""], ...]}
```

Ingresso e uscita sono indici di ore; il giorno libero è il nome di un giorno o `qualunque`; i vincoli sono scritti
come nel file del caso (`""`, `entrata`, `uscita`, `entrata+uscita`). Le classi non
hanno un elenco: sono quelle che compaiono nelle lezioni.

**Una scuola a caso è sempre quella del seme scritto** (dal 12 dicembre 2026, richiesta di Alb). Il sito la crea così
come esce dal generatore, senza controllarla: può anche non avere nessun orario, e lo dice «Fai l'orario» (che, se non
esiste, spiega perché: capitolo 26). Prima il sito passava da solo al seme dopo quando la scuola non andava: dal 30
novembre chiedeva a HiGHS se un orario esiste, dal 7 dicembre faceva dei conti a occhio (`scuola.controlli_immediati`,
tolta).

**L'elenco** (`/scuole`). Un modulo per una scuola nuova: il nome (se manca: «Scuola N») e da che cosa si parte: una
scuola vuota (sei giorni da Lun a Sab, sei ore da 08 a 13, 5 prime ore con lezione, nient'altro) oppure un caso
casuale (seme e classi: i suoi dati diventano quelli della scuola). Sotto, le scuole dalla più recente: nome
(collegamento), classi, docenti, lezioni, quando è stata modificata, «Elimina» (chiede conferma).

**La pagina di una scuola** (`/scuola/N`). In alto il nome (un campo), **Salva**, **Fai l'orario**, e lo stato
(«Modifiche non salvate.», «Salvato.»). Sotto, se i dati hanno problemi, il loro elenco. Poi cinque tasti che
scelgono la sezione, una alla volta (si parte da «Docenti»):

- **Docenti**: una riga per docente: nome; «Entra» (dalle…, fino alla terza ora) e, se entra dopo la prima, la casella
  «è un vincolo»; «Esce» (dopo le…, dalla penultima ora, oppure «alla fine») e, se esce prima della fine, «è un
  vincolo» (capitolo 24); «Giorno libero» (uno qualunque, o un giorno: ogni docente ne ha uno); le sue ore di lezione, contate dalle lezioni. Se le
  ore sono più di quelle che può fare, `min(uscita − ingresso, 5) × (giorni − 1)`, si vedono come «22 su 20».
- **Lezioni**: in cima la scelta della classe (o tutte) e le ore della classe scelta, con un avviso se non stanno tra
  `prime ore × giorni` e `ore × giorni`. Una riga per lezione: classe (un campo: scrivendo un nome nuovo nasce una
  classe), materia, docente, codocente (o «–»), ore.
- **Materie**: nome e tipo di aula. **Aule**: nome e tipo. Il tipo è un campo libero che suggerisce i tipi già
  scritti e i tre soliti (normale, laboratorio, palestra).
- **Settimana**: i giorni e le ore, con i nomi separati da virgole, e le prime ore con lezione.
- **Regole** (29 novembre 2026, richiesta di Alb): le regole che l'orario di questa scuola deve rispettare, scritte
  in parole con i suoi numeri, in due elenchi: le **regole fisse** e le **preferenze**. Sotto, «Fissa o
  preferenza»: per l'ora di entrata, l'ora di uscita e le ore buche dei docenti la scelta «una preferenza / una
  regola fissa» e, per una preferenza, il suo peso da 1 a 5 (capitolo 24); cambiando la scelta la regola passa da un
  elenco all'altro. Qui non si modifica altro.

Ogni sezione ha «Aggiungi…» in fondo e «Togli» su ogni riga. Cambiare il nome di un docente o di una materia lo
cambia anche nelle lezioni; togliere un docente o una materia che ha lezioni toglie anche quelle, dopo una conferma.
Se cambiano le ore, chi usciva alla fine esce ancora alla fine; un giorno libero che non c'è più diventa «uno qualunque».

La pagina tiene i dati e li manda tutti insieme con «Salva». Si salva sempre, anche con i dati incompleti. «Fai
l'orario» prima salva, e fa partire una prova solo se non ci sono problemi. Lasciando la pagina con modifiche non
salvate il browser chiede conferma.

**I problemi** (al massimo 30 per volta), con parole: manca un giorno o un'ora; un nome vuoto o ripetuto; una
materia che chiede un tipo di aula che non c'è; l'uscita non dopo l'entrata; un'entrata dopo la terza ora o
un'uscita prima della penultima; un giorno libero che non è un giorno; una lezione senza classe, materia o docente,
con il codocente uguale al docente, o con meno di un'ora; nessuna lezione; una lezione bloccata che non va (capitolo
25). Se di questi non ce n'è nessuno il programma prova a leggere il caso (capitolo 3), e l'eventuale rifiuto
(i limiti di grandezza) è l'ultimo problema.

**Dall'elenco all'orario**: i dati si scrivono come file di un caso (capitolo 3) e parte una prova come le altre
(capitoli 10 e 11); in `info.json` c'è `{"scuola": N, "nome": ...}` al posto di seme e classi.

## 20. I due metodi insieme: HiGHS e CP-SAT

Dal 27 novembre 2026 (richiesta di Alb) l'orario lo cercano due metodi, nello stesso momento.

- **HiGHS** (`orario/esatto.py`, capitolo 5): fa i conti su tutta la settimana insieme.
- **CP-SAT** (`orario/cpsat.py`), il risolutore di OR-Tools: è una ricerca che fissa delle scelte, ne tira le
  conseguenze e, quando arriva a una contraddizione, ricava quali poche scelte l'hanno causata e non le rifà più
  insieme. Le regole sono le stesse (otto, nove con lezioni bloccate), scritte in modo più diretto: «esattamente uno» (la cella), «al massimo
  uno» (il docente in un'ora), «se questo allora quello» (dopo la buca), e la giornata del docente come **tabella**:
  l'elenco delle giornate consentite (con 6 ore: al massimo 5 lezioni; nessuna ora buca fino a 3 lezioni, al massimo una con 4, la pausa con 5), e la sua deve essere una di
  quelle. Le incognite che non possono valere 1 (prima dell'ingresso, dopo l'uscita, nel giorno libero preciso, l'ora
  buca nelle prime ore) non vengono nemmeno create. Quanti processori usa: per una scuola senza preferenze fino a
  quattro, lasciandone uno a HiGHS (`cpsat.py`: i processori meno uno, al massimo 4); per una scuola con delle
  preferenze 4 (o tutti, se sono meno: `insieme.py`), perché lì HiGHS dà solo gli orari di partenza e poi si ferma
  (capitolo 24).

**Perché tutti e due.** Nessuno dei due è meglio dell'altro in tutto, e inciampano su casi diversi. Sui 480 casi
(semi 0–19, da 3 a 14 classi), con 60 secondi: HiGHS risponde in 476 (misurato su una macchina più veloce del
Raspberry), CP-SAT in 472 (misurato sul Raspberry), almeno uno dei due in 479. Nessuna risposta dell'uno contraddice
l'altro, e ogni orario passa la verifica.

**Come girano** (`orario/insieme.py`). Un processo per metodo, ognuno con tutto il tempo. Basta che uno dia una
risposta certa («trovato» o «impossibile») e il caso è deciso; l'altro continua fino alla sua risposta o al suo
tempo, così di ogni caso si vede sempre come sono andati tutti e due. Con `--stato FILE` lo stato si riscrive a ogni
risposta: la prima si vede subito, e `in_corso` resta 1 finché non hanno finito entrambi. Ogni orario trovato si
ricontrolla con la verifica, di chiunque sia; nello stato va il primo valido (con delle preferenze, poi, ogni
orario valido che costa meno: capitolo 22).

Per ogni metodo nello stato: `esito` («in corso», «trovato», «impossibile», «limite di tempo», «non installato» se
manca il suo pacchetto, «fermato» se l'altro aveva già l'orario migliore possibile, «errore: …»), `secondi` (da
quando sono partiti), `verificato` (se ha trovato un orario) e, con delle preferenze, `costo`, `ottimo` e
`partito_da` (capitoli 22 e 24).

**L'esito del caso**: «trovato» se uno ha trovato; «impossibile» se uno lo ha dimostrato; «limite di tempo» se
nessuno ha risposto; **«contraddizione»** se uno ha trovato un orario valido e l'altro dice che non esiste: uno dei
due sbaglia, ed è un allarme.

**Nel sito.** Nella pagina di una prova, sotto l'esito, una riga per metodo: esito, tempo, e «ha risposto per
primo». Nei test su GitHub due colonne in più, HiGHS e CP-SAT, con esito e tempo di ognuno, e in alto il conto: in
quanti casi ognuno ha dato una risposta certa, e in quanti è stato l'unico. Una contraddizione va tra gli allarmi,
anche se è il primo risultato del caso. «Ferma» chiude tutti e due i processi.

**La prova automatica** (`prove/prova.py`) usa i due metodi insieme e alla fine dice in quanti casi ognuno ha dato
una risposta certa (o che non è installato).

Come è stato provato: CP-SAT sul Raspberry, dal ramo `prova/cp-sat` (480 casi). Il modello, con un finto risolutore
che controlla solo le regole: su 3.600 orari rovinati dice la stessa cosa della verifica. Il girare insieme (prima
risposta, contraddizione, arresto), con un finto OR-Tools a cui risponde HiGHS.

## 21. I test su GitHub

Una volta alla settimana (dal 29 novembre 2026, richiesta di Alb: il programma non cambia più ogni giorno; prima
ogni notte), a ogni modifica del programma in `main` e quando lo si chiede, i test girano sulle macchine di GitHub (GitHub Actions: gratis per i repository
pubblici), anche a Raspberry spento. (Dal 27 novembre 2026, richiesta di Alb; dal 29 novembre sono gli unici: il
Raspberry non ne fa più, e la pagina del sito cambia i casi di GitHub e ne mostra i risultati: capitolo 12.)

**Che cosa fa** (`.github/workflows/test.yml`, che su GitHub si chiama «Test»). Ogni lunedì all'1:23 UTC; a ogni
push in `main` che tocca `orario/`, `prove/casi.py`, `prove/regole.py`, `prove/regole_orari.json` o il workflow (non quando il sito cambia
solo i casi); dal tasto «Esegui adesso su GitHub» del sito; o a mano dal tasto «Run workflow» della scheda
«Actions». Una macchina fa i test delle regole (capitolo 23); quattro macchine installano scipy e ortools e fanno girare ognuna un quarto dei casi; una
quinta mette insieme i risultati, scrive il riepilogo e pubblica i risultati per il sito nel ramo
`test-risultati`. I casi e i secondi per caso sono quelli di `prove/casi.json` (in partenza: semi 0–19,
classi 3–14, senza e con ritardi, cioè 480 casi, 30 secondi l'uno; dal 7 dicembre 2026 solo i 240 che erano «con
ritardi», perché i casi «senza» non ci sono più; dalla stessa sera, su richiesta di Alb, anche i semi 20–39: semi
0–39 × classi 3–14, cioè 480 casi, 30 secondi l'uno). Lanciando a mano si possono scrivere semi,
classi e secondi: allora fa quelli, come prova, e non pubblica i risultati.

**Lo script** (`prove/casi.py`). Per ogni caso lancia i due metodi insieme (`orario/insieme.py`) e tiene:
l'esito, i secondi, chi ha risposto per primo, se l'orario passa la verifica e, per ogni metodo, esito, secondi e
verifica. `--parti N --parte I` prende un caso ogni N, partendo dall'I-esimo. `--riepilogo FILE…` mette insieme i
risultati e scrive in Markdown: quanti casi per esito; per ogni metodo in quanti casi ha dato una risposta certa, in
quanti è stato l'unico, quanti ne ha lasciati al limite e i secondi in tutto; gli allarmi; i casi senza risposta; i
casi in cui ha risposto uno solo dei due; e, con le ore buche come preferenza, quanto costano gli orari e chi dei due
trova il migliore (capitolo 22).

**Dove si legge.** Nella scheda «Actions» del repository, aprendo l'ultima esecuzione di «Test»: il
riepilogo è nella pagina, e in fondo si scaricano `risultati.json` e `riepilogo.md`.

**Gli allarmi.** Un orario che non passa la verifica, o i due metodi che si contraddicono: l'esecuzione risulta
fallita, e GitHub avvisa per posta.

GitHub sospende le esecuzioni a orario dopo 60 giorni senza attività nel repository: basta riattivarle dalla scheda
«Actions».

## 22. Le ore buche dei docenti come preferenza

Dal 29 novembre 2026 (richiesta di Alb) la regola sulle ore buche dei docenti (la seconda parte della regola 6:
nessuna fino a 3 ore di lezione nel giorno, una possibile con 4, una obbligatoria con 5) può valere in due modi. Lo
dice la scuola (`ore_buche` nel file del caso e nella scuola; nella pagina dei dati, sezione «Regole»); se non lo
dice, è una preferenza. I casi casuali sono quindi tutti a preferenza.

- **Obbligo**: come prima. Un orario che non la rispetta non vale.
- **Preferenza**: resta tassativo solo un tetto, **mai più di 2 ore buche in un giorno** (`TETTO_BUCHE`), oltre al
  massimo di 5 ore di lezione. Ogni giornata di un docente che non rispetta la regola si può fare, ma «costa» 1: il
  **costo** di un orario è il numero di queste giornate, e si cerca l'orario che costa meno. Un orario a costo zero
  rispetta la regola per intero.

**Perché.** Come obbligo, questa regola lasciava senza risposta 61 casi su 480 (con 60 secondi e i due metodi
insieme). Come preferenza un orario c'è quasi sempre, e si sa quante giornate sono fuori regola e quali.

**Che cosa cambia nei risultati.** «Trovato» ha in più il costo, le giornate di lezione in tutto, e `ottimo`: è
dimostrato che meno di così non si può (lo è sempre a costo zero). «Impossibile» vuol dire che non reggono le regole
tassative. La verifica controlla le tassative, e a parte elenca le giornate fuori regola (`preferenze`: quante, su
quante, e le prime 30 in parole: «Rossi, Mar: 3 ore di lezione, 2 ore buche»); queste non rendono l'orario non
valido.

**Come lo cercano i due metodi.** Com'era il 29 novembre (HiGHS in tre tempi, con una minimizzazione sua; un solo
orario passato a CP-SAT; i metodi che continuavano fino alla fine del tempo) non vale più: come lavorano adesso è
nel capitolo 24 («I ruoli dei due metodi», «La staffetta, completata»). In breve: HiGHS dà il primo orario con le
sole regole tassative e poi, a domande sì/no, orari di partenza sempre migliori; CP-SAT riparte da quelli e rende
minimo il costo (nella sua tabella delle giornate consentite c'è una colonna in più, quanto costa la giornata, e
per le altre preferenze un'incognita «pagata» per docente e giorno); quando è dimostrato che meglio non si può, chi
sta ancora cercando si ferma.

**Insieme** (`insieme.py`). Un metodo può mandare un orario prima di aver finito. Nello stato va sempre l'orario
valido che costa meno tra quelli arrivati; `secondi` e `risolto_da` sono del primo orario arrivato. Un caso che non
arriva a costo zero, e di cui nessuno dimostra il minimo, usa tutto il tempo.

**Nel sito.**
- *Pagina della prova*: sotto l'esito una frase («8 giornate di docente su 40 non rispettano la regola sulle ore
  buche», e se è dimostrato il minimo, se i metodi stanno ancora cercando, o se il tempo è finito); nella riga di
  ogni metodo il suo costo; nel riquadro della verifica l'elenco delle giornate fuori regola. L'orario si vede al
  primo che arriva e si ridisegna quando ne arriva uno migliore. **«Ferma» tiene l'orario che c'è**: la prova resta
  «trovato», e si dice che la ricerca è stata fermata. Finché una prova sta migliorando, non se ne può avviare
  un'altra.
- *Regole fisse e preferenze, ben distinte* (29 novembre 2026, richiesta di Alb). Nel riquadro della verifica due
  gruppi: «Regole fisse» (✓ o ✗ per ognuna, scritte con i numeri della scuola: «al massimo 3 ore, di seguito») e
  «Preferenze» (la regola sulle ore buche in parole, e in quante giornate non è rispettata; sotto, quali). I nomi
  delle regole li scrive `verifica.regole(scuola)`. Sotto l'esito il tempo dice che cosa misura («primo orario dopo
  1,4 s»), e la frase del costo comincia da «Rispettate tutte le regole fisse». Nella pagina dei test su GitHub un
  paragrafo dice con quali regole girano i casi; accanto a CP-SAT «da HiGHS» segna i casi della staffetta, contati
  anche in alto. I messaggi che si leggono (verifica, errori dei dati) sono scritti con gli accenti.
- *Elenco delle prove*: accanto a «trovato», le giornate fuori regola.
- *Test*: accanto a «trovato» e a ogni metodo il costo, con ★ se è il minimo; in alto, in quanti casi ha
  l'orario migliore l'uno, l'altro, o sono pari. Il costo non entra nei cambiamenti: cambia da una volta all'altra.
- *Pagina dei dati di una scuola*, sezione «Regole»: l'elenco delle regole fisse e delle preferenze, e la scelta
  «una preferenza / una regola fissa» (dal 30 novembre anche per entrata e uscita, con i pesi: capitolo 24).

**Sui tempi.** HiGHS, a rendere minimo un costo, è lento (per questo non lo fa più, se CP-SAT c'è): le misure
sono nel capitolo 24.

Come è stato provato: il modello di CP-SAT, nei due modi, con il finto risolutore (3.600 orari rovinati: come la
verifica, e le giornate pagate sono quelle fuori regola); HiGHS nei due modi su casi veri; i due metodi insieme, con
l'orario intermedio, con il finto OR-Tools; le pagine nel browser.

## 23. I test delle regole

(29 novembre 2026, richiesta di Alb.) Controllano che le regole funzionino: che un orario giusto sia accettato e uno
sbagliato rifiutato. Li fa `prove/regole.py`, su GitHub insieme ai casi (capitolo 21); il risultato si legge nella
pagina «Test» del sito (capitolo 12) e nel riepilogo dell'esecuzione.

**L'idea.** Le regole (otto, e la nona sulle lezioni bloccate) sono scritte tre volte, in tre modi che non hanno niente in comune: nella verifica
(`verifica.py`: il controllo diretto, cella per cella), nei conti di HiGHS (`esatto.py`: somme tra due numeri) e nel
modello di CP-SAT (`cpsat.py`: «esattamente uno», implicazioni, tabelle). Se una delle tre scritture fosse sbagliata
(una regola dimenticata, o troppo stretta), le altre due non sarebbero d'accordo con lei. Il test cerca quel
disaccordo.

**Che cosa fa**, per ognuna di 9 scuole casuali (da 3 a 13 classi, `SCUOLE` in `prove/regole.py`; fino al 7 dicembre 2026 sette erano senza ritardi, da allora
sono gli stessi semi e classi, con i ritardi; fino al 10 dicembre erano 10, con anche seme 0 e 11 classi, che con le
regole fisse e 2 materie al giorno non ha un orario; quattro con le ore buche, l'entrata e l'uscita come obbligo,
cioè con tutte le regole fisse, cinque come preferenza):
1. prende il suo orario giusto da `prove/regole_orari.json` (vedi sotto);
2. ne fa 5.000 rovinati a caso (due lezioni della stessa classe scambiate; una lezione tolta; un'altra lezione della
   stessa classe; una lezione di un'altra classe; da una a tre di queste modifiche), e la verifica dice di ognuno
   quali regole viola;
3. ne sceglie alcuni: fino a 6 rimasti giusti; per ogni regola fino a 6 che violano **solo quella**; fino a 12 che
   ne violano diverse. Quelli che violano una sola regola sono i più utili: chi li rifiuta lo fa proprio per quella
   regola. (Senza questa scelta il test non si accorgerebbe di una regola scritta male: un orario rovinato a caso
   viola quasi sempre più regole, e verrebbe rifiutato comunque. Provato sbagliando apposta nei conti di HiGHS «3
   classi al giorno» in «4»: con la scelta, il test dà l'allarme.)
4. ogni orario scelto lo fa giudicare ai due metodi: `esatto.accetta` e `cpsat.accetta` fissano le incognite
   dell'orario (le x e le b) ai suoi valori e chiedono al risolutore se il resto si può completare. Devono dire come
   la verifica;
5. con le ore buche come preferenza, per gli orari giusti i tre devono contare lo stesso numero di giornate fuori
   dalla preferenza.

**Gli orari giusti sono fissi** (10 dicembre 2026, richiesta di Alb: i casi di test devono essere statici e
precisi). Fino ad allora il test chiedeva a HiGHS un orario per ogni scuola, con 30 secondi: se non arrivava, la
scuola si saltava, e quante scuole venivano provate dipendeva dalla macchina e dalla versione di scipy (sul Mac con
Python 3.9 e scipy 1.13 erano 3 su 10, su GitHub 9). Adesso `prove/regole_orari.json` tiene, per ogni scuola di
`SCUOLE`, il seme, le classi, il modo (`obbligo` o `preferenza`), l'orario giusto (la lista `orario`, come in uno
stato: una lezione o -1 per ogni cella) e le lezioni bloccate (`[lezione, giorno, ora]`, scelte a caso tra le celle
di quell'orario, con `random.Random(7)`). Durante il test nessun risolutore cerca un orario: la verifica controlla
solo che ogni orario del file sia ancora giusto, e se non lo è (è cambiata una regola o il generatore) il test si
ferma e dice di rifare il file. Il file si rifà con `python3 prove/regole.py --crea-orari`: è l'unico momento in cui il
test usa HiGHS (120 secondi a scuola, senza cercare il migliore); se una scuola non ha un orario il file non viene
scritto. Rifatto due volte dà lo stesso file, byte per byte. Gli orari rovinati vengono da quelli giusti con
`random.Random(7)`: sono sempre gli stessi.

**Gli allarmi**: un disaccordo, oppure una regola per cui non si è trovato nemmeno un orario che viola solo lei
(non è stata messa alla prova). L'esecuzione risulta fallita.

**Nella pagina** sono undici test come gli altri, senza una sezione a parte (richiesta di Alb): «un orario giusto è
accettato», «rifiutato chi viola …» per ognuna delle nove regole, «stesso conto della preferenza». Un test è
«superato» se ogni metodo è d'accordo con la verifica su tutti i suoi orari (e, per una regola, se c'è almeno un
orario che viola solo lei).

**Il risultato** (dentro `risultati.json`, alla voce `regole`): `{"metodi", "scuole", "orari", "giusti": {"orari", per metodo: accettati},
"regole": [{"regola", "orari", "solo", per metodo: rifiutati}, ...], "preferenza": {"orari", per metodo: stesso
conto}, "diversi": [i disaccordi, in parole]}`.

Misurato il 10 dicembre 2026 sul Mac di Alb, con HiGHS e il vero CP-SAT, con gli orari fissi: 9 scuole, 513 orari
scelti, nessun disaccordo; lo stesso, orario per orario, con Python 3.12 (scipy 1.18) e con Python 3.9 (scipy 1.13).

## 24. Le regole che una scuola può avere come preferenza

(30 novembre 2026, richiesta di Alb.) Tre regole si possono avere come **fisse** o come **preferenze**, scuola per
scuola (sezione «Regole» della pagina della scuola, «Fissa o preferenza»; nel file del caso le righe `entrata`,
`uscita` e `ore_buche`). (Per qualche ora, il 30 novembre, lo è stata anche la regola 5 sulle materie: su richiesta
di Alb è tornata sempre fissa.) Se non si dice niente sono preferenze, quindi lo sono in tutti i casi casuali.

| Regola | Voce | Come fissa | Come preferenza |
|---|---|---|---|
| 3. L'ora di entrata dei docenti | `entrata` | prima della sua entrata un docente non ha lezione | può averla: ogni giornata in cui succede costa 1 |
| 3. L'ora di uscita dei docenti | `uscita` | dalla sua uscita in poi un docente non ha lezione | può averla: ogni giornata in cui succede costa 1 |
| 6. Le ore buche dei docenti (capitolo 22) | `ore_buche` | un orario che la viola non vale | tassativo solo il tetto di 2 al giorno |

**Il costo** di un orario sono le giornate di docente che non rispettano una preferenza, ognuna con il **peso** di
quella preferenza (`scuola.costo`; una giornata che ne viola due conta per tutte e due).

**I pesi** (30 novembre 2026, richiesta di Alb). Ogni preferenza ha un peso da 1 a 5 (`PESO_MASSIMO`), in partenza
1, scelto scuola per scuola: nella sezione «Regole», accanto alla preferenza; nel file del caso la riga
`peso REGOLA N` (REGOLA: `ore_buche`, `entrata`, `uscita`); nella scuola `"pesi"`. Con peso 3, una giornata che
non rispetta quella preferenza conta come tre con peso 1. Nello stato `costo` è il totale pesato (quello che si
rende minimo) e `fuori` il numero delle giornate; la pagina della prova li dice tutti e due quando sono diversi.

**I vincoli di un docente** (stessa data, richiesta di Alb). Quando l'entrata (o l'uscita) è una preferenza per la
scuola, per un singolo docente può essere un obbligo: chi arriva da un'altra scuola, chi deve andare via. Nella
sezione «Docenti», accanto all'ora di entrata e a quella di uscita, la casella «è un vincolo» (c'è solo se entra
dopo la prima ora, o esce prima della fine). Nel file del caso è un campo in più della riga del docente
(`entrata`, `uscita` o `entrata+uscita`); nella scuola il quinto elemento del docente (`ENTRATA_FISSA` = 1,
`USCITA_FISSA` = 2, sommati). `scuola.fissa(scuola, regola, t)` dice se per quel docente è un obbligo. Per lui la
verifica la controlla tra le regole fisse, e non entra nel costo. Si cerca l'orario che costa meno; a costo zero rispetta
anche tutte le preferenze. Tutto il resto del capitolo 22 (la staffetta, «ottimo», le pagine) vale per il costo così
contato; come lo cercano i due metodi è in «I ruoli dei due metodi», qui sotto. CP-SAT ha un'incognita «pagata» per
docente e giorno per ogni preferenza.

**La staffetta, completata** (30 novembre 2026, richiesta di Alb). Due cose in più rispetto al capitolo 22:
- ogni orario di HiGHS che costa meno di quello che CP-SAT ha in mano gli viene passato, non solo il primo: CP-SAT
  si ferma e riparte da quello (`cpsat.risolvi`, che tiene sempre il migliore orario trovato). In pratica HiGHS
  manda due orari, il primo e quello finale: mentre cerca non ne dà altri;
- quando c'è un orario di cui è dimostrato che meglio non si può (costa zero, oppure un metodo ha dimostrato il
  minimo), il metodo che sta ancora cercando viene fermato: il suo esito è «fermato», e la prova finisce subito
  invece di usare tutto il tempo. Nei conteggi dei test «fermato» non è una risposta certa di quel metodo.

**I ruoli dei due metodi** (30 novembre 2026, richiesta di Alb: «il miglior modo per farli lavorare insieme»). Le
misure hanno mostrato che HiGHS risponde in fretta alle domande sì/no («esiste un orario con queste regole?»: mezzo
secondo, anche per dire di no) ma non riesce a rendere minimo un costo (48 giornate fuori dopo 40 secondi, senza
scendere), e che CP-SAT fatica a trovare il primo orario ma lo migliora bene, meglio se parte da uno buono. Quindi:
1. **HiGHS apre**: l'orario con le sole regole fisse, o la dimostrazione che non esiste;
2. **HiGHS prepara la partenza, a domande sì/no** (`esatto._buona_partenza`): tiene un insieme di docenti
   «obbligati» (per loro ore buche, entrata e uscita valgono come obblighi), all'inizio vuoto; prova ad aggiungere un
   gruppo: se l'orario esiste il gruppo entra, se no si divide a metà e si riprova con le due metà. Il primo gruppo
   sono tutti: se va bene l'orario rispetta tutto. Funziona perché togliere un obbligo non rende mai impossibile un
   orario; non dà per forza l'insieme più grande, quindi prima vengono i docenti che hanno meno giornate fuori. Ogni
   orario migliore va subito a CP-SAT (la staffetta).
   **Il tempo di una domanda** (11 dicembre 2026, richiesta di Alb). Ogni domanda ha `esatto.PRIMA_DOMANDA` = 1
   secondo. Una domanda di un gruppo che non risponde in tempo vale un no (il gruppo si divide a metà); un docente
   solo che non risponde in tempo non è un no dimostrato: si rimette da parte, e quando la coda è finita, se resta
   tempo, si riprova con il doppio (2 secondi, poi 4…; `esatto.RIPROVA`). Un «impossibile» dimostrato resta un no.
   Fino ad allora ogni domanda aveva un trentesimo del tempo della prova, almeno 4 secondi, e senza riprova. Misurato
   sul Mac su 24 casi (30 secondi): un sì arriva sempre entro mezzo secondo e un no dimostrato entro un secondo, ma il
   94% del tempo di HiGHS andava in domande che scadevano senza risposta. Su 100 casi (semi 0–24 con 4, 7, 10 e 13
   classi, 30 secondi): con il solo HiGHS il costo totale della partenza scende da 2.584 a 2.487 (−3,8%: 11 casi
   meglio, nessuno peggio; con mezzo secondo uguale); con HiGHS e CP-SAT insieme il costo finale scende da 1.507 a
   1.479 (−1,9%, quasi tutto in due casi da 13 classi: negli altri è la variabilità di CP-SAT). Le domande ripetute,
   da sole con 4 secondi, non cambiavano niente: la coda non finiva mai. (Provata lo stesso giorno, e lasciata da
   parte su richiesta di Alb: una preferenza per docente e regola, o per docente, regola e giorno, a giri dalle più
   facili alle più difficili; con il solo HiGHS la partenza costava il 13–18% in meno.);
3. **CP-SAT chiude**, con tutti i processori (fino a 4): riparte dagli orari di HiGHS e li migliora per il tempo che
   resta. HiGHS, finite le domande, si ferma. Se CP-SAT non è installato, HiGHS continua con la sua minimizzazione.

Misurato qui con il solo HiGHS su 50 casi con ritardi (25 secondi): il primo orario costa in media 76 giornate
fuori, dopo le domande 30 (14 casi a zero); con l'ordine «prima chi ha meno giornate fuori» due casi provati scendono
da 54 a 11 e da 93 a 10. Quanto ne ricava CP-SAT lo misurano i test su GitHub.

**La verifica** dà in `preferenze`: `fuori` (quante giornate non rispettano una preferenza), `costo` (le stesse,
pesate), `giornate` (su quante giornate di lezione), ed `elenco`, una voce per preferenza con la regola in parole, il
peso, quante giornate non la rispettano e le prime 30. La pagina della prova mostra una riga per
preferenza.

**L'entrata al più tardi alla terza ora** (30 novembre 2026, richiesta di Alb). Un docente entra al più tardi alla
terza ora (`INGRESSO_MASSIMO`, indice 2): un caso con un'entrata più tarda non si legge, nella pagina della scuola
le entrate dopo la terza ora non si possono scegliere (una scuola salvata prima che ne ha una lo segnala tra i
problemi), e il generatore non fa più entrare nessuno alla quarta ora. I casi casuali «con ritardi» sono quindi
cambiati tutti; quelli senza ritardi no.

**L'uscita al più presto dalla penultima ora** (stessa data, richiesta di Alb). Un docente può mancare nelle ultime
due ore della giornata, non prima (`USCITA_IN_ANTICIPO` = 2: con sei ore l'uscita è «dopo le 11», «dopo le 12» o
«alla fine»). Un caso con un'uscita più presto non si legge, e nella pagina della scuola non si può scegliere. Il
generatore faceva già così (uscita dopo la quarta o la quinta ora), quindi i casi casuali non cambiano per questo.

**L'ora di entrata come preferenza.** È nata da una misura: dei 147 casi casuali dimostrati impossibili, 144
diventano possibili togliendo le entrate in ritardo, mentre allentare le altre regole fisse non serve quasi a niente
(giorno libero qualunque: 0; 6 ore di lezione al giorno: 0; tetto di 3 ore buche: 0; prime ore con lezione 3 invece
di 5: 4; 4 ore in una classe: 2; nessuna uscita in anticipo: 2). Come preferenza un orario esiste quasi sempre, e
si vede a chi e in quali giorni si chiede di venire prima: nella vista «Per docente» dell'orario quelle lezioni sono
gialle. Lo stesso vale per l'ora di uscita (chiesta da Alb subito dopo): come preferenza un docente può avere
lezione anche dopo, e costa allo stesso modo. Il giorno libero resta fisso. Nei conti di HiGHS e nel modello di CP-SAT c'è un'incognita
«pagata» per docente e giorno, che vale 1 se quel giorno ha una lezione prima della sua entrata (e un'altra per
l'uscita). Per una scuola vera
in cui l'ora di entrata è un vincolo per tutti si sceglie «una regola fissa», che vale per tutti i docenti della
scuola insieme; per un solo docente (uno che arriva da un'altra scuola) basta «è un vincolo» (qui sopra).

HiGHS, a ridurre questo costo, è lento (seme 1, 5 classi, con ritardi: 63 giornate fuori dopo 20 secondi): il primo
orario lo fa senza guardare l'entrata. Quanto lo migliora CP-SAT lo misurano i test su GitHub.

**La regola 5 nuova.** «Al massimo 4 materie al giorno» ha preso il posto di «al massimo 3 classi al giorno», ed è
sempre fissa. Lega molto meno: nei casi casuali solo un docente su trenta ha più di quattro materie. Tolta la regola delle 3 classi,
gli orari si trovano molto più in fretta: il caso seme 1, 5 classi, senza ritardi, che con le 3 classi restava a 22
giornate fuori dalla preferenza dopo 30 secondi, ora arriva a zero in mezzo secondo. I risultati dei test cambiano
tutti con questo commit.

**Nei test delle regole** (capitolo 23) le scuole provate «come obbligo» hanno tutte le regole fisse, e il
massimo di materie abbassato da 4 a 2, così che la regola stringa e un orario rovinato la possa violare. Tra i modi
di rovinare un orario ce n'è uno fatto per lei: scambiare due lezioni della stessa classe e dello stesso docente ma
di materie diverse (cambia solo quali materie il docente insegna in quei giorni). Misurato qui con HiGHS: 570
orari, 21 violano la regola delle materie (14 solo quella), nessun disaccordo.


## 25. Le lezioni bloccate a mano

(7 dicembre 2026, richiesta di Alb.) Un orario vero non si accetta mai così com'è: si ritocca. Una **lezione
bloccata** è un'ora di una lezione che la scuola mette a mano in una cella precisa (una classe, un giorno, un'ora);
il programma fa il resto dell'orario intorno.

- Nel caso: la riga `blocca CLASSE GIORNO ORA MATERIA DOCENTE [CODOCENTE]` (capitolo 3). Nella scuola del programma:
  `"bloccate": [[voce, giorno, ora], ...]`, in ordine.
- È la **regola 9**: nei conti di HiGHS una riga «la x di quella voce in quella cella vale 1»; in CP-SAT la x vale
  1 (se la x non esiste, perché lì i suoi docenti non possono esserci, il caso è impossibile); nella verifica ogni
  lezione bloccata deve essere nella sua cella, e se non lo è si dice dove e quale doveva esserci. Nella verifica la
  regola 9 compare solo se la scuola ha delle lezioni bloccate. È anche nei test delle regole (capitolo 23): in ogni
  scuola provata si bloccano 8 lezioni dell'orario giusto, e gli orari rovinati che ne spostano una la violano.
- Nella pagina della scuola, la sezione **Lezioni bloccate**: una riga per lezione bloccata, con la classe, il giorno,
  l'ora e la lezione (tra quelle della classe: materia, docente, codocente). Cambiando classe la lezione si sceglie
  di nuovo. Rinominando un docente o una materia il nome cambia anche qui; togliendoli, se ne vanno anche le loro
  lezioni bloccate. I problemi dei dati dicono se una lezione bloccata non è più una lezione della classe, se il
  giorno o l'ora non ci sono più, se in una cella ce ne sono due, se di una lezione ne sono bloccate più delle sue ore.
- Dalla pagina di una prova finita, con un orario valido: **Blocca delle lezioni**. L'orario passa alla vista per
  classe; ogni clic su una lezione la sceglie (sfondo lilla) o la toglie; **Blocca nella scuola (N)** le aggiunge alle
  lezioni bloccate della scuola (`/prova/N/blocca`; una già bloccata nella stessa cella si sostituisce). Con
  «Rifai» la prova nuova le tiene dove sono. Nella vista per classe le lezioni bloccate hanno il bordo lilla.

## 26. Perché un orario è impossibile

(7 dicembre 2026, richiesta di Alb.) Quando un orario non esiste, il programma cerca che cosa lo rende impossibile:
le **richieste** della scuola che, cambiate insieme, lo rendono possibile (`esatto.spiega`).

- Le richieste sono quelle che si cambiano nei dati (`SI_CAMBIANO`): le ore di una lezione; l'entrata, l'uscita e il
  giorno libero di un docente (preciso o «uno qualunque»); le prime ore con lezione di una classe; le aule di un
  tipo; una lezione bloccata; le ore buche di un docente, quando sono un obbligo. Le altre regole (una cosa per
  cella, un docente in una classe per volta, al massimo 5 ore al giorno, 4 materie, 3 ore di seguito in una
  classe...) restano sempre: non si cambiano dalla pagina.
- Come: i conti di HiGHS con le sole regole tassative, ma ogni richiesta ha un'incognita «rinuncia» che, se vale 1,
  la toglie (una riga che fa parte di una richiesta diventa due, una per il minimo e una per il massimo, ognuna con
  la rinuncia moltiplicata per la distanza che la somma può avere da lì; le incognite vietate dalla regola 3 e dalle
  prime ore diventano righe «al massimo quanto la rinuncia»). Senza la spiegazione i conti sono esattamente quelli
  di sempre. Poi solo domande sì/no, in cui HiGHS è veloce (rendere minimo il numero delle rinunce, provato, era
  lento e dava risposte con molte richieste di troppo):
  1. per qualche secondo (un sesto del tempo, almeno 5) si cerca un orario con poche rinunce; le richieste che
     rispetta si tengono, le altre sono i candidati;
  2. si rimette un candidato alla volta (prima le lezioni bloccate, poi giorni liberi, entrate, uscite, ore buche,
     aule, prime ore, per ultime le ore delle lezioni): se un orario c'è ancora, resta rimesso. Quelli che restano
     tolti sono un **modo**: rimettendone uno qualunque l'orario torna impossibile;
  3. altri modi, fino a tre: da capo, chiedendo che almeno una richiesta di ogni modo già trovato resti. Si tengono
     i modi corti (al massimo il doppio del più corto, o 2).
  Una domanda senza risposta nel suo tempo vale un no (la richiesta resta tolta) e il risultato non è «sicuro».
- Lo fa il comando `risolvi` dopo «impossibile», con un terzo del tempo della prova (tra 30 e 120 secondi): intanto
  lo stato ha `"perche": "in corso"`, poi `{"modi", "sicuro", "secondi"}`.
- Nella pagina della prova, sotto «Un orario non esiste…»: «Cerco che cosa lo rende impossibile…», poi **Che cosa lo
  rende impossibile**: «Basta cambiare questa richiesta» (o «insieme queste richieste»), oppure, con più modi, «Basta
  una di queste cose», con le richieste in parole («le 15 ore di Storia con Bardack in C01», «il giorno libero di
  Zelda (Ven)», «la lezione bloccata di Diritto con Bardack in C03, Mar alle 10»...).
- Provato qui su casi resi impossibili: una lezione con 12 ore in più (trova quella lezione, in 35 secondi); due
  lezioni bloccate dello stesso docente alla stessa ora in due classi (trova le due lezioni bloccate, come due modi,
  in 25 secondi).

## 27. Il database e la copia delle scuole

(7 dicembre 2026, richiesta di Alb: «usa un database, per esempio qualche Postgres free online».)

**Il database.** Se il sito trova l'indirizzo di un database Postgres (la variabile `DATABASE_URL`, oppure il file
`database_url` nella cartella di lavoro, una riga), le scuole, le prove e le scelte della notte stanno lì; se no in
file, come prima (`sito/archivio.py`: il resto del sito non sa quale dei due). Le tabelle si creano da sole:

```
scuole (numero integer primary key, nome text, modificata double precision, dati jsonb)
prove  (numero integer primary key, scuola integer, info jsonb, caso text, stato jsonb)     indice su (scuola, numero)
notte  (posizione integer, scuola integer)
```

- `dati`, `info` e `stato` sono gli stessi JSON di prima (capitoli 19, 10 e 8). Nelle liste delle prove (la pagina
  di una scuola, l'elenco delle scuole) si legge lo stato senza orario, aule e scuola, che sono la parte grossa.
- La prova che gira lavora sempre in file (`in_corso/<numero>/`: il programma è un processo a parte e scrive lì);
  finito il processo lo stato va nel database e la cartella sparisce. Lo fa la pagina della prova quando la guarda,
  e l'orologio della notte ogni mezzo minuto (di notte nessuno guarda), e il sito all'avvio.
- Una connessione sola (psycopg 3), usata da un filo per volta; se cade (un database in rete che si addormenta) se ne
  apre un'altra e si riprova una volta. Se il database non risponde, le pagine dicono «Il database non risponde» (o
  che ha rifiutato la richiesta) invece di un errore del server; il sito parte lo stesso.
- L'elenco delle scuole della notte il sito lo tiene anche in memoria: l'orologio lo guarda ogni mezzo minuto, e un
  database in rete non va svegliato ogni mezzo minuto.
- Per portare nel database quello che c'è nei file: `python3 -m sito importa` (scuole e prove con un numero che nel
  database non c'è ancora; la notte solo se nel database è vuota). I file restano dove sono.

**Quale database.** Va bene un Postgres qualunque. Quello consigliato (7 dicembre 2026, scelta di Alb) è un
**Postgres sul Raspberry**, accanto al sito: niente account e niente limiti, risposte più veloci, e i nomi dei docenti
restano in casa. La copia di sicurezza però tocca a noi: se la scheda si rompe si perde tutto, quindi ogni tanto
«Scarica tutte le scuole» (qui sotto) e `pg_dump -Fc orario > ~/orario-copia.dump`, copiati su un altro computer.

Sul Raspberry, una volta sola (il servizio `orario-sito` gira come utente `family`; se gira come un altro
utente, si crea quello):

```
sudo apt install -y postgresql
sudo -u postgres createuser family
sudo -u postgres createdb -O family orario
echo 'postgresql:///orario' > ~/orario/sito/lavoro/database_url
cd ~/orario && git pull && ~/orario-venv/bin/pip install -r sito/requirements.txt
~/orario-venv/bin/python -m sito importa
sudo systemctl restart orario-sito
```

L'indirizzo `postgresql:///orario` non ha parola d'ordine: Postgres riconosce l'utente del sistema (e accetta solo
chi è sul Raspberry).

In alternativa un Postgres gratuito in rete, utile se il sito si spostasse: **Neon** (neon.com). Al 7 dicembre 2026 il
piano gratuito non ha scadenza e non chiede la carta: per ogni progetto 1 GB di spazio e 100 ore-CU di calcolo al
mese; il database si addormenta dopo 5 minuti senza richieste (e non consuma) e si sveglia alla prima. Le ore si
consumano solo mentre il sito lo usa: per questo l'orologio della notte non lo interroga. Si sceglie la regione
europea (Francoforte): i nomi dei docenti sono dati personali. In alternativa Supabase (500 MB, ma un progetto senza
attività per una settimana viene messo in pausa).

Come si collega Neon, una volta sola:
1. su neon.com: un progetto (regione AWS Europe Central, Frankfurt), database `orario`; dal pannello «Connect» si
   copia l'indirizzo (`postgresql://utente:parola@...neon.tech/orario?sslmode=require`);
2. sul Raspberry: `echo 'INDIRIZZO' > ~/orario/sito/lavoro/database_url && chmod 600 ~/orario/sito/lavoro/database_url`;
3. aggiornare (con `pip install -r sito/requirements.txt`, per psycopg), poi
   `cd ~/orario && ~/orario-venv/bin/python -m sito importa`, e riavviare il sito.
Come il token, l'indirizzo (che contiene la parola d'ordine) sta nella cartella di lavoro: non va mai in un commit.

**La copia delle scuole.** In fondo all'elenco delle scuole: **Scarica tutte le scuole** (`/scuole/copia`) dà un
file `scuole-AAAA-MM-GG.json` con tutte le scuole, da tenere altrove (sul computer, in una chiavetta):
`{"copia": "orario", "versione": 1, "fatta", "scuole": [{"numero", "nome", "modificata", "dati"}, ...]}`. **Carica
dalla copia** (`/scuole/carica`) aggiunge ogni scuola del file come scuola nuova, con un numero nuovo: quelle che ci
sono restano come sono. Prima si controllano tutte (messe in forma come quando si salvano): se una non è scritta
come deve non se ne carica nessuna. Le prove non sono nella copia: si rifanno.
