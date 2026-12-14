import os
import json
import time
import io
from flask import Flask, render_template, request, jsonify, send_file, flash, redirect, url_for

from config import Config
import database
from core.parser import DNAParser
from core.dfa import PatternDFA
from core.nfa import PatternNFA
from core.mutation import MutationDetector
from core.report_generator import ReportGenerator

app = Flask(__name__)
app.config.from_object(Config)

# Ensure database is initialized on startup
with app.app_context():
    if not os.path.exists(Config.DATABASE):
        database.init_db()

@app.route('/')
def dashboard():
    history = database.get_history(limit=5)
    return render_template('dashboard.html', history=history)

@app.route('/analyzer')
def dna_analyzer():
    return render_template('dna_analyzer.html')

@app.route('/dfa')
def dfa_page():
    return render_template('dfa.html')

@app.route('/nfa')
def nfa_page():
    return render_template('nfa.html')

@app.route('/mutation')
def mutation_page():
    return render_template('mutation.html')

@app.route('/results')
def results_page():
    analysis_id = request.args.get('id', type=int)
    analysis = None
    if analysis_id:
        analysis = database.get_analysis_by_id(analysis_id)
    return render_template('results.html', analysis=analysis)

@app.route('/reports')
def reports_page():
    analysis_id = request.args.get('id', type=int)
    history = database.get_history(limit=50)
    selected_analysis = None
    if analysis_id:
        selected_analysis = database.get_analysis_by_id(analysis_id)
    elif history:
        selected_analysis = database.get_analysis_by_id(history[0]['id'])

    return render_template('reports.html', history=history, selected=selected_analysis)

@app.route('/history')
def history_page():
    history = database.get_history(limit=100)
    return render_template('history.html', history=history)

@app.route('/about')
def about_page():
    return render_template('about.html')

# API Endpoints
@app.route('/api/analyze', methods=['POST'])
def api_analyze():
    data = request.json or {}
    raw_sequence = data.get('sequence', '')
    pattern = data.get('pattern', 'ATG').upper().strip()
    title = data.get('title', 'DNA Pattern Analysis')
    save_to_db = data.get('save', True)

    if not pattern or not all(c in ['A', 'T', 'G', 'C'] for c in pattern):
        return jsonify({'valid': False, 'error': 'Pattern must consist only of valid DNA nucleotides: A, T, G, C.'}), 400

    # Parse & validate sequence
    parsed = DNAParser.parse(raw_sequence)
    if not parsed['valid']:
        return jsonify(parsed), 400

    sequence = parsed['sequence']

    # Execute DFA Search
    dfa = PatternDFA(pattern)
    dfa_result = dfa.search(sequence, record_steps=True, max_steps=500)
    dfa_formal = dfa.get_formal_definition()
    dfa_graph = dfa.get_graph_data()

    # Execute NFA Search
    nfa = PatternNFA(pattern)
    nfa_result = nfa.search(sequence, record_steps=True, max_steps=500)
    nfa_formal = nfa.get_formal_definition()
    nfa_graph = nfa.get_graph_data()

    # Optional mutation analysis if ref and obs provided
    mutation_result = None
    ref_seq = data.get('ref_sequence')
    obs_seq = data.get('obs_sequence')
    if ref_seq and obs_seq:
        mutation_result = MutationDetector.align_and_detect(ref_seq, obs_seq)

    # Metrics dictionary
    dfa_metrics = {
        'time_ms': dfa_result['time_ms'],
        'states_count': dfa_result['states_count'],
        'transitions_count': dfa_result['transitions_count']
    }
    nfa_metrics = {
        'time_ms': nfa_result['time_ms'],
        'states_count': nfa_result['states_count'],
        'transitions_count': nfa_result['transitions_count']
    }

    match_data = {
        'matches': dfa_result['matches'],
        'nucleotide_counts': parsed['counts'],
        'gc_content': parsed['gc_content'],
        'at_content': parsed['at_content']
    }

    analysis_id = None
    if save_to_db:
        analysis_id = database.save_analysis(
            title=title,
            sequence=sequence,
            pattern=pattern,
            match_results=match_data,
            dfa_metrics=dfa_metrics,
            nfa_metrics=nfa_metrics,
            ref_seq=ref_seq,
            obs_seq=obs_seq,
            mutation_results=mutation_result
        )

    return jsonify({
        'valid': True,
        'analysis_id': analysis_id,
        'title': title,
        'pattern': pattern,
        'sequence': sequence,
        'parsed': parsed,
        'dfa': {
            'result': dfa_result,
            'formal': dfa_formal,
            'graph': dfa_graph,
            'transition_table': dfa.transition_table
        },
        'nfa': {
            'result': nfa_result,
            'formal': nfa_formal,
            'graph': nfa_graph,
            'transition_table': nfa.transition_table
        },
        'mutation': mutation_result
    })

@app.route('/api/mutate', methods=['POST'])
def api_mutate():
    data = request.json or {}
    ref_seq = data.get('ref_sequence', '')
    obs_seq = data.get('obs_sequence', '')

    res = MutationDetector.align_and_detect(ref_seq, obs_seq)
    if not res['valid']:
        return jsonify(res), 400
    return jsonify(res)

@app.route('/api/sample/<filename>')
def api_sample(filename):
    allowed_files = {
        'lambda_phage': 'lambda_phage.fasta',
        'brca1_exon': 'brca1_exon.txt',
        'sars_cov2': 'sars_cov2_spike.fasta'
    }

    if filename not in allowed_files:
        return jsonify({'error': 'Sample file not found.'}), 404

    filepath = os.path.join(Config.SAMPLE_DIR, allowed_files[filename])
    if not os.path.exists(filepath):
        return jsonify({'error': 'Sample file missing on server.'}), 404

    with open(filepath, 'r') as f:
        content = f.read()

    return jsonify({'filename': allowed_files[filename], 'content': content})

@app.route('/reports/download/pdf/<int:analysis_id>')
def download_pdf(analysis_id):
    analysis = database.get_analysis_by_id(analysis_id)
    if not analysis:
        flash('Analysis record not found.', 'danger')
        return redirect(url_for('reports_page'))

    pdf_buffer = ReportGenerator.generate_pdf(analysis)
    filename = f"DNA_Automata_Report_{analysis_id}_{analysis['pattern']}.pdf"

    return send_file(
        pdf_buffer,
        mimetype='application/pdf',
        as_attachment=True,
        download_name=filename
    )

@app.route('/reports/download/csv/<int:analysis_id>')
def download_csv(analysis_id):
    analysis = database.get_analysis_by_id(analysis_id)
    if not analysis:
        flash('Analysis record not found.', 'danger')
        return redirect(url_for('reports_page'))

    csv_content = ReportGenerator.generate_csv(analysis)
    buffer = io.BytesIO()
    buffer.write(csv_content.encode('utf-8'))
    buffer.seek(0)

    filename = f"DNA_Automata_Matches_{analysis_id}_{analysis['pattern']}.csv"
    return send_file(
        buffer,
        mimetype='text/csv',
        as_attachment=True,
        download_name=filename
    )

@app.route('/history/delete/<int:analysis_id>', methods=['POST'])
def delete_history(analysis_id):
    database.delete_analysis(analysis_id)
    flash('Analysis record deleted successfully.', 'success')
    return redirect(url_for('history_page'))

if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=5000)
