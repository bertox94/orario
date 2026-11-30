# Test dell'orario

## I casi

480 casi: 476 trovato, 4 impossibile.

| Metodo | Risposta certa | Solo lui | Al limite di tempo | Secondi in tutto |
|---|---|---|---|---|
| HiGHS | 404 | 281 | 2 | 3160 |
| CP-SAT | 191 | 68 | 2 | 3612 |

**Allarmi**: nessuno.

**Le preferenze (ora di entrata e di uscita, ore buche).** 476 orari: 325 le rispettano tutte; negli altri 151 in media 23.9 giornate di docente fuori su 131; il minimo è dimostrato in 399.

| Dove tutti e due hanno un orario (197 casi) | HiGHS | CP-SAT |
|---|---|---|
| Giornate fuori dalle preferenze in tutto | 7666 | 3609 |
| Casi in cui ha l'orario migliore | 0 | 196 |
| Casi in cui dimostra il minimo | 0 | 120 |

**La staffetta.** In 378 casi CP-SAT, che non aveva ancora un orario, è ripartito dal primo di HiGHS: in 46 è arrivato a rispettare tutte le preferenze, in 196 ha finito con un orario migliore di quello di HiGHS, in 181 peggiore.

Dove ha risposto uno solo dei due:

| Caso | Esito | HiGHS | CP-SAT |
|---|---|---|---|
| seme 0, 3 classi, senza ritardi | trovato | trovato 0.9 s | fermato 0.9 s |
| seme 0, 3 classi, con ritardi | trovato | trovato 0.6 s | fermato 0.6 s |
| seme 0, 4 classi, senza ritardi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 0, 5 classi, senza ritardi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 0, 5 classi, con ritardi | trovato | fermato 3.0 s | trovato 3.0 s |
| seme 0, 6 classi, senza ritardi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 0, 6 classi, con ritardi | trovato | fermato 4.3 s | trovato 4.3 s |
| seme 0, 7 classi, senza ritardi | trovato | trovato 0.8 s | fermato 0.8 s |
| seme 0, 7 classi, con ritardi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 0, 8 classi, senza ritardi | trovato | fermato 2.5 s | trovato 2.5 s |
| seme 0, 9 classi, senza ritardi | trovato | trovato 1.0 s | fermato 1.0 s |
| seme 0, 10 classi, senza ritardi | trovato | trovato 0.9 s | fermato 0.9 s |
| seme 0, 10 classi, con ritardi | trovato | fermato 25.2 s | trovato 25.2 s |
| seme 0, 11 classi, senza ritardi | trovato | trovato 1.1 s | fermato 1.1 s |
| seme 0, 11 classi, con ritardi | trovato | fermato 9.2 s | trovato 9.2 s |
| seme 0, 12 classi, senza ritardi | trovato | trovato 1.0 s | fermato 1.0 s |
| seme 0, 13 classi, senza ritardi | trovato | trovato 1.1 s | fermato 1.1 s |
| seme 0, 13 classi, con ritardi | trovato | trovato 0.9 s | fermato 0.9 s |
| seme 0, 14 classi, senza ritardi | trovato | trovato 1.1 s | fermato 1.1 s |
| seme 1, 3 classi, senza ritardi | trovato | trovato 0.6 s | fermato 0.6 s |
| seme 1, 3 classi, con ritardi | trovato | trovato 0.6 s | fermato 0.6 s |
| seme 1, 4 classi, senza ritardi | trovato | fermato 1.4 s | trovato 1.4 s |
| seme 1, 4 classi, con ritardi | trovato | fermato 8.5 s | trovato 8.5 s |
| seme 1, 5 classi, senza ritardi | trovato | trovato 0.8 s | fermato 0.8 s |
| seme 1, 5 classi, con ritardi | trovato | fermato 7.1 s | trovato 7.1 s |
| seme 1, 6 classi, senza ritardi | impossibile | impossibile 0.6 s | limite di tempo 30.6 s |
| seme 1, 6 classi, con ritardi | impossibile | impossibile 0.6 s | limite di tempo 30.7 s |
| seme 1, 8 classi, senza ritardi | trovato | trovato 0.9 s | fermato 0.9 s |
| seme 1, 9 classi, senza ritardi | trovato | trovato 1.0 s | fermato 1.0 s |
| seme 1, 9 classi, con ritardi | trovato | fermato 15.9 s | trovato 15.9 s |
| seme 1, 10 classi, senza ritardi | trovato | fermato 12.9 s | trovato 12.9 s |
| seme 1, 11 classi, senza ritardi | trovato | trovato 1.2 s | fermato 1.2 s |
| seme 1, 11 classi, con ritardi | trovato | fermato 8.8 s | trovato 8.8 s |
| seme 1, 12 classi, senza ritardi | trovato | fermato 15.3 s | trovato 15.3 s |
| seme 1, 13 classi, senza ritardi | trovato | trovato 1.6 s | fermato 1.6 s |
| seme 1, 14 classi, senza ritardi | trovato | fermato 26.7 s | trovato 26.7 s |
| seme 2, 3 classi, senza ritardi | trovato | trovato 0.6 s | fermato 0.6 s |
| seme 2, 3 classi, con ritardi | trovato | trovato 0.5 s | fermato 0.5 s |
| seme 2, 4 classi, senza ritardi | trovato | fermato 0.9 s | trovato 0.9 s |
| seme 2, 4 classi, con ritardi | trovato | fermato 1.4 s | trovato 1.4 s |
| seme 2, 5 classi, senza ritardi | trovato | trovato 0.8 s | fermato 0.8 s |
| seme 2, 5 classi, con ritardi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 2, 6 classi, senza ritardi | trovato | trovato 0.6 s | fermato 0.6 s |
| seme 2, 6 classi, con ritardi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 2, 7 classi, senza ritardi | impossibile | limite di tempo 30.4 s | impossibile 9.5 s |
| seme 2, 7 classi, con ritardi | impossibile | limite di tempo 30.4 s | impossibile 7.5 s |
| seme 2, 8 classi, senza ritardi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 2, 8 classi, con ritardi | trovato | trovato 0.8 s | fermato 0.8 s |
| seme 2, 9 classi, senza ritardi | trovato | trovato 1.0 s | fermato 1.0 s |
| seme 2, 9 classi, con ritardi | trovato | fermato 3.7 s | trovato 3.7 s |
| seme 2, 10 classi, senza ritardi | trovato | fermato 4.4 s | trovato 4.4 s |
| seme 2, 11 classi, senza ritardi | trovato | trovato 1.1 s | fermato 1.1 s |
| seme 2, 12 classi, senza ritardi | trovato | trovato 1.0 s | fermato 1.0 s |
| seme 2, 13 classi, senza ritardi | trovato | trovato 1.4 s | fermato 1.4 s |
| seme 3, 3 classi, senza ritardi | trovato | fermato 1.0 s | trovato 1.0 s |
| seme 3, 3 classi, con ritardi | trovato | fermato 1.8 s | trovato 1.8 s |
| seme 3, 4 classi, senza ritardi | trovato | trovato 0.5 s | fermato 0.5 s |
| seme 3, 5 classi, senza ritardi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 3, 5 classi, con ritardi | trovato | trovato 0.6 s | fermato 0.6 s |
| seme 3, 6 classi, senza ritardi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 3, 6 classi, con ritardi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 3, 7 classi, senza ritardi | trovato | trovato 0.8 s | fermato 0.8 s |
| seme 3, 7 classi, con ritardi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 3, 8 classi, senza ritardi | trovato | trovato 0.8 s | fermato 0.8 s |
| seme 3, 9 classi, senza ritardi | trovato | trovato 1.0 s | fermato 1.0 s |
| seme 3, 10 classi, senza ritardi | trovato | trovato 0.9 s | fermato 0.9 s |
| seme 3, 11 classi, senza ritardi | trovato | trovato 1.1 s | fermato 1.1 s |
| seme 3, 12 classi, senza ritardi | trovato | fermato 15.6 s | trovato 15.6 s |
| seme 3, 13 classi, senza ritardi | trovato | trovato 1.2 s | fermato 1.2 s |
| seme 3, 13 classi, con ritardi | trovato | trovato 1.0 s | fermato 1.0 s |
| seme 3, 14 classi, senza ritardi | trovato | trovato 1.2 s | fermato 1.2 s |
| seme 4, 3 classi, senza ritardi | trovato | trovato 0.6 s | fermato 0.6 s |
| seme 4, 4 classi, senza ritardi | trovato | trovato 0.5 s | fermato 0.5 s |
| seme 4, 5 classi, senza ritardi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 4, 6 classi, senza ritardi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 4, 6 classi, con ritardi | trovato | fermato 6.2 s | trovato 6.2 s |
| seme 4, 7 classi, senza ritardi | trovato | trovato 0.8 s | fermato 0.8 s |
| seme 4, 7 classi, con ritardi | trovato | fermato 15.5 s | trovato 15.5 s |
| seme 4, 8 classi, senza ritardi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 4, 8 classi, con ritardi | trovato | trovato 0.8 s | fermato 0.8 s |
| seme 4, 9 classi, senza ritardi | trovato | trovato 0.9 s | fermato 0.9 s |
| seme 4, 10 classi, senza ritardi | trovato | trovato 1.0 s | fermato 1.0 s |
| seme 4, 11 classi, senza ritardi | trovato | trovato 1.2 s | fermato 1.2 s |
| seme 4, 11 classi, con ritardi | trovato | fermato 21.8 s | trovato 21.8 s |
| seme 4, 12 classi, senza ritardi | trovato | trovato 1.0 s | fermato 1.0 s |
| seme 4, 13 classi, senza ritardi | trovato | trovato 1.5 s | fermato 1.5 s |
| seme 4, 14 classi, senza ritardi | trovato | fermato 13.3 s | trovato 13.3 s |
| seme 5, 3 classi, senza ritardi | trovato | trovato 0.6 s | fermato 0.6 s |
| seme 5, 3 classi, con ritardi | trovato | trovato 0.5 s | fermato 0.5 s |
| seme 5, 4 classi, senza ritardi | trovato | trovato 0.5 s | fermato 0.5 s |
| seme 5, 4 classi, con ritardi | trovato | trovato 0.5 s | fermato 0.5 s |
| seme 5, 5 classi, senza ritardi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 5, 5 classi, con ritardi | trovato | fermato 5.0 s | trovato 5.0 s |
| seme 5, 6 classi, senza ritardi | trovato | trovato 0.6 s | fermato 0.6 s |
| seme 5, 6 classi, con ritardi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 5, 7 classi, con ritardi | trovato | fermato 15.9 s | trovato 15.9 s |
| seme 5, 8 classi, senza ritardi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 5, 8 classi, con ritardi | trovato | trovato 0.8 s | fermato 0.8 s |
| seme 5, 9 classi, senza ritardi | trovato | trovato 0.9 s | fermato 0.9 s |
| seme 5, 10 classi, senza ritardi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 5, 12 classi, senza ritardi | trovato | trovato 0.8 s | fermato 0.8 s |
| seme 5, 13 classi, senza ritardi | trovato | fermato 10.2 s | trovato 10.2 s |
| seme 5, 13 classi, con ritardi | trovato | fermato 20.6 s | trovato 20.6 s |
| seme 5, 14 classi, senza ritardi | trovato | trovato 0.9 s | fermato 0.9 s |
| seme 5, 14 classi, con ritardi | trovato | trovato 1.0 s | fermato 1.0 s |
| seme 6, 3 classi, senza ritardi | trovato | trovato 0.6 s | fermato 0.6 s |
| seme 6, 4 classi, senza ritardi | trovato | trovato 0.5 s | fermato 0.5 s |
| seme 6, 4 classi, con ritardi | trovato | trovato 0.6 s | fermato 0.6 s |
| seme 6, 5 classi, senza ritardi | trovato | fermato 1.6 s | trovato 1.6 s |
| seme 6, 6 classi, senza ritardi | trovato | trovato 0.6 s | fermato 0.6 s |
| seme 6, 6 classi, con ritardi | trovato | fermato 13.5 s | trovato 13.5 s |
| seme 6, 7 classi, senza ritardi | trovato | trovato 0.8 s | fermato 0.8 s |
| seme 6, 7 classi, con ritardi | trovato | trovato 0.6 s | fermato 0.6 s |
| seme 6, 8 classi, senza ritardi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 6, 8 classi, con ritardi | trovato | fermato 5.7 s | trovato 5.7 s |
| seme 6, 9 classi, senza ritardi | trovato | fermato 2.6 s | trovato 2.6 s |
| seme 6, 10 classi, senza ritardi | trovato | trovato 0.8 s | fermato 0.8 s |
| seme 6, 10 classi, con ritardi | trovato | trovato 0.8 s | fermato 0.8 s |
| seme 6, 11 classi, senza ritardi | trovato | trovato 0.9 s | fermato 0.9 s |
| seme 6, 12 classi, senza ritardi | trovato | trovato 0.8 s | fermato 0.8 s |
| seme 6, 13 classi, senza ritardi | trovato | trovato 1.1 s | fermato 1.1 s |
| seme 6, 14 classi, senza ritardi | trovato | trovato 0.9 s | fermato 0.9 s |
| seme 7, 3 classi, senza ritardi | trovato | trovato 0.6 s | fermato 0.6 s |
| seme 7, 3 classi, con ritardi | trovato | trovato 0.5 s | fermato 0.5 s |
| seme 7, 4 classi, senza ritardi | trovato | trovato 0.5 s | fermato 0.5 s |
| seme 7, 5 classi, senza ritardi | trovato | trovato 0.6 s | fermato 0.6 s |
| seme 7, 6 classi, senza ritardi | trovato | trovato 0.5 s | fermato 0.5 s |
| seme 7, 6 classi, con ritardi | trovato | fermato 3.6 s | trovato 3.6 s |
| seme 7, 7 classi, senza ritardi | trovato | trovato 0.8 s | fermato 0.8 s |
| seme 7, 8 classi, senza ritardi | trovato | trovato 0.6 s | fermato 0.6 s |
| seme 7, 8 classi, con ritardi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 7, 9 classi, senza ritardi | trovato | trovato 0.9 s | fermato 0.9 s |
| seme 7, 9 classi, con ritardi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 7, 10 classi, senza ritardi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 7, 10 classi, con ritardi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 7, 11 classi, senza ritardi | trovato | trovato 1.1 s | fermato 1.1 s |
| seme 7, 12 classi, senza ritardi | trovato | fermato 8.9 s | trovato 8.9 s |
| seme 7, 13 classi, senza ritardi | trovato | trovato 1.1 s | fermato 1.1 s |
| seme 7, 13 classi, con ritardi | trovato | trovato 1.0 s | fermato 1.0 s |
| seme 7, 14 classi, senza ritardi | trovato | trovato 0.8 s | fermato 0.8 s |
| seme 8, 3 classi, senza ritardi | trovato | trovato 0.6 s | fermato 0.6 s |
| seme 8, 4 classi, senza ritardi | trovato | trovato 0.6 s | fermato 0.6 s |
| seme 8, 4 classi, con ritardi | trovato | trovato 0.6 s | fermato 0.6 s |
| seme 8, 5 classi, senza ritardi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 8, 6 classi, senza ritardi | trovato | trovato 0.6 s | fermato 0.6 s |
| seme 8, 8 classi, senza ritardi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 8, 9 classi, senza ritardi | trovato | trovato 1.2 s | fermato 1.2 s |
| seme 8, 10 classi, senza ritardi | trovato | trovato 0.9 s | fermato 0.9 s |
| seme 8, 11 classi, senza ritardi | trovato | fermato 8.7 s | trovato 8.7 s |
| seme 8, 12 classi, senza ritardi | trovato | trovato 1.0 s | fermato 1.0 s |
| seme 8, 12 classi, con ritardi | trovato | trovato 1.1 s | fermato 1.1 s |
| seme 8, 13 classi, senza ritardi | trovato | trovato 1.2 s | fermato 1.2 s |
| seme 8, 13 classi, con ritardi | trovato | trovato 1.0 s | fermato 1.0 s |
| seme 8, 14 classi, senza ritardi | trovato | trovato 1.1 s | fermato 1.1 s |
| seme 9, 3 classi, senza ritardi | trovato | trovato 0.6 s | fermato 0.6 s |
| seme 9, 4 classi, senza ritardi | trovato | trovato 0.5 s | fermato 0.5 s |
| seme 9, 5 classi, senza ritardi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 9, 5 classi, con ritardi | trovato | trovato 0.5 s | fermato 0.5 s |
| seme 9, 6 classi, senza ritardi | trovato | trovato 0.5 s | fermato 0.5 s |
| seme 9, 7 classi, senza ritardi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 9, 7 classi, con ritardi | trovato | trovato 0.6 s | fermato 0.6 s |
| seme 9, 8 classi, senza ritardi | trovato | trovato 0.6 s | fermato 0.6 s |
| seme 9, 8 classi, con ritardi | trovato | fermato 5.3 s | trovato 5.3 s |
| seme 9, 9 classi, senza ritardi | trovato | trovato 0.9 s | fermato 0.9 s |
| seme 9, 9 classi, con ritardi | trovato | fermato 7.0 s | trovato 7.0 s |
| seme 9, 10 classi, senza ritardi | trovato | fermato 2.0 s | trovato 2.0 s |
| seme 9, 11 classi, senza ritardi | trovato | trovato 1.0 s | fermato 1.0 s |
| seme 9, 11 classi, con ritardi | trovato | trovato 0.8 s | fermato 0.8 s |
| seme 9, 12 classi, senza ritardi | trovato | trovato 0.8 s | fermato 0.8 s |
| seme 9, 13 classi, senza ritardi | trovato | trovato 1.1 s | fermato 1.1 s |
| seme 9, 14 classi, senza ritardi | trovato | trovato 0.8 s | fermato 0.8 s |
| seme 10, 3 classi, senza ritardi | trovato | trovato 0.6 s | fermato 0.6 s |
| seme 10, 3 classi, con ritardi | trovato | trovato 0.5 s | fermato 0.5 s |
| seme 10, 4 classi, senza ritardi | trovato | trovato 0.5 s | fermato 0.5 s |
| seme 10, 5 classi, senza ritardi | trovato | trovato 0.8 s | fermato 0.8 s |
| seme 10, 6 classi, senza ritardi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 10, 6 classi, con ritardi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 10, 7 classi, senza ritardi | trovato | trovato 0.9 s | fermato 0.9 s |
| seme 10, 8 classi, senza ritardi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 10, 8 classi, con ritardi | trovato | fermato 5.8 s | trovato 5.8 s |
| seme 10, 9 classi, senza ritardi | trovato | trovato 1.0 s | fermato 1.0 s |
| seme 10, 10 classi, senza ritardi | trovato | trovato 0.9 s | fermato 0.9 s |
| seme 10, 11 classi, senza ritardi | trovato | trovato 1.2 s | fermato 1.2 s |
| seme 10, 11 classi, con ritardi | trovato | trovato 1.0 s | fermato 1.0 s |
| seme 10, 12 classi, senza ritardi | trovato | trovato 1.1 s | fermato 1.1 s |
| seme 10, 12 classi, con ritardi | trovato | trovato 1.1 s | fermato 1.1 s |
| seme 10, 13 classi, senza ritardi | trovato | trovato 1.5 s | fermato 1.5 s |
| seme 10, 13 classi, con ritardi | trovato | trovato 1.3 s | fermato 1.3 s |
| seme 10, 14 classi, senza ritardi | trovato | trovato 1.2 s | fermato 1.2 s |
| seme 11, 3 classi, senza ritardi | trovato | trovato 0.6 s | fermato 0.6 s |
| seme 11, 3 classi, con ritardi | trovato | trovato 0.5 s | fermato 0.5 s |
| seme 11, 4 classi, senza ritardi | trovato | trovato 0.6 s | fermato 0.6 s |
| seme 11, 5 classi, senza ritardi | trovato | trovato 0.8 s | fermato 0.8 s |
| seme 11, 5 classi, con ritardi | trovato | trovato 0.6 s | fermato 0.6 s |
| seme 11, 6 classi, senza ritardi | trovato | trovato 0.6 s | fermato 0.6 s |
| seme 11, 6 classi, con ritardi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 11, 7 classi, senza ritardi | trovato | trovato 0.9 s | fermato 0.9 s |
| seme 11, 7 classi, con ritardi | trovato | fermato 6.6 s | trovato 6.6 s |
| seme 11, 8 classi, senza ritardi | trovato | fermato 2.2 s | trovato 2.2 s |
| seme 11, 9 classi, senza ritardi | trovato | trovato 1.1 s | fermato 1.1 s |
| seme 11, 9 classi, con ritardi | trovato | fermato 9.0 s | trovato 9.0 s |
| seme 11, 10 classi, senza ritardi | trovato | trovato 0.8 s | fermato 0.8 s |
| seme 11, 11 classi, senza ritardi | trovato | trovato 1.1 s | fermato 1.1 s |
| seme 11, 12 classi, senza ritardi | trovato | trovato 0.9 s | fermato 0.9 s |
| seme 11, 13 classi, senza ritardi | trovato | trovato 1.4 s | fermato 1.4 s |
| seme 11, 13 classi, con ritardi | trovato | trovato 1.1 s | fermato 1.1 s |
| seme 11, 14 classi, senza ritardi | trovato | trovato 1.1 s | fermato 1.1 s |
| seme 12, 3 classi, senza ritardi | trovato | trovato 0.6 s | fermato 0.6 s |
| seme 12, 3 classi, con ritardi | trovato | trovato 0.5 s | fermato 0.5 s |
| seme 12, 4 classi, senza ritardi | trovato | trovato 0.6 s | fermato 0.6 s |
| seme 12, 5 classi, senza ritardi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 12, 5 classi, con ritardi | trovato | trovato 0.6 s | fermato 0.6 s |
| seme 12, 6 classi, senza ritardi | trovato | trovato 0.6 s | fermato 0.6 s |
| seme 12, 6 classi, con ritardi | trovato | fermato 1.9 s | trovato 1.9 s |
| seme 12, 7 classi, senza ritardi | trovato | trovato 0.9 s | fermato 0.9 s |
| seme 12, 8 classi, senza ritardi | trovato | trovato 0.8 s | fermato 0.8 s |
| seme 12, 8 classi, con ritardi | trovato | fermato 8.0 s | trovato 8.0 s |
| seme 12, 9 classi, senza ritardi | trovato | trovato 1.0 s | fermato 1.0 s |
| seme 12, 9 classi, con ritardi | trovato | trovato 0.8 s | fermato 0.8 s |
| seme 12, 10 classi, senza ritardi | trovato | trovato 1.0 s | fermato 1.0 s |
| seme 12, 10 classi, con ritardi | trovato | fermato 12.7 s | trovato 12.7 s |
| seme 12, 11 classi, senza ritardi | trovato | trovato 1.1 s | fermato 1.1 s |
| seme 12, 12 classi, senza ritardi | trovato | trovato 1.0 s | fermato 1.0 s |
| seme 12, 13 classi, senza ritardi | trovato | fermato 10.5 s | trovato 10.5 s |
| seme 12, 14 classi, senza ritardi | trovato | trovato 0.9 s | fermato 0.9 s |
| seme 13, 3 classi, senza ritardi | trovato | trovato 0.6 s | fermato 0.6 s |
| seme 13, 3 classi, con ritardi | trovato | trovato 0.5 s | fermato 0.5 s |
| seme 13, 4 classi, senza ritardi | trovato | trovato 0.5 s | fermato 0.5 s |
| seme 13, 4 classi, con ritardi | trovato | trovato 0.5 s | fermato 0.5 s |
| seme 13, 5 classi, senza ritardi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 13, 6 classi, senza ritardi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 13, 7 classi, senza ritardi | trovato | trovato 0.8 s | fermato 0.8 s |
| seme 13, 7 classi, con ritardi | trovato | trovato 0.8 s | fermato 0.8 s |
| seme 13, 8 classi, senza ritardi | trovato | fermato 1.9 s | trovato 1.9 s |
| seme 13, 9 classi, senza ritardi | trovato | trovato 0.9 s | fermato 0.9 s |
| seme 13, 9 classi, con ritardi | trovato | trovato 0.8 s | fermato 0.8 s |
| seme 13, 10 classi, senza ritardi | trovato | trovato 0.8 s | fermato 0.8 s |
| seme 13, 11 classi, senza ritardi | trovato | trovato 1.0 s | fermato 1.0 s |
| seme 13, 11 classi, con ritardi | trovato | trovato 0.9 s | fermato 0.9 s |
| seme 13, 12 classi, senza ritardi | trovato | trovato 1.0 s | fermato 1.0 s |
| seme 13, 13 classi, senza ritardi | trovato | fermato 14.3 s | trovato 14.3 s |
| seme 13, 14 classi, senza ritardi | trovato | trovato 1.4 s | fermato 1.4 s |
| seme 14, 3 classi, senza ritardi | trovato | trovato 0.6 s | fermato 0.6 s |
| seme 14, 4 classi, senza ritardi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 14, 5 classi, senza ritardi | trovato | trovato 0.8 s | fermato 0.8 s |
| seme 14, 5 classi, con ritardi | trovato | fermato 4.3 s | trovato 4.3 s |
| seme 14, 6 classi, senza ritardi | trovato | fermato 3.9 s | trovato 3.9 s |
| seme 14, 7 classi, senza ritardi | trovato | trovato 0.9 s | fermato 0.9 s |
| seme 14, 8 classi, senza ritardi | trovato | trovato 0.9 s | fermato 0.9 s |
| seme 14, 8 classi, con ritardi | trovato | trovato 0.9 s | fermato 0.9 s |
| seme 14, 9 classi, senza ritardi | trovato | trovato 1.2 s | fermato 1.2 s |
| seme 14, 10 classi, senza ritardi | trovato | trovato 1.0 s | fermato 1.0 s |
| seme 14, 11 classi, senza ritardi | trovato | trovato 1.3 s | fermato 1.3 s |
| seme 14, 12 classi, senza ritardi | trovato | trovato 1.1 s | fermato 1.1 s |
| seme 14, 12 classi, con ritardi | trovato | trovato 0.9 s | fermato 0.9 s |
| seme 14, 13 classi, senza ritardi | trovato | trovato 1.4 s | fermato 1.4 s |
| seme 14, 14 classi, senza ritardi | trovato | trovato 1.1 s | fermato 1.1 s |
| seme 14, 14 classi, con ritardi | trovato | trovato 1.1 s | fermato 1.1 s |
| seme 15, 3 classi, senza ritardi | trovato | trovato 0.6 s | fermato 0.6 s |
| seme 15, 3 classi, con ritardi | trovato | trovato 0.5 s | fermato 0.5 s |
| seme 15, 4 classi, senza ritardi | trovato | fermato 0.8 s | trovato 0.8 s |
| seme 15, 4 classi, con ritardi | trovato | fermato 1.2 s | trovato 1.2 s |
| seme 15, 5 classi, senza ritardi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 15, 6 classi, senza ritardi | trovato | trovato 0.6 s | fermato 0.6 s |
| seme 15, 6 classi, con ritardi | trovato | trovato 0.5 s | fermato 0.5 s |
| seme 15, 7 classi, senza ritardi | trovato | trovato 0.8 s | fermato 0.8 s |
| seme 15, 7 classi, con ritardi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 15, 8 classi, senza ritardi | trovato | trovato 0.6 s | fermato 0.6 s |
| seme 15, 8 classi, con ritardi | trovato | trovato 0.6 s | fermato 0.6 s |
| seme 15, 9 classi, senza ritardi | trovato | fermato 12.8 s | trovato 12.8 s |
| seme 15, 10 classi, senza ritardi | trovato | fermato 2.8 s | trovato 2.8 s |
| seme 15, 11 classi, senza ritardi | trovato | trovato 1.1 s | fermato 1.1 s |
| seme 15, 12 classi, senza ritardi | trovato | trovato 0.8 s | fermato 0.8 s |
| seme 15, 13 classi, senza ritardi | trovato | trovato 1.2 s | fermato 1.2 s |
| seme 15, 13 classi, con ritardi | trovato | trovato 0.8 s | fermato 0.8 s |
| seme 15, 14 classi, senza ritardi | trovato | fermato 7.8 s | trovato 7.8 s |
| seme 16, 3 classi, senza ritardi | trovato | trovato 0.6 s | fermato 0.6 s |
| seme 16, 4 classi, senza ritardi | trovato | trovato 0.6 s | fermato 0.6 s |
| seme 16, 4 classi, con ritardi | trovato | trovato 0.6 s | fermato 0.6 s |
| seme 16, 5 classi, senza ritardi | trovato | fermato 2.5 s | trovato 2.5 s |
| seme 16, 5 classi, con ritardi | trovato | fermato 6.9 s | trovato 6.9 s |
| seme 16, 6 classi, senza ritardi | trovato | trovato 0.6 s | fermato 0.6 s |
| seme 16, 6 classi, con ritardi | trovato | trovato 0.6 s | fermato 0.6 s |
| seme 16, 7 classi, senza ritardi | trovato | trovato 0.9 s | fermato 0.9 s |
| seme 16, 8 classi, senza ritardi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 16, 8 classi, con ritardi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 16, 9 classi, senza ritardi | trovato | trovato 0.9 s | fermato 0.9 s |
| seme 16, 9 classi, con ritardi | trovato | trovato 0.8 s | fermato 0.8 s |
| seme 16, 10 classi, senza ritardi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 16, 10 classi, con ritardi | trovato | trovato 0.8 s | fermato 0.8 s |
| seme 16, 11 classi, senza ritardi | trovato | trovato 1.1 s | fermato 1.1 s |
| seme 16, 11 classi, con ritardi | trovato | trovato 1.1 s | fermato 1.1 s |
| seme 16, 12 classi, senza ritardi | trovato | fermato 9.5 s | trovato 9.5 s |
| seme 16, 13 classi, senza ritardi | trovato | fermato 16.7 s | trovato 16.7 s |
| seme 16, 14 classi, senza ritardi | trovato | trovato 1.1 s | fermato 1.1 s |
| seme 16, 14 classi, con ritardi | trovato | trovato 1.0 s | fermato 1.0 s |
| seme 17, 3 classi, senza ritardi | trovato | trovato 0.6 s | fermato 0.6 s |
| seme 17, 4 classi, senza ritardi | trovato | trovato 0.6 s | fermato 0.6 s |
| seme 17, 4 classi, con ritardi | trovato | trovato 0.6 s | fermato 0.6 s |
| seme 17, 5 classi, senza ritardi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 17, 5 classi, con ritardi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 17, 6 classi, senza ritardi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 17, 6 classi, con ritardi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 17, 7 classi, senza ritardi | trovato | trovato 0.9 s | fermato 0.9 s |
| seme 17, 8 classi, senza ritardi | trovato | trovato 0.9 s | fermato 0.9 s |
| seme 17, 10 classi, senza ritardi | trovato | trovato 0.9 s | fermato 0.9 s |
| seme 17, 11 classi, senza ritardi | trovato | fermato 14.8 s | trovato 14.8 s |
| seme 17, 12 classi, senza ritardi | trovato | trovato 1.0 s | fermato 1.0 s |
| seme 17, 12 classi, con ritardi | trovato | trovato 1.0 s | fermato 1.0 s |
| seme 17, 13 classi, senza ritardi | trovato | trovato 1.3 s | fermato 1.3 s |
| seme 17, 14 classi, senza ritardi | trovato | trovato 1.1 s | fermato 1.1 s |
| seme 18, 3 classi, senza ritardi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 18, 4 classi, senza ritardi | trovato | trovato 0.6 s | fermato 0.6 s |
| seme 18, 4 classi, con ritardi | trovato | trovato 0.6 s | fermato 0.6 s |
| seme 18, 5 classi, senza ritardi | trovato | trovato 0.8 s | fermato 0.8 s |
| seme 18, 6 classi, senza ritardi | trovato | trovato 0.6 s | fermato 0.6 s |
| seme 18, 6 classi, con ritardi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 18, 7 classi, senza ritardi | trovato | trovato 0.8 s | fermato 0.8 s |
| seme 18, 8 classi, senza ritardi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 18, 8 classi, con ritardi | trovato | fermato 22.9 s | trovato 22.9 s |
| seme 18, 9 classi, senza ritardi | trovato | trovato 1.3 s | fermato 1.3 s |
| seme 18, 9 classi, con ritardi | trovato | fermato 9.5 s | trovato 9.5 s |
| seme 18, 10 classi, senza ritardi | trovato | trovato 0.8 s | fermato 0.8 s |
| seme 18, 10 classi, con ritardi | trovato | trovato 0.8 s | fermato 0.8 s |
| seme 18, 11 classi, senza ritardi | trovato | fermato 6.2 s | trovato 6.2 s |
| seme 18, 12 classi, senza ritardi | trovato | trovato 1.0 s | fermato 1.0 s |
| seme 18, 13 classi, senza ritardi | trovato | trovato 1.2 s | fermato 1.2 s |
| seme 18, 13 classi, con ritardi | trovato | trovato 1.1 s | fermato 1.1 s |
| seme 18, 14 classi, senza ritardi | trovato | trovato 1.1 s | fermato 1.1 s |
| seme 18, 14 classi, con ritardi | trovato | trovato 1.0 s | fermato 1.0 s |
| seme 19, 3 classi, senza ritardi | trovato | trovato 0.6 s | fermato 0.6 s |
| seme 19, 4 classi, senza ritardi | trovato | trovato 0.5 s | fermato 0.5 s |
| seme 19, 4 classi, con ritardi | trovato | trovato 0.5 s | fermato 0.5 s |
| seme 19, 5 classi, senza ritardi | trovato | trovato 0.8 s | fermato 0.8 s |
| seme 19, 5 classi, con ritardi | trovato | fermato 4.9 s | trovato 4.9 s |
| seme 19, 6 classi, senza ritardi | trovato | trovato 0.6 s | fermato 0.6 s |
| seme 19, 7 classi, senza ritardi | trovato | trovato 0.8 s | fermato 0.8 s |
| seme 19, 8 classi, senza ritardi | trovato | fermato 2.1 s | trovato 2.1 s |
| seme 19, 8 classi, con ritardi | trovato | fermato 9.2 s | trovato 9.2 s |
| seme 19, 9 classi, senza ritardi | trovato | trovato 0.9 s | fermato 0.9 s |
| seme 19, 10 classi, senza ritardi | trovato | trovato 0.9 s | fermato 0.9 s |
| seme 19, 10 classi, con ritardi | trovato | trovato 0.9 s | fermato 0.9 s |
| seme 19, 11 classi, senza ritardi | trovato | trovato 1.1 s | fermato 1.1 s |
| seme 19, 11 classi, con ritardi | trovato | trovato 1.0 s | fermato 1.0 s |
| seme 19, 12 classi, senza ritardi | trovato | trovato 0.9 s | fermato 0.9 s |
| seme 19, 13 classi, senza ritardi | trovato | trovato 1.3 s | fermato 1.3 s |
| seme 19, 13 classi, con ritardi | trovato | trovato 1.1 s | fermato 1.1 s |
| seme 19, 14 classi, senza ritardi | trovato | trovato 0.9 s | fermato 0.9 s |
| seme 19, 14 classi, con ritardi | trovato | trovato 1.1 s | fermato 1.1 s |
## Le regole

10 scuole, 565 orari (giusti e rovinati a caso), ognuno giudicato dalla verifica, da CP-SAT, da HiGHS.

| | Orari | Solo questa regola | CP-SAT | HiGHS |
|---|---|---|---|---|
| Orari giusti: accettati | 70 | | 70 | 70 |
| Violano «Le ore»: rifiutati | 143 | 60 | 143 | 143 |
| Violano «Una classe per volta»: rifiutati | 118 | 60 | 118 | 118 |
| Violano «A scuola»: rifiutati | 92 | 60 | 92 | 92 |
| Violano «In una classe»: rifiutati | 127 | 57 | 127 | 127 |
| Violano «Le materie»: rifiutati | 23 | 14 | 23 | 23 |
| Violano «La giornata del docente»: rifiutati | 117 | 55 | 117 | 117 |
| Violano «La giornata della classe»: rifiutati | 108 | 60 | 108 | 108 |
| Violano «Le aule»: rifiutati | 21 | 9 | 21 | 21 |
| Preferenze: stesso conto | 35 | | 35 | 35 |

**Disaccordi**: nessuno.
