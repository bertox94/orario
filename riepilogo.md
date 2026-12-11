# Test dell'orario

## I casi

480 casi: 473 trovato, 6 impossibile, 1 limite di tempo.

| Metodo | Risposta certa | Solo lui | Al limite di tempo | Secondi in tutto |
|---|---|---|---|---|
| HiGHS | 402 | 165 | 3 | 5905 |
| CP-SAT | 308 | 71 | 2 | 6419 |

**Allarmi**: nessuno.

**Le preferenze (ora di entrata e di uscita, ore buche).** 473 orari: 185 le rispettano tutte; negli altri 288 in media 23.0 giornate di docente fuori su 127; il minimo è dimostrato in 308.

| Dove tutti e due hanno un orario (309 casi) | HiGHS | CP-SAT |
|---|---|---|
| Giornate fuori dalle preferenze in tutto | 10764 | 6626 |
| Casi in cui ha l'orario migliore | 0 | 309 |
| Casi in cui dimostra il minimo | 0 | 144 |

**La staffetta.** In 412 casi CP-SAT, che non aveva ancora un orario, è ripartito dal primo di HiGHS: in 21 è arrivato a rispettare tutte le preferenze, in 309 ha finito con un orario migliore di quello di HiGHS, in 103 peggiore.

**Senza risposta** (1): seme 38, 7 classi.

Dove ha risposto uno solo dei due:

| Caso | Esito | HiGHS | CP-SAT |
|---|---|---|---|
| seme 0, 3 classi | trovato | trovato 1.1 s | fermato 1.1 s |
| seme 0, 5 classi | trovato | fermato 5.8 s | trovato 5.8 s |
| seme 0, 6 classi | trovato | fermato 5.1 s | trovato 5.1 s |
| seme 0, 7 classi | trovato | trovato 1.1 s | fermato 1.1 s |
| seme 0, 9 classi | trovato | fermato 22.4 s | trovato 22.4 s |
| seme 0, 11 classi | trovato | fermato 15.9 s | trovato 15.9 s |
| seme 0, 13 classi | trovato | trovato 1.4 s | fermato 1.4 s |
| seme 1, 3 classi | trovato | trovato 0.8 s | fermato 0.8 s |
| seme 1, 4 classi | trovato | fermato 6.4 s | trovato 6.4 s |
| seme 1, 5 classi | trovato | fermato 5.9 s | trovato 5.9 s |
| seme 1, 6 classi | impossibile | impossibile 0.7 s | limite di tempo 30.7 s |
| seme 1, 11 classi | trovato | fermato 13.6 s | trovato 13.6 s |
| seme 2, 3 classi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 2, 4 classi | trovato | fermato 4.8 s | trovato 4.8 s |
| seme 2, 5 classi | trovato | trovato 1.0 s | fermato 1.0 s |
| seme 2, 6 classi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 2, 7 classi | impossibile | limite di tempo 30.5 s | impossibile 8.6 s |
| seme 2, 8 classi | trovato | trovato 0.9 s | fermato 0.9 s |
| seme 2, 9 classi | trovato | fermato 8.8 s | trovato 8.8 s |
| seme 3, 3 classi | trovato | fermato 1.5 s | trovato 1.5 s |
| seme 3, 5 classi | trovato | trovato 0.9 s | fermato 0.9 s |
| seme 3, 6 classi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 3, 7 classi | trovato | trovato 1.0 s | fermato 1.0 s |
| seme 3, 13 classi | trovato | trovato 1.6 s | fermato 1.6 s |
| seme 3, 14 classi | trovato | fermato 17.8 s | trovato 17.8 s |
| seme 4, 8 classi | trovato | trovato 1.0 s | fermato 1.0 s |
| seme 4, 9 classi | trovato | fermato 26.7 s | trovato 26.7 s |
| seme 4, 11 classi | trovato | fermato 30.3 s | trovato 30.3 s |
| seme 4, 13 classi | trovato | fermato 9.7 s | trovato 9.7 s |
| seme 5, 3 classi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 5, 4 classi | trovato | trovato 0.6 s | fermato 0.6 s |
| seme 5, 5 classi | trovato | fermato 7.4 s | trovato 7.4 s |
| seme 5, 6 classi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 5, 7 classi | trovato | fermato 6.4 s | trovato 6.4 s |
| seme 5, 8 classi | trovato | trovato 1.1 s | fermato 1.1 s |
| seme 5, 9 classi | trovato | fermato 11.7 s | trovato 11.7 s |
| seme 5, 14 classi | trovato | trovato 1.0 s | fermato 1.0 s |
| seme 6, 4 classi | trovato | trovato 0.6 s | fermato 0.6 s |
| seme 6, 6 classi | trovato | fermato 16.4 s | trovato 16.4 s |
| seme 6, 7 classi | trovato | trovato 0.9 s | fermato 0.9 s |
| seme 6, 8 classi | trovato | fermato 8.1 s | trovato 8.1 s |
| seme 6, 10 classi | trovato | trovato 0.8 s | fermato 0.8 s |
| seme 7, 3 classi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 7, 6 classi | trovato | fermato 6.4 s | trovato 6.4 s |
| seme 7, 7 classi | trovato | fermato 5.5 s | trovato 5.5 s |
| seme 7, 8 classi | trovato | trovato 0.8 s | fermato 0.8 s |
| seme 7, 9 classi | trovato | trovato 1.1 s | fermato 1.1 s |
| seme 7, 10 classi | trovato | trovato 0.8 s | fermato 0.8 s |
| seme 7, 13 classi | trovato | trovato 1.5 s | fermato 1.5 s |
| seme 8, 4 classi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 8, 12 classi | trovato | trovato 1.2 s | fermato 1.2 s |
| seme 8, 13 classi | trovato | trovato 1.6 s | fermato 1.6 s |
| seme 9, 5 classi | trovato | trovato 0.8 s | fermato 0.8 s |
| seme 9, 7 classi | trovato | trovato 1.0 s | fermato 1.0 s |
| seme 9, 8 classi | trovato | fermato 6.6 s | trovato 6.6 s |
| seme 9, 9 classi | trovato | fermato 9.7 s | trovato 9.7 s |
| seme 9, 11 classi | trovato | trovato 1.1 s | fermato 1.1 s |
| seme 10, 3 classi | trovato | trovato 0.8 s | fermato 0.8 s |
| seme 10, 5 classi | trovato | fermato 2.6 s | trovato 2.6 s |
| seme 10, 6 classi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 10, 11 classi | trovato | trovato 1.4 s | fermato 1.4 s |
| seme 10, 12 classi | trovato | trovato 1.4 s | fermato 1.4 s |
| seme 10, 13 classi | trovato | trovato 1.9 s | fermato 1.9 s |
| seme 11, 3 classi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 11, 5 classi | trovato | trovato 0.9 s | fermato 0.9 s |
| seme 11, 6 classi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 11, 7 classi | trovato | fermato 12.1 s | trovato 12.1 s |
| seme 11, 8 classi | trovato | fermato 13.8 s | trovato 13.8 s |
| seme 11, 9 classi | trovato | fermato 9.9 s | trovato 9.9 s |
| seme 11, 13 classi | trovato | trovato 1.8 s | fermato 1.8 s |
| seme 11, 14 classi | trovato | fermato 27.7 s | trovato 27.7 s |
| seme 12, 3 classi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 12, 5 classi | trovato | trovato 0.9 s | fermato 0.9 s |
| seme 12, 6 classi | trovato | fermato 7.0 s | trovato 7.0 s |
| seme 12, 8 classi | trovato | fermato 12.7 s | trovato 12.7 s |
| seme 12, 9 classi | trovato | trovato 1.3 s | fermato 1.3 s |
| seme 12, 10 classi | trovato | fermato 13.2 s | trovato 13.2 s |
| seme 13, 3 classi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 13, 4 classi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 13, 5 classi | trovato | fermato 3.3 s | trovato 3.3 s |
| seme 13, 7 classi | trovato | trovato 1.2 s | fermato 1.2 s |
| seme 13, 9 classi | trovato | trovato 1.1 s | fermato 1.1 s |
| seme 13, 11 classi | trovato | trovato 1.4 s | fermato 1.4 s |
| seme 14, 4 classi | trovato | fermato 6.8 s | trovato 6.8 s |
| seme 14, 5 classi | trovato | fermato 8.6 s | trovato 8.6 s |
| seme 14, 8 classi | trovato | trovato 1.1 s | fermato 1.1 s |
| seme 14, 12 classi | trovato | trovato 1.2 s | fermato 1.2 s |
| seme 14, 13 classi | trovato | fermato 12.8 s | trovato 12.8 s |
| seme 14, 14 classi | trovato | trovato 1.2 s | fermato 1.2 s |
| seme 15, 3 classi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 15, 4 classi | trovato | fermato 1.4 s | trovato 1.4 s |
| seme 15, 6 classi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 15, 7 classi | trovato | trovato 0.9 s | fermato 0.9 s |
| seme 15, 8 classi | trovato | trovato 0.8 s | fermato 0.8 s |
| seme 15, 13 classi | trovato | trovato 1.4 s | fermato 1.4 s |
| seme 16, 4 classi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 16, 6 classi | trovato | trovato 0.6 s | fermato 0.6 s |
| seme 16, 8 classi | trovato | trovato 0.9 s | fermato 0.9 s |
| seme 16, 9 classi | trovato | trovato 1.1 s | fermato 1.1 s |
| seme 16, 10 classi | trovato | trovato 0.9 s | fermato 0.9 s |
| seme 16, 11 classi | trovato | trovato 1.4 s | fermato 1.4 s |
| seme 16, 14 classi | trovato | trovato 1.1 s | fermato 1.1 s |
| seme 17, 4 classi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 17, 5 classi | trovato | trovato 0.9 s | fermato 0.9 s |
| seme 17, 6 classi | trovato | trovato 0.8 s | fermato 0.8 s |
| seme 17, 8 classi | trovato | fermato 4.9 s | trovato 4.9 s |
| seme 17, 12 classi | trovato | trovato 1.2 s | fermato 1.2 s |
| seme 17, 13 classi | trovato | fermato 22.8 s | trovato 22.8 s |
| seme 17, 14 classi | trovato | fermato 15.8 s | trovato 15.8 s |
| seme 18, 4 classi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 18, 6 classi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 18, 10 classi | trovato | trovato 0.9 s | fermato 0.9 s |
| seme 18, 13 classi | trovato | trovato 1.6 s | fermato 1.6 s |
| seme 18, 14 classi | trovato | trovato 1.1 s | fermato 1.1 s |
| seme 19, 4 classi | trovato | trovato 0.6 s | fermato 0.6 s |
| seme 19, 5 classi | trovato | fermato 5.4 s | trovato 5.4 s |
| seme 19, 10 classi | trovato | trovato 1.0 s | fermato 1.0 s |
| seme 19, 11 classi | trovato | trovato 1.4 s | fermato 1.4 s |
| seme 19, 13 classi | trovato | trovato 1.6 s | fermato 1.6 s |
| seme 19, 14 classi | trovato | trovato 1.1 s | fermato 1.1 s |
| seme 20, 3 classi | trovato | trovato 0.6 s | fermato 0.6 s |
| seme 20, 5 classi | trovato | trovato 0.8 s | fermato 0.8 s |
| seme 20, 6 classi | trovato | trovato 0.6 s | fermato 0.6 s |
| seme 20, 7 classi | trovato | trovato 1.0 s | fermato 1.0 s |
| seme 20, 8 classi | trovato | trovato 0.8 s | fermato 0.8 s |
| seme 20, 12 classi | trovato | trovato 0.9 s | fermato 0.9 s |
| seme 20, 14 classi | trovato | trovato 1.2 s | fermato 1.2 s |
| seme 21, 4 classi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 21, 5 classi | trovato | trovato 0.9 s | fermato 0.9 s |
| seme 21, 6 classi | trovato | fermato 3.0 s | trovato 3.0 s |
| seme 21, 7 classi | trovato | trovato 1.0 s | fermato 1.0 s |
| seme 21, 10 classi | trovato | trovato 0.8 s | fermato 0.8 s |
| seme 22, 3 classi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 22, 4 classi | trovato | trovato 0.6 s | fermato 0.6 s |
| seme 22, 5 classi | trovato | trovato 0.9 s | fermato 0.9 s |
| seme 22, 6 classi | trovato | fermato 4.0 s | trovato 4.0 s |
| seme 22, 7 classi | trovato | trovato 0.9 s | fermato 0.9 s |
| seme 22, 11 classi | trovato | trovato 1.2 s | fermato 1.2 s |
| seme 22, 14 classi | trovato | trovato 1.6 s | fermato 1.6 s |
| seme 23, 4 classi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 23, 6 classi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 23, 7 classi | trovato | fermato 9.5 s | trovato 9.5 s |
| seme 23, 11 classi | trovato | trovato 1.2 s | fermato 1.2 s |
| seme 24, 3 classi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 24, 5 classi | trovato | fermato 2.1 s | trovato 2.1 s |
| seme 24, 6 classi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 24, 11 classi | trovato | trovato 1.1 s | fermato 1.1 s |
| seme 24, 12 classi | trovato | trovato 1.2 s | fermato 1.2 s |
| seme 24, 14 classi | trovato | fermato 9.9 s | trovato 9.9 s |
| seme 25, 5 classi | trovato | trovato 0.8 s | fermato 0.8 s |
| seme 25, 6 classi | trovato | trovato 0.6 s | fermato 0.6 s |
| seme 25, 7 classi | trovato | trovato 0.8 s | fermato 0.8 s |
| seme 25, 8 classi | trovato | trovato 0.8 s | fermato 0.8 s |
| seme 25, 9 classi | trovato | fermato 15.6 s | trovato 15.6 s |
| seme 25, 12 classi | trovato | trovato 1.5 s | fermato 1.5 s |
| seme 25, 14 classi | trovato | trovato 0.9 s | fermato 0.9 s |
| seme 26, 4 classi | trovato | trovato 0.6 s | fermato 0.6 s |
| seme 26, 5 classi | trovato | trovato 1.0 s | fermato 1.0 s |
| seme 26, 7 classi | trovato | fermato 8.1 s | trovato 8.1 s |
| seme 26, 9 classi | trovato | trovato 1.1 s | fermato 1.1 s |
| seme 26, 10 classi | trovato | trovato 0.8 s | fermato 0.8 s |
| seme 26, 13 classi | trovato | trovato 1.5 s | fermato 1.5 s |
| seme 26, 14 classi | trovato | trovato 1.1 s | fermato 1.1 s |
| seme 27, 3 classi | trovato | fermato 2.0 s | trovato 2.0 s |
| seme 27, 4 classi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 27, 5 classi | trovato | trovato 0.9 s | fermato 0.9 s |
| seme 27, 7 classi | trovato | fermato 8.8 s | trovato 8.8 s |
| seme 27, 10 classi | trovato | trovato 0.9 s | fermato 0.9 s |
| seme 27, 13 classi | trovato | trovato 1.6 s | fermato 1.6 s |
| seme 28, 4 classi | trovato | trovato 0.6 s | fermato 0.6 s |
| seme 28, 5 classi | trovato | trovato 0.8 s | fermato 0.8 s |
| seme 28, 6 classi | trovato | fermato 2.8 s | trovato 2.8 s |
| seme 28, 7 classi | trovato | trovato 0.9 s | fermato 0.9 s |
| seme 28, 11 classi | trovato | trovato 1.2 s | fermato 1.2 s |
| seme 28, 12 classi | trovato | trovato 0.9 s | fermato 0.9 s |
| seme 28, 14 classi | trovato | fermato 14.3 s | trovato 14.3 s |
| seme 29, 5 classi | trovato | trovato 0.8 s | fermato 0.8 s |
| seme 29, 6 classi | trovato | fermato 2.0 s | trovato 2.0 s |
| seme 29, 8 classi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 29, 9 classi | trovato | fermato 9.1 s | trovato 9.1 s |
| seme 29, 12 classi | trovato | trovato 0.9 s | fermato 0.9 s |
| seme 29, 14 classi | trovato | trovato 0.8 s | fermato 0.8 s |
| seme 30, 3 classi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 30, 6 classi | trovato | fermato 4.8 s | trovato 4.8 s |
| seme 30, 8 classi | trovato | fermato 9.1 s | trovato 9.1 s |
| seme 30, 10 classi | trovato | trovato 0.9 s | fermato 0.9 s |
| seme 30, 12 classi | trovato | fermato 12.5 s | trovato 12.5 s |
| seme 30, 13 classi | trovato | trovato 1.4 s | fermato 1.4 s |
| seme 31, 6 classi | trovato | trovato 0.6 s | fermato 0.6 s |
| seme 31, 7 classi | trovato | fermato 5.4 s | trovato 5.4 s |
| seme 31, 8 classi | trovato | trovato 0.8 s | fermato 0.8 s |
| seme 31, 9 classi | trovato | trovato 1.1 s | fermato 1.1 s |
| seme 31, 10 classi | trovato | trovato 0.8 s | fermato 0.8 s |
| seme 31, 11 classi | trovato | fermato 13.4 s | trovato 13.4 s |
| seme 31, 13 classi | trovato | trovato 1.4 s | fermato 1.4 s |
| seme 32, 4 classi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 32, 5 classi | trovato | trovato 1.0 s | fermato 1.0 s |
| seme 32, 6 classi | trovato | trovato 0.8 s | fermato 0.8 s |
| seme 32, 7 classi | impossibile | limite di tempo 30.5 s | impossibile 8.8 s |
| seme 32, 8 classi | trovato | trovato 0.9 s | fermato 0.9 s |
| seme 32, 9 classi | trovato | trovato 1.4 s | fermato 1.4 s |
| seme 32, 12 classi | trovato | trovato 1.2 s | fermato 1.2 s |
| seme 33, 3 classi | trovato | fermato 5.5 s | trovato 5.5 s |
| seme 33, 5 classi | trovato | trovato 1.0 s | fermato 1.0 s |
| seme 33, 9 classi | trovato | trovato 1.4 s | fermato 1.4 s |
| seme 33, 14 classi | trovato | trovato 1.3 s | fermato 1.3 s |
| seme 34, 5 classi | trovato | fermato 6.0 s | trovato 6.0 s |
| seme 34, 7 classi | trovato | fermato 4.9 s | trovato 4.9 s |
| seme 34, 9 classi | trovato | trovato 1.2 s | fermato 1.2 s |
| seme 34, 11 classi | trovato | trovato 1.2 s | fermato 1.2 s |
| seme 34, 12 classi | trovato | fermato 11.3 s | trovato 11.3 s |
| seme 34, 13 classi | trovato | trovato 1.4 s | fermato 1.4 s |
| seme 34, 14 classi | trovato | trovato 1.0 s | fermato 1.0 s |
| seme 35, 7 classi | trovato | trovato 1.1 s | fermato 1.1 s |
| seme 35, 10 classi | trovato | trovato 0.9 s | fermato 0.9 s |
| seme 35, 11 classi | trovato | trovato 1.2 s | fermato 1.2 s |
| seme 35, 13 classi | trovato | trovato 1.4 s | fermato 1.4 s |
| seme 36, 4 classi | trovato | fermato 3.3 s | trovato 3.3 s |
| seme 36, 5 classi | trovato | fermato 3.8 s | trovato 3.8 s |
| seme 36, 6 classi | trovato | trovato 0.6 s | fermato 0.6 s |
| seme 36, 7 classi | trovato | fermato 8.0 s | trovato 8.0 s |
| seme 36, 8 classi | trovato | fermato 9.3 s | trovato 9.3 s |
| seme 36, 11 classi | trovato | trovato 1.4 s | fermato 1.4 s |
| seme 36, 12 classi | trovato | trovato 1.1 s | fermato 1.1 s |
| seme 37, 5 classi | trovato | fermato 2.6 s | trovato 2.6 s |
| seme 37, 11 classi | trovato | trovato 1.2 s | fermato 1.2 s |
| seme 37, 13 classi | trovato | trovato 1.3 s | fermato 1.3 s |
| seme 38, 3 classi | trovato | trovato 0.8 s | fermato 0.8 s |
| seme 38, 4 classi | trovato | trovato 0.8 s | fermato 0.8 s |
| seme 38, 9 classi | trovato | fermato 19.6 s | trovato 19.6 s |
| seme 38, 13 classi | trovato | trovato 1.8 s | fermato 1.8 s |
| seme 39, 4 classi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 39, 5 classi | trovato | trovato 1.0 s | fermato 1.0 s |
| seme 39, 6 classi | trovato | trovato 0.7 s | fermato 0.7 s |
| seme 39, 10 classi | trovato | fermato 10.2 s | trovato 10.2 s |
| seme 39, 13 classi | trovato | trovato 1.7 s | fermato 1.7 s |
## Le regole

9 scuole, 513 orari (giusti e rovinati a caso), ognuno giudicato dalla verifica, da CP-SAT, da HiGHS.

| | Orari | Solo questa regola | CP-SAT | HiGHS |
|---|---|---|---|---|
| Orari giusti: accettati | 63 | | 63 | 63 |
| Violano «Le ore»: rifiutati | 122 | 54 | 122 | 122 |
| Violano «Una classe per volta»: rifiutati | 98 | 54 | 98 | 98 |
| Violano «A scuola»: rifiutati | 101 | 54 | 101 | 101 |
| Violano «In una classe»: rifiutati | 108 | 45 | 108 | 108 |
| Violano «Le materie»: rifiutati | 11 | 8 | 11 | 11 |
| Violano «La giornata del docente»: rifiutati | 95 | 48 | 95 | 95 |
| Violano «La giornata della classe»: rifiutati | 95 | 54 | 95 | 95 |
| Violano «Le aule»: rifiutati | 9 | 4 | 9 | 9 |
| Violano «Le lezioni bloccate»: rifiutati | 30 | 21 | 30 | 30 |
| Preferenze: stesso conto | 35 | | 35 | 35 |

**Disaccordi**: nessuno.
