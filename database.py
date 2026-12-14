import sqlite3
import json
from config import Config

def get_db():
    conn = sqlite3.connect(Config.DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    with open('schema.sql', 'r') as f:
        conn.executescript(f.read())
    conn.commit()
    conn.close()

def save_analysis(title, sequence, pattern, match_results, dfa_metrics, nfa_metrics, ref_seq=None, obs_seq=None, mutation_results=None):
    conn = get_db()
    cursor = conn.cursor()

    matches = match_results.get('matches', [])
    mutations = mutation_results.get('mutations', []) if mutation_results else []

    summary_data = {
        'nucleotide_counts': match_results.get('nucleotide_counts', {}),
        'gc_content': match_results.get('gc_content', 0),
        'at_content': match_results.get('at_content', 0),
        'dfa_states_count': dfa_metrics.get('states_count', 0),
        'nfa_states_count': nfa_metrics.get('states_count', 0)
    }

    cursor.execute('''
        INSERT INTO analyses (
            title, sequence_length, pattern, match_count, dfa_time_ms, nfa_time_ms,
            sequence_sample, ref_sequence_sample, obs_sequence_sample, mutation_count, summary_json
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        title,
        len(sequence),
        pattern,
        len(matches),
        dfa_metrics.get('time_ms', 0),
        nfa_metrics.get('time_ms', 0),
        sequence[:200] + ('...' if len(sequence) > 200 else ''),
        (ref_seq[:200] + ('...' if len(ref_seq) > 200 else '')) if ref_seq else None,
        (obs_seq[:200] + ('...' if len(obs_seq) > 200 else '')) if obs_seq else None,
        len(mutations),
        json.dumps(summary_data)
    ))

    analysis_id = cursor.lastrowid

    # Store up to 500 matches
    for m in matches[:500]:
        cursor.execute('''
            INSERT INTO matches (analysis_id, start_pos, end_pos, matched_subseq)
            VALUES (?, ?, ?, ?)
        ''', (analysis_id, m['start'], m['end'], m['subseq']))

    # Store mutations
    for mut in mutations[:500]:
        cursor.execute('''
            INSERT INTO mutations (analysis_id, mutation_type, position, ref_base, obs_base)
            VALUES (?, ?, ?, ?, ?)
        ''', (analysis_id, mut['type'], mut['position'], mut['ref_base'], mut['obs_base']))

    conn.commit()
    conn.close()
    return analysis_id

def get_history(limit=50):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM analyses ORDER BY created_at DESC LIMIT ?', (limit,))
    rows = cursor.fetchall()
    conn.close()
    history = []
    for r in rows:
        item = dict(r)
        if item.get('summary_json'):
            try:
                item['summary'] = json.loads(item['summary_json'])
            except Exception:
                item['summary'] = {}
        history.append(item)
    return history

def get_analysis_by_id(analysis_id):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM analyses WHERE id = ?', (analysis_id,))
    analysis_row = cursor.fetchone()
    if not analysis_row:
        conn.close()
        return None

    analysis = dict(analysis_row)
    if analysis.get('summary_json'):
        try:
            analysis['summary'] = json.loads(analysis['summary_json'])
        except Exception:
            analysis['summary'] = {}

    cursor.execute('SELECT * FROM matches WHERE analysis_id = ? ORDER BY start_pos ASC', (analysis_id,))
    matches = [dict(m) for m in cursor.fetchall()]

    cursor.execute('SELECT * FROM mutations WHERE analysis_id = ? ORDER BY position ASC', (analysis_id,))
    mutations = [dict(m) for m in cursor.fetchall()]

    conn.close()
    analysis['matches'] = matches
    analysis['mutations'] = mutations
    return analysis

def delete_analysis(analysis_id):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM analyses WHERE id = ?', (analysis_id,))
    conn.commit()
    conn.close()
