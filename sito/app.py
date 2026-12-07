"""Il sito dell'orario: le pagine e i loro indirizzi. Mostra soltanto: i casi e gli orari li fa il programma
(orario/), che il sito lancia.

Ogni indirizzo qui fa poco: legge quello che arriva dal modulo della pagina, chiama prove.py o test.py, e torna a
una pagina. Quando qualcosa non si puo' fare, prove.py e test.py lo dicono con un ValueError: il suo testo diventa
il messaggio mostrato in cima alla pagina (flash)."""
import datetime
import json
import os

from flask import Flask, Response, abort, flash, jsonify, redirect, render_template, request, url_for

from orario import scuola as _regole
from orario.scuola import LEZIONI_AL_GIORNO, MAX_CLASSI

# i numeri delle regole, per la sezione «Regole» della pagina di una scuola
REGOLE = {'ore_di_seguito': _regole.ORE_DI_SEGUITO, 'materie_al_giorno': _regole.MATERIE_AL_GIORNO,
          'buche_al_giorno': _regole.BUCHE_AL_GIORNO, 'ore_per_una_buca': _regole.ORE_PER_UNA_BUCA,
          'lezioni_al_giorno': _regole.LEZIONI_AL_GIORNO, 'tetto_buche': _regole.TETTO_BUCHE,
          'ingresso_massimo': _regole.INGRESSO_MASSIMO, 'uscita_in_anticipo': _regole.USCITA_IN_ANTICIPO,
          'peso_massimo': _regole.PESO_MASSIMO}

from . import archivio, github, notte, programma, prove, scuole, test

MAX_CASI_PER_VOLTA = 2000     # quanti casi si possono aggiungere ai test in una volta


def numero(n):
    """Un numero con i punti delle migliaia."""
    return '{:,}'.format(n).replace(',', '.')


def crea_app():
    app = Flask(__name__)
    # la chiave serve solo ai messaggi che passano da una pagina all'altra (flash)
    app.secret_key = os.environ.get('SITO_SEGRETO') or os.urandom(16)
    # due filtri per le pagine: i numeri con i punti, e una data da un tempo in secondi
    app.jinja_env.filters['numero'] = numero
    app.jinja_env.filters['data'] = lambda t: datetime.datetime.fromtimestamp(t).strftime('%d/%m/%Y %H:%M')

    # ---- le prove: l'orario di una scuola, in tempo reale ----

    @app.route('/')
    def indice():
        return redirect(url_for('pagina_scuole'))

    @app.route('/prova/<int:n>')
    def prova(n):
        p = prove.prova(n)
        if not p:
            abort(404)
        # (per «Rifai» e per tornare ai dati: solo se la scuola c'e' ancora)
        return render_template('prova.html', p=p, tempo=p['info'].get('tempo') or prove.TEMPO,
                               c_e_la_scuola=scuole.scuola(p['info']['scuola']) is not None)

    @app.route('/prova/<int:n>/stato.json')
    def stato(n):
        p = prove.prova(n)
        if not p:
            abort(404)
        return jsonify(p['stato'])

    @app.route('/prova/<int:n>/stampa')
    def stampa(n):
        """L'orario di una prova da stampare: un foglio per classe e uno per docente."""
        p = prove.prova(n)
        if not p or not p['stato'].get('orario'):
            abort(404)
        return render_template('stampa.html', p=p)

    @app.route('/prova/<int:n>/blocca', methods=['POST'])
    def blocca(n):
        """Blocca nella scuola della prova le lezioni di alcune celle del suo orario. La pagina manda {"celle": [...]}
        in JSON; torna {"bloccate": quante, "problemi": [...]}, o {"errore"}."""
        p = prove.prova(n)
        if not p or not p['stato'].get('orario') or not p['stato'].get('scuola'):
            abort(404)
        celle = (request.get_json(silent=True) or {}).get('celle') or []
        try:
            quante, problemi = scuole.blocca(p['info']['scuola'], p['stato']['scuola'], p['stato']['orario'],
                                             [int(c) for c in celle])
        except (TypeError, ValueError) as e:
            return jsonify(errore=str(e)), 400
        return jsonify(bloccate=quante, problemi=problemi)

    @app.route('/ferma', methods=['POST'])
    def ferma():
        prove.ferma()
        return redirect(request.form.get('poi') or url_for('pagina_scuole'))

    @app.route('/prova/<int:n>/elimina', methods=['POST'])
    def elimina(n):
        """Elimina una prova, e torna alla pagina della sua scuola."""
        p = prove.prova(n)
        if not p:
            abort(404)
        try:
            prove.elimina(n)
        except ValueError as e:
            flash(str(e))
        return redirect(url_for('pagina_scuola', n=p['info']['scuola']))

    # ---- le scuole scritte a mano ----

    @app.route('/scuole')
    def pagina_scuole():
        # di ogni scuola anche la sua ultima prova: l'orario si vede gia' dall'elenco
        stanotte = notte.scelte()
        elenco = [dict(s, ultima=next(iter(prove.della_scuola(s['numero'])), None), stanotte=s['numero'] in stanotte)
                  for s in scuole.tutte()]
        return render_template('scuole.html', scuole=elenco, max_classi=MAX_CLASSI, archivio=archivio.db().nome)

    @app.route('/scuole/copia')
    def copia_scuole():
        """Tutte le scuole in un file da scaricare e tenere da parte (scuole.copia)."""
        nome = 'scuole-%s.json' % datetime.date.today().isoformat()
        return Response(json.dumps(scuole.copia(), ensure_ascii=False, indent=1), mimetype='application/json',
                        headers={'Content-Disposition': 'attachment; filename="%s"' % nome})

    @app.route('/scuole/carica', methods=['POST'])
    def carica_scuole():
        """Le scuole di un file di copia, aggiunte come scuole nuove (scuole.carica)."""
        try:
            file = request.files.get('file')
            if not file:
                raise ValueError('Scegli il file della copia.')
            try:
                contenuto = json.loads(file.read().decode('utf-8'))
            except (UnicodeDecodeError, ValueError):
                raise ValueError('Questo file non è una copia delle scuole fatta dal sito.')
            quante = scuole.carica(contenuto)
            flash('Caricate %d scuole dalla copia: sono in cima all\'elenco.' % quante)
        except ValueError as e:
            flash(str(e))
        return redirect(url_for('pagina_scuole'))

    @app.route('/scuole/nuova', methods=['POST'])
    def nuova_scuola():
        """Una scuola nuova: vuota, oppure con i dati di un caso casuale da cui partire."""
        f = request.form
        try:
            dati, nome = scuole.vuota(), f.get('nome') or ''
            if f.get('partenza') == 'casuale':
                # una scuola a caso non deve essere impossibile: se quella del seme chiesto lo e', si passa ai semi
                # dopo (programma.genera_possibile)
                seme, classi, ritardi = int(f.get('seme') or 0), int(f.get('classi') or 0), f.get('ritardi') == 'con'
                testo, usato = programma.genera_possibile(seme, classi, ritardi)
                dati = scuole.da_testo(testo)
                if not nome.strip():   # (senza un nome prende quello del suo caso)
                    nome = 'Seme %d, %d classi, %s ritardi' % (usato, classi, 'con' if ritardi else 'senza')
                if usato != seme:
                    flash('Con il seme %d non c\'è una scuola con un orario possibile%s: ho usato il seme %d.' % (
                        seme, '' if usato == seme + 1 else ', e nemmeno con i semi fino al %d' % (usato - 1), usato))
            n = scuole.nuova(nome, dati)
        except ValueError as e:
            flash(str(e))
            return redirect(url_for('pagina_scuole'))
        return redirect(url_for('pagina_scuola', n=n))

    @app.route('/scuola/<int:n>')
    def pagina_scuola(n):
        s = scuole.scuola(n)
        if not s:
            abort(404)
        return render_template('scuola.html', s=s, problemi=scuole.problemi(s['dati']), in_corso=prove.in_corso(),
                               prove=prove.della_scuola(n), tempo=prove.TEMPO,
                               stanotte=n in notte.scelte(), ore_di_notte=notte.TEMPO // 3600,
                               lezioni_al_giorno=LEZIONI_AL_GIORNO, regole=REGOLE)

    @app.route('/scuola/<int:n>/salva', methods=['POST'])
    def salva_scuola(n):
        """La pagina manda {"nome", "dati"} in JSON; torna {"problemi": [...]}, o {"errore"} se non si salva."""
        if not scuole.scuola(n):
            abort(404)
        corpo = request.get_json(silent=True) or {}
        try:
            return jsonify(problemi=scuole.salva(n, corpo.get('nome', ''), corpo.get('dati')))
        except ValueError as e:
            return jsonify(errore=str(e)), 400

    @app.route('/scuola/<int:n>/orario', methods=['POST'])
    def orario_scuola(n):
        """Fa l'orario della scuola, con i dati salvati: parte una prova."""
        s = scuole.scuola(n)
        if not s:
            abort(404)
        try:
            if scuole.problemi(s['dati']):
                raise ValueError('I dati hanno ancora dei problemi: sono elencati in cima alla pagina.')
            p = prove.avvia({'scuola': n, 'nome': s['nome']}, scuole.testo(s['dati']))
        except ValueError as e:
            flash(str(e))
            return redirect(url_for('pagina_scuola', n=n))
        return redirect(url_for('prova', n=p))

    @app.route('/scuola/<int:n>/notte', methods=['POST'])
    def notte_scuola(n):
        """Mette la scuola tra quelle di cui fare l'orario stanotte, o la toglie (notte.py)."""
        s = scuole.scuola(n)
        if not s:
            abort(404)
        if request.form.get('togli'):
            notte.togli(n)
        elif scuole.problemi(s['dati']):
            flash('I dati hanno ancora dei problemi: sono elencati in cima alla pagina.')
        else:
            notte.scegli(n)
        return redirect(url_for('pagina_scuola', n=n))

    @app.route('/scuola/<int:n>/elimina', methods=['POST'])
    def elimina_scuola(n):
        """Elimina la scuola e le sue prove."""
        try:
            for p in prove.della_scuola(n):
                prove.elimina(p['info']['numero'])
        except ValueError as e:
            flash(str(e))
            return redirect(url_for('pagina_scuola', n=n))
        notte.togli(n)
        scuole.elimina(n)
        return redirect(url_for('pagina_scuole'))

    # ---- i test: li esegue GitHub; qui si cambiano i casi e si leggono i risultati ----

    @app.route('/notturni')
    def pagina_di_prima():
        return redirect(url_for('pagina_test'))   # (l'indirizzo di quando si chiamavano «test notturni»)

    @app.route('/test')
    def pagina_test():
        return render_template('test.html', n=test.situazione(), max_secondi=test.MAX_SECONDI,
                               max_classi=MAX_CLASSI, repo=github.REPO)

    def _su_github(azione):
        """Fa l'azione (un cambiamento ai casi, cioe' un commit su GitHub) e torna alla pagina, con il suo messaggio."""
        try:
            flash(azione())
        except ValueError as e:
            flash(str(e))
        return redirect(url_for('pagina_test'))

    @app.route('/test/aggiungi', methods=['POST'])
    def aggiungi_test():
        """Aggiunge i casi con i semi e le classi negli intervalli scelti, senza ritardi, con, o tutti e due."""
        def aggiungi():
            f = request.form
            semi_da, semi_a, classi_da, classi_a = (int(f.get(k) or 0)
                                                    for k in ('semi_da', 'semi_a', 'classi_da', 'classi_a'))
            # senza, con, o tutti e due (ogni caso due volte)
            ritardi = {'senza': (0,), 'con': (1,)}.get(f.get('ritardi'), (0, 1))
            if not (0 <= semi_da <= semi_a and 1 <= classi_da <= classi_a <= MAX_CLASSI):
                raise ValueError('Semi da 0 in su e classi da 1 a %d, il primo numero non più grande del secondo.'
                                 % MAX_CLASSI)
            nuovi = [(s, c, r) for s in range(semi_da, semi_a + 1) for c in range(classi_da, classi_a + 1)
                     for r in ritardi]
            if len(nuovi) > MAX_CASI_PER_VOLTA:
                raise ValueError('Sono %s casi: al massimo %s per volta.'
                                 % (numero(len(nuovi)), numero(MAX_CASI_PER_VOLTA)))
            aggiunti = test.aggiungi(nuovi)
            return 'Aggiunti %s casi (%s c\'erano già). GitHub li esegue dalla prossima esecuzione.' % (
                numero(aggiunti), numero(len(nuovi) - aggiunti))
        return _su_github(aggiungi)

    @app.route('/test/togli', methods=['POST'])
    def togli_test():
        """Toglie i casi scelti: arrivano in `casi` come «seme-classi-ritardi», separati da virgole."""
        def togli():
            scelti = [tuple(int(x) for x in c.split('-')) for c in (request.form.get('casi') or '').split(',') if c]
            test.togli(scelti)
            return 'Tolti %s casi.' % numero(len(scelti))
        return _su_github(togli)

    @app.route('/test/impostazioni', methods=['POST'])
    def impostazioni_test():
        """Il tempo di ogni caso."""
        def imposta():
            tempo = int(request.form.get('secondi') or 0)
            test.imposta(tempo)
            return 'Dalla prossima esecuzione ogni caso ha al massimo %d secondi.' % tempo
        return _su_github(imposta)

    @app.route('/test/esegui', methods=['POST'])
    def esegui_test():
        """Chiede a GitHub di eseguire i test adesso."""
        def esegui():
            github.esegui()
            return 'GitHub ha avviato i test: i risultati arrivano qui dopo circa 40 minuti.'
        return _su_github(esegui)

    # se il database non risponde (o un'altra cosa che il sito dice con un ValueError, fuori da dove la si aspetta):
    # una pagina con il messaggio, invece dell'errore del server
    @app.errorhandler(ValueError)
    def non_si_puo(e):
        return render_template('errore.html', messaggio=str(e)), 503

    # all'avvio del sito: le prove sui casi casuali, di quando c'era la scheda «Prove», si buttano; quelle finite
    # mentre il sito era spento vanno nell'archivio; e parte l'orologio delle scuole di cui fare l'orario di notte
    try:
        prove.togli_senza_scuola()
        prove.sincronizza()
    except ValueError as e:   # (il database non risponde: il sito parte lo stesso, e le pagine lo diranno)
        print(e)
    notte.all_avvio()
    return app
