DROP TABLE IF EXISTS analyses;
DROP TABLE IF EXISTS matches;
DROP TABLE IF EXISTS mutations;

CREATE TABLE analyses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    sequence_length INTEGER NOT NULL,
    pattern TEXT NOT NULL,
    match_count INTEGER NOT NULL,
    dfa_time_ms REAL NOT NULL,
    nfa_time_ms REAL NOT NULL,
    sequence_sample TEXT,
    ref_sequence_sample TEXT,
    obs_sequence_sample TEXT,
    mutation_count INTEGER DEFAULT 0,
    summary_json TEXT
);

CREATE TABLE matches (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    analysis_id INTEGER NOT NULL,
    start_pos INTEGER NOT NULL,
    end_pos INTEGER NOT NULL,
    matched_subseq TEXT NOT NULL,
    FOREIGN KEY (analysis_id) REFERENCES analyses (id) ON DELETE CASCADE
);

CREATE TABLE mutations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    analysis_id INTEGER NOT NULL,
    mutation_type TEXT NOT NULL,
    position INTEGER NOT NULL,
    ref_base TEXT NOT NULL,
    obs_base TEXT NOT NULL,
    FOREIGN KEY (analysis_id) REFERENCES analyses (id) ON DELETE CASCADE
);
