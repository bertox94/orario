"""Il sito dell'orario: fa girare il programma (la cartella orario/) e ne mostra i risultati.

Due parti. Le scuole: i dati di ogni scuola, scritti a mano o generati a caso da un seme, e il suo orario fatto in
tempo reale (una «prova»), con la verifica, oppure la dimostrazione che un orario non esiste. I test: un
elenco di casi casuali che GitHub rifa' una volta alla settimana e a ogni modifica, per vedere che cosa cambia quando cambia il programma; qui se ne
cambiano i casi e se ne leggono i risultati.

Niente login. Le scuole e gli orari fatti stanno in un database Postgres, se c'e' il suo indirizzo (DATABASE_URL, o il
file «database_url» nella cartella di lavoro: archivio.py), se no in file JSON nella cartella di lavoro (SITO_LAVORO,
di default sito/lavoro).

I file:
- __main__.py   l'avvio (python3 -m sito avvia)
- app.py        le pagine e i loro indirizzi
- scuole.py     le scuole: i dati di ogni scuola, da cui far fare l'orario
- prove.py      le prove: l'orario di una scuola in tempo reale
- notte.py      le scuole di cui fare l'orario di notte, con piu' tempo
- test.py       i test: i casi e i risultati di GitHub
- github.py     leggere e scrivere su GitHub il file dei casi, leggere i risultati
- programma.py  generare un caso e lanciare il programma
- archivio.py   dove stanno le scuole, le prove e la notte: il database, o i file
- templates/    le pagine (HTML, con il loro JavaScript in fondo); static/stile.css lo stile
"""
