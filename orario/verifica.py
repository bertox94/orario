"""La verifica di un orario finito, indipendente dal metodo che lo ha fatto: legge solo la scuola e le celle e
ricontrolla da capo ogni regola di scuola.py. Se il metodo sbagliasse, qui si vedrebbe.

Come guarda: un giorno alla volta, e dentro il giorno un'ora alla volta e una classe alla volta. Quello che riguarda
una cella (prime ore, ora buca, ingresso e uscita, giorno libero preciso, una classe per volta, l'aula) si controlla
li'; quello che riguarda la giornata di un docente (le ore in una classe e se sono di seguito, le classi, le ore di
lezione, le ore buche) alla fine di ogni giorno; il giorno libero qualunque e le ore di ogni voce alla fine.
"""
from .scuola import (PREFERENZA, QUALUNQUE, buche_consentite, docenti_della_voce, fissa,
                     giornate_dopo_l_uscita, giornate_fuori_regola, giornate_prima_dell_entrata, ha_preferenze)

# le otto regole (scuola.py), nell'ordine in cui compaiono nel risultato; la nona solo se la scuola blocca delle lezioni
ORE, UNA_CLASSE_PER_VOLTA, A_SCUOLA, IN_UNA_CLASSE, MATERIE, GIORNATA_DEL_DOCENTE, GIORNATA_DELLA_CLASSE, AULE, \
    BLOCCATE = range(9)


def regole(scuola):
    """Le otto regole in parole, con i numeri di questa scuola: sono i nomi che si leggono nel risultato. Con le ore
    buche come preferenza la regola 6 dice solo quello che resta tassativo. Se la scuola blocca delle lezioni a mano,
    c'e' anche la nona."""
    s = scuola
    if s['ore_buche'] == PREFERENZA:
        buche = 'mai più di %d ore buche' % s['tetto_buche']
    else:
        buche = 'ore buche: nessuna fino a %d ore di lezione, al massimo %d da %d ore, e con %d la pausa è obbligatoria' % (
            s['ore_per_una_buca'] - 1, s['buche_al_giorno'], s['ore_per_una_buca'], s['lezioni_al_giorno'])
    materie = 'in un giorno un docente insegna al massimo %d materie diverse' % s['materie_al_giorno']
    return ('ogni lezione fa le sue ore, nella sua classe',
            'un docente è in una sola classe per volta',
            'un docente insegna solo quando è a scuola: %s%snon nel giorno libero' % (
                'dopo l\'ingresso (chi lo ha come vincolo), ' if s['entrata'] == PREFERENZA else 'dopo l\'ingresso, ',
                'prima dell\'uscita (chi la ha come vincolo), ' if s['uscita'] == PREFERENZA else 'prima dell\'uscita, '),
            'in una classe, in un giorno, un docente fa al massimo %d ore, di seguito' % s['ore_di_seguito'],
            materie,
            'in un giorno un docente fa al massimo %d ore di lezione; %s' % (s['lezioni_al_giorno'], buche),
            'in ogni classe le prime %d ore hanno lezione, e dopo un\'ora buca non c\'è più lezione' % s['obbligatorie'],
            'ogni lezione è in un\'aula del tipo giusto, e in un\'aula c\'è una classe per volta') + (
                ('la lezione bloccata a mano è dove è stata bloccata' if len(s['bloccate']) == 1 else
                 'le %d lezioni bloccate a mano sono dove sono state bloccate' % len(s['bloccate']),)
                if s.get('bloccate') else ())


def preferenza_in_parole(scuola):
    """La regola sulle ore buche dei docenti, in parole (quando e' una preferenza si legge accanto al suo conto)."""
    return 'ore buche dei docenti: nessuna fino a %d ore di lezione nel giorno, al massimo %d da %d ore, e con %d la pausa è obbligatoria' % (
        scuola['ore_per_una_buca'] - 1, scuola['buche_al_giorno'], scuola['ore_per_una_buca'], scuola['lezioni_al_giorno'])


def verifica(scuola, orario, aule):
    """Ricontrolla l'orario (una voce per cella; un numero negativo e' l'ora buca) e le sue aule (l'aula di ogni
    cella). Ritorna
    {"ok": 0 | 1, "controlli": [[regola, 0 | 1, dove], ...]}: per ogni regola se e' rispettata e, se non lo e', il
    primo punto in cui non lo e'.
    Quando la scuola ha delle regole come preferenza (scuola.py: le ore buche, l'ora di ingresso, l'ora di uscita), quelle non
    rendono l'orario non valido (delle ore buche resta tassativo il tetto), e nel risultato c'e' anche
    "preferenze": {"fuori": quante giornate di docente non rispettano una preferenza, "costo": le stesse, ognuna
    con il peso della sua preferenza (e' quello che si rende minimo), "giornate": su quante giornate di lezione,
    "elenco": [{"regola", "peso", "fuori", "dove": le prime 30 in parole}, ...]}."""
    giorni, ore, classi, docenti, voci = (scuola[x] for x in ('giorni', 'ore', 'classi', 'docenti', 'voci'))
    G, O, C, T = len(giorni), len(ore), len(classi), len(docenti)
    controlli = [[regola, 1, ''] for regola in regole(scuola)]

    def non_rispettata(regola, dove):
        # si scrive solo il primo punto in cui la regola non e' rispettata
        if controlli[regola][1]:
            controlli[regola][2] = dove
        controlli[regola][1] = 0

    fatte = [0] * len(voci)   # le ore di ogni voce nell'orario
    giorni_di = [set() for _ in range(T)]   # i giorni in cui ogni docente insegna
    # PASSO 1: un giorno alla volta
    for g in range(G):
        in_classe = {}        # nel giorno, per (docente, classe): le ore in cui c'e'
        sue_materie = {}      # nel giorno, per docente: le materie che insegna
        # PASSO 1a: cella per cella, le regole che si vedono guardando una cella
        for o in range(O):
            dove_e = {}       # in quest'ora: la classe dove ogni docente insegna
            chi_c_e = {}      # in quest'ora: la classe che c'e' in ogni aula
            for k in range(C):
                v = orario[(g * O + o) * C + k]
                buca_prima = o > 0 and orario[(g * O + o - 1) * C + k] < 0
                qui = '%s %s, %s' % (giorni[g], ore[o], classi[k])
                if v < 0:     # un'ora buca: non deve essere una delle prime ore
                    if o < scuola['obbligatorie']:
                        non_rispettata(GIORNATA_DELLA_CLASSE, '%s: non c\'è lezione' % qui)
                    continue
                # una lezione: deve essere una voce che esiste, e di questa classe
                if v >= len(voci) or voci[v][0] != k:
                    non_rispettata(ORE, '%s: una lezione che non è di questa classe' % qui)
                    continue
                fatte[v] += 1
                # l'aula: deve esistere, essere del tipo che la materia chiede, e non avere gia' un'altra classe
                a, materia = aule[(g * O + o) * C + k], scuola['materie'][voci[v][4]]
                if not 0 <= a < len(scuola['aule']):
                    non_rispettata(AULE, '%s: la lezione non ha un\'aula' % qui)
                else:
                    nome, tipo = scuola['aule'][a]
                    if tipo != materia[1]:
                        non_rispettata(AULE, '%s: %s è in %s, che è un\'aula di tipo «%s»: serve «%s»' % (
                            qui, materia[0], nome, tipo, materia[1]))
                    if a in chi_c_e:
                        non_rispettata(AULE, '%s %s: in %s ci sono %s e %s' % (
                            giorni[g], ore[o], nome, classi[chi_c_e[a]], classi[k]))
                    chi_c_e[a] = k
                if buca_prima:
                    non_rispettata(GIORNATA_DELLA_CLASSE, '%s: c\'è lezione dopo un\'ora buca' % qui)
                # i docenti della lezione: uno alla volta in una classe sola, non prima dell'ingresso; e si segna
                # l'ora per i conti di fine giornata
                for t in docenti_della_voce(voci[v]):
                    if t in dove_e:
                        non_rispettata(UNA_CLASSE_PER_VOLTA, '%s %s: %s è in %s e in %s' % (
                            giorni[g], ore[o], docenti[t][0], classi[dove_e[t]], classi[k]))
                    dove_e[t] = k
                    sue_materie.setdefault(t, set()).add(voci[v][4])
                    if o < docenti[t][1] and fissa(scuola, 'entrata', t):
                        non_rispettata(A_SCUOLA, '%s: %s c\'è, ma entra alle %s' % (
                            qui, docenti[t][0], ore[docenti[t][1]]))
                    if o >= docenti[t][2] and fissa(scuola, 'uscita', t):
                        non_rispettata(A_SCUOLA, '%s: %s c\'è, ma esce dopo le %s' % (
                            qui, docenti[t][0], ore[docenti[t][2] - 1]))
                    if g == docenti[t][3]:
                        non_rispettata(A_SCUOLA, '%s: %s c\'è, ma è il suo giorno libero' % (
                            qui, docenti[t][0]))
                    giorni_di[t].add(g)
                    in_classe.setdefault((t, k), []).append(o)
        # PASSO 1b: a giorno finito, la giornata di ogni docente: classe per classe quante ore e se sono di seguito,
        # poi quante classi e quante ore buche
        for t in range(T):
            sue_ore = set()   # le ore del giorno in cui insegna, in qualunque classe
            for k in range(C):
                sue = sorted(set(in_classe.get((t, k), ())))
                if not sue:
                    continue
                sue_ore.update(sue)
                if len(sue) > scuola['ore_di_seguito']:
                    non_rispettata(IN_UNA_CLASSE, '%s in %s, %s: %d ore, il massimo è %d' % (
                        docenti[t][0], classi[k], giorni[g], len(sue), scuola['ore_di_seguito']))
                # di seguito: tra la prima e l'ultima ci sono solo loro
                if sue[-1] - sue[0] + 1 != len(sue):
                    non_rispettata(IN_UNA_CLASSE, '%s in %s, %s: %d ore tra le %s e le %s, non di seguito' % (
                        docenti[t][0], classi[k], giorni[g], len(sue), ore[sue[0]], ore[sue[-1]]))
            quante_materie = len(sue_materie.get(t, ()))
            if quante_materie > scuola['materie_al_giorno']:
                non_rispettata(MATERIE, '%s, %s: %d materie, il massimo è %d' % (
                    docenti[t][0], giorni[g], quante_materie, scuola['materie_al_giorno']))
            if len(sue_ore) > scuola['lezioni_al_giorno']:
                non_rispettata(GIORNATA_DEL_DOCENTE, '%s, %s: %d ore di lezione, il massimo è %d' % (
                    docenti[t][0], giorni[g], len(sue_ore), scuola['lezioni_al_giorno']))
            # le ore buche: tra la prima e l'ultima lezione del giorno, le ore in cui non insegna. Quante ne puo'
            # avere dipende dalle ore che insegna quel giorno; chi fa il massimo delle ore deve avere la pausa
            buche = max(sue_ore) - min(sue_ore) + 1 - len(sue_ore) if sue_ore else 0
            poche, tante = buche_consentite(scuola, len(sue_ore))
            if scuola['ore_buche'] == PREFERENZA:   # come preferenza resta tassativo solo il tetto
                poche, tante = 0, scuola['tetto_buche']
            if sue_ore and buche > tante:
                non_rispettata(GIORNATA_DEL_DOCENTE, '%s, %s: %d ore buche con %d ore di lezione, il massimo è %d' % (
                    docenti[t][0], giorni[g], buche, len(sue_ore), tante))
            if sue_ore and buche < poche:
                non_rispettata(GIORNATA_DEL_DOCENTE, '%s, %s: %d ore di lezione senza un\'ora buca in mezzo' % (
                    docenti[t][0], giorni[g], len(sue_ore)))
    # PASSO 2: a settimana finita. Chi ha un giorno libero qualunque: almeno un giorno senza lezioni
    for t in range(T):
        if docenti[t][3] == QUALUNQUE and len(giorni_di[t]) == G:
            non_rispettata(A_SCUOLA, '%s insegna tutti i giorni: non ha un giorno libero' % docenti[t][0])
    # e ogni voce: nell'orario ci sono esattamente le sue ore
    for v, (k, a, b, quante, _) in enumerate(voci):
        if fatte[v] != quante:
            chi = docenti[a][0] + (' con ' + docenti[b][0] if b >= 0 else '')
            non_rispettata(ORE, '%s in %s: %d ore nell\'orario, devono essere %d' % (
                chi, classi[k], fatte[v], quante))
    # le lezioni bloccate: ognuna nella sua cella
    for v, g, o in scuola.get('bloccate', []):
        k, a, b, _, m = voci[v]
        if orario[(g * O + o) * C + k] != v:
            non_rispettata(BLOCCATE, '%s %s, %s: doveva esserci %s con %s, bloccata a mano' % (
                giorni[g], ore[o], classi[k], scuola['materie'][m][0],
                docenti[a][0] + (' e ' + docenti[b][0] if b >= 0 else '')))
    risultato = {'ok': int(all(c[1] for c in controlli)), 'controlli': controlli}
    # le preferenze: le giornate di docente che non rispettano una regola che la scuola ha come preferenza (non
    # tolgono la validita'). `fuori` dice quante sono, `costo` le pesa (e' quello che si rende minimo), `elenco` le
    # divide per regola
    if ha_preferenze(scuola):
        elenco, pesi = [], scuola['pesi']
        _, giornate_in_tutto = giornate_fuori_regola(scuola, orario)
        if scuola['ore_buche'] == PREFERENZA:
            fuori = giornate_fuori_regola(scuola, orario)[0]
            elenco.append({'regola': preferenza_in_parole(scuola), 'fuori': len(fuori), 'peso': pesi['ore_buche'],
                           'dove': ['%s, %s: %d ore di lezione, %d ore buche' % (docenti[t][0], giorni[g], quante, buche)
                                    for t, g, quante, buche in fuori[:30]]})
        if scuola['entrata'] == PREFERENZA:
            fuori = giornate_prima_dell_entrata(scuola, orario)
            elenco.append({'regola': 'un docente non ha lezione prima della sua ora di ingresso', 'fuori': len(fuori),
                           'peso': pesi['entrata'],
                           'dove': ['%s, %s: lezione alle %s, entra alle %s' % (
                               docenti[t][0], giorni[g], ore[ora], ore[docenti[t][1]]) for t, g, ora in fuori[:30]]})
        if scuola['uscita'] == PREFERENZA:
            fuori = giornate_dopo_l_uscita(scuola, orario)
            elenco.append({'regola': 'un docente non ha lezione dopo la sua ora di uscita', 'fuori': len(fuori),
                           'peso': pesi['uscita'],
                           'dove': ['%s, %s: lezione alle %s, esce dopo le %s' % (
                               docenti[t][0], giorni[g], ore[ora], ore[docenti[t][2] - 1]) for t, g, ora in fuori[:30]]})
        risultato['preferenze'] = {'fuori': sum(e['fuori'] for e in elenco), 'giornate': giornate_in_tutto,
                                   'costo': sum(e['fuori'] * e['peso'] for e in elenco), 'elenco': elenco}
    return risultato
