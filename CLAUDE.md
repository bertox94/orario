# Orario scolastico: programma e sito

Repository di Alb (bertox94/orario). Si parla in italiano e ci si rivolge a lei al femminile. Anche commenti, nomi nel
codice e messaggi di commit sono in italiano.

## Cosa c'è

Dal 26 novembre 2026 `main` è tutto in Python (richiesta di Alb: «lasciare la ricerca con il solver nuovo e il resto
tutto in Python», e la ricerca in C «toglila da main»). Vedi `LEGGIMI.md` e, per il dettaglio, `DESCRIZIONE.md`.

- `orario/`: il programma. `scuola.py` (i dati, le regole, la lettura di un caso), `genera.py` e `nomi.py` (i casi
  casuali: gli stessi, carattere per carattere, del generatore in C di prima), `esatto.py` (il primo metodo: il caso come
  programma lineare intero, risolto con scipy/HiGHS; dà l'orario o dimostra che non esiste), `cpsat.py` (il secondo
  metodo: CP-SAT di OR-Tools) e `insieme.py` (dal 27 novembre 2026, richiesta di Alb: i due girano insieme, basta
  che uno risponda, e nei test del sito si vede sempre come vanno tutti e due), `verifica.py` (l'orario
  ricontrollato da capo, senza usare il metodo), `__main__.py` (i comandi `genera`, `risolvi`, `verifica`).
- `sito/` (Flask, senza login): due schede. **Scuole** (`scuole.py`: i dati di ogni scuola, scritti a
  mano o generati a caso; `prove.py`: l'orario di una scuola in tempo reale, dalla sua pagina) e **Test**
  (`test.py`, `github.py`). Dal 29 novembre 2026 (richiesta di Alb) la scheda «Prove» sui casi casuali non c'è
  più, e i test non girano più sul Raspberry: li esegue solo GitHub, e la pagina cambia i casi che GitHub
  esegue (`prove/casi.json`) e ne mostra i risultati (ramo `test-risultati`). Mostra
  soltanto: i casi e gli orari li fa il programma.
- Dal 7 dicembre 2026 (richiesta di Alb) il sito tiene scuole, prove e notte in un database Postgres se ne ha
  l'indirizzo (`DATABASE_URL` o `sito/lavoro/database_url`, che contiene la parola d'ordine: mai in un commit),
  altrimenti in file come prima (`sito/archivio.py`). Scelta di Alb: Postgres sul Raspberry
  (`postgresql:///orario`; comandi in `DESCRIZIONE.md`, capitolo 27); va bene anche uno in rete (Neon), per cui il
  sito non lo interroga di continuo (l'orologio della notte usa l'elenco in memoria). Dal 10 dicembre 2026
  psycopg c'è anche sul Mac di Alb (vedi «Sul Mac» più sotto).
- Lezioni bloccate a mano (regola 9, 7 dicembre 2026) e la spiegazione di «impossibile» (`esatto.spiega`): vedi
  `DESCRIZIONE.md`, capitoli 25 e 26. `spiega` usa `_Conti(spiega=True)`: senza, i conti devono restare identici.
- **Attenzione: il sito fa commit in `main`** (con il token di GitHub che sta sul Raspberry) ogni volta che Alb
  cambia i casi o il tempo dei test dalla pagina: tocca solo `prove/casi.json`. Prima di un commit:
  `git pull --rebase origin main`. Quel file non si riscrive da qui senza chiederlo.
- `prove/prova.py`: la prova automatica (caso generato, esito e verifica su 53 casi).
- `prove/regole.py` (29 novembre 2026, richiesta di Alb): i test delle regole. Orari giusti e rovinati, giudicati
  dalla verifica, dai conti di HiGHS e dal modello di CP-SAT, che devono essere d'accordo (`DESCRIZIONE.md`,
  capitolo 23). Dopo una modifica a una regola va rifatto: `python3 prove/regole.py` (sul Mac con HiGHS e CP-SAT).
  Dal 10 dicembre 2026 (richiesta di Alb: «i casi di test devono essere statici e precisi») gli orari giusti di
  partenza sono fissi in `prove/regole_orari.json`: durante il test nessun risolutore cerca un orario. Se una regola
  li rende sbagliati, il test si ferma: si rifanno con `--crea-orari`.
- I test su GitHub partono una volta alla settimana, a ogni push in `main` che tocca `orario/`, e a richiesta (dal
  sito o con `gh`): non più ogni notte.
- `prove/casi.py` e `.github/workflows/test.yml`: i casi che GitHub fa girare (480: semi 0–39 × classi 3–14) con i due metodi sulle
  sue macchine (gratis: il repository è pubblico).
  Fino al 30 novembre 2026 si chiamavano «notturni» (`prove/notturno.py`, `prove/notturni.json`, `notturni.yml`,
  `sito/notturni.py`, ramo `notturni-risultati`): rinominati su richiesta di Alb. Il ramo `notturni-risultati`
  resta su GitHub (il sito lo legge finché quello nuovo è vuoto): non si cancella senza chiederlo.
- `bf_search/`: SQL di Alb, da non toccare senza chiedere.

La ricerca in C (un'ora alla volta, i controlli A–G, i passi su file, i ritorni, «Continua», «Cambia questa
scelta…») non è più in `main`: l'ultima versione è in `stabile/2026-11-26`, con il suo `DESCRIZIONE.md`.

## Regole

- Si lavora in `main`. Prima di ogni commit: spiegare ad Alb le modifiche (cosa cambia, come è stato provato) e
  aspettare il suo «ok». Gli stabili si toccano solo quando lo chiede.
- Prima di ogni commit che tocca `orario/`: `python3 prove/prova.py` deve finire con «tutto come atteso»; dopo una
  modifica voluta, `--aggiorna`, e dirlo nel commit.
- `genera.py` non si cambia senza chiederlo: cambierebbe i casi di tutti i semi, e i risultati dei test su GitHub
  non sarebbero più confrontabili. Le impronte dei casi sono in `prove/attesi.json`.
- Dopo una modifica a `esatto.py`: ogni orario trovato deve passare la verifica, e nessun caso deve passare da
  «trovato» a «impossibile» o il contrario (sono risposte certe). Va rifatto su tanti casi, non solo sui 53.
- `verifica.py` non deve usare niente di `esatto.py` né di `cpsat.py`: è il controllo indipendente.
- Una regola che cambia va scritta in tutti e due i metodi (`esatto.py` e `cpsat.py`), e si prova con
  tutti e due (sul Mac c'è il vero CP-SAT).
- Le regole dell'orario sono otto, più la nona (le lezioni bloccate) quando una scuola ne ha (elenco in `scuola.py`; fino al 27 novembre 2026 erano scritte come tredici, poi
  raggruppate su richiesta di Alb): le ore, una classe per volta, a scuola (ingresso, uscita, giorno libero: dal 27
  novembre 2026 ogni docente ne ha uno, preciso o «qualunque», cioè scelto dal programma), in una classe (3 ore, di seguito), le classi (3 al giorno), la giornata del docente (5 ore; ore
  buche: nessuna fino a 3 ore di lezione, una possibile con 4, una obbligatoria con 5), la giornata della classe (prime ore, dopo la buca),
  le aule. Una richiesta nuova va in tre posti: l'elenco in `scuola.py`, i conti in `esatto.py`, il controllo in
  `verifica.py` (e in `DESCRIZIONE.md`).
- Le ore buche dei docenti rendono lento il metodo: `esatto.risolvi` chiede prima senza e poi, se serve, con tutte.
  Con «al massimo 1 al giorno, obbligatoria per chi fa 5 ore» restavano al
  limite, con il solo HiGHS e 60 secondi, 39 casi su 480 (la regola di adesso, più stretta, si misura dai test
  su GitHub); senza l'obbligo erano 16, con «al massimo 2» erano 4
  (`prove/prova.py` quelli al limite non li confronta). Una versione più stretta (nessuna con 1–3 ore di lezione, al massimo 1 con 4–5), provata il 27
  novembre 2026, ne lasciava 55 su 480, e Alb l'ha tolta. CP-SAT (ramo `prova/cp-sat`) su quei 55 ne risolveva 11.
- Dal 29 novembre 2026 (richiesta di Alb) le ore buche dei docenti sono, se la scuola non dice altro, una
  **preferenza**: tassativo solo il tetto di 2 al giorno; ogni giornata fuori regola costa 1 e si cerca l'orario che
  costa meno (`DESCRIZIONE.md`, capitolo 22). «Trovato» ha un costo e può essere «ottimo» o no; un caso che non
  arriva a costo zero usa tutto il tempo. HiGHS a migliorare è lento; CP-SAT si misura su GitHub.
- Dal 30 novembre 2026 (richiesta di Alb) la regola 5 è «al massimo 4 materie al giorno per docente» (prima: 3
  classi al giorno), sempre fissa, e tre regole si scelgono fisse o preferenze scuola per scuola: l'ora di entrata e quella di uscita
  dei docenti e le ore buche (`DESCRIZIONE.md`, capitolo 24). Il costo di un orario sono le giornate di docente fuori da una preferenza.
- Dal 30 novembre 2026 (richiesta di Alb) un docente entra al più tardi alla terza ora (`INGRESSO_MASSIMO`): il
  generatore è cambiato di conseguenza, e con lui tutti i casi «con ritardi».
- Dal 7 dicembre 2026 (richiesta di Alb) i ritardi non sono più una scelta: ogni caso casuale ha docenti che entrano
  tardi, e un caso è (seme, classi). `genera(seme, classi)` dà, carattere per carattere, il caso che prima era «con
  ritardi» (anche la riga di commento resta «con ritardi»: le impronte non cambiano); quelli «senza» non ci sono più.
  Nei risultati vecchi un caso è `[seme, classi, ritardi]`: `sito/test.py` e `prove/casi.py` tengono quelli con 1.
- I ruoli dei due metodi (30 novembre 2026): HiGHS dà il primo orario e poi orari di partenza sempre migliori a
  domande sì/no (`esatto._buona_partenza`), e si ferma; CP-SAT riparte da quelli e li migliora con tutti i
  processori. HiGHS non minimizza più, se CP-SAT c'è (`DESCRIZIONE.md`, capitolo 24).
- Materie e aule (26 novembre 2026, richiesta di Alb): ogni lezione ha una materia, un docente può averne più di
  una, e ogni lezione occupa un'aula del tipo della sua materia (tutte le aule sono contate). Uscita e giorno
  libero dei docenti: stessa data. Il generatore li aggiunge con numeri casuali a parte: classi, docenti, lezioni e
  ritardi di ogni seme non sono cambiati, e non devono cambiare.
- `DESCRIZIONE.md` descrive tutto (regole, generatore, metodo, verifica, comandi, ogni pagina e ogni indirizzo del
  sito, i limiti) con il dettaglio per rifare il programma da zero (richiesta di Alb): ogni modifica che cambia una
  di queste cose si riporta anche lì, nello stesso commit.
- I commenti sono tanti e si tengono aggiornati (richiesta di Alb): in cima a ogni file che cosa fa, e riga per riga
  nelle parti difficili.
- Su questo repository lavora anche un'altra conversazione: prima di un push controllare che il ramo non sia cambiato.

## Raspberry

`family@192.168.1.5`, servizio `orario-sito`, repository `~/orario`, ambiente Python `~/orario-venv`. Dal Mac si
entra in SSH con la chiave (dal 12 dicembre 2026); `sudo` chiede la parola d'ordine, quindi il riavvio del servizio lo
lancia Alb. Aggiornare (sul Pi):
`cd ~/orario && git pull && ~/orario-venv/bin/pip install -r sito/requirements.txt && sudo systemctl restart orario-sito`,
poi Ctrl+F5. Servono scipy (senza, le prove finiscono «interrotta») e ortools (senza, gira solo HiGHS); non serve più gcc.
Il sito tiene i suoi dati nel database se `sito/lavoro/database_url` c'è, altrimenti in `sito/lavoro/` (fuori dal
repository; lì stanno anche il token di GitHub, `github_token`, e l'indirizzo del database: non vanno mai in un
commit). All'avvio il sito butta le prove che non sono di una scuola.

## Sul Mac

Dal 10 dicembre 2026 si lavora dal Mac di Alb (`~/CLionProjects/orario`), con l'ambiente `~/orario-venv` (come sul
Raspberry): Python 3.12 installato con uv, e le dipendenze di `sito/requirements.txt` (scipy, ortools con il vero
CP-SAT, Flask, waitress, psycopg). I finti risolutori e il finto psycopg non servono più. Prove e sito si lanciano
con `~/orario-venv/bin/python` (per esempio `~/orario-venv/bin/python prove/prova.py`), non con il `python3` di
sistema: è un 3.9, che arriva solo a scipy 1.13, e con quel HiGHS il test delle regole trovava l'orario giusto in 3
scuole su 10 invece di 9 (come su GitHub, che usa Python 3.12).

## Rami

- `main`: il programma in Python. Qui si lavora.
- `stabile/2026-11-26`: l'ultima versione con la ricerca in C (e il metodo esatto accanto).
- `stabile/2026-11-21`: la ricerca in C al 21 novembre. `riscrittura`: il ramo dove era nata.
- `stabile/2026-11-11`, `-12`, `-13` e `-18`: punti fermi del programma ancora prima; `-18` è l'ultimo.
- `sito/terza-versione` e `archivio/2026-11-04`: rami vecchi, non si toccano.
