import time

class PatternDFA:
    ALPHABET = ['A', 'T', 'G', 'C']

    def __init__(self, pattern):
        self.pattern = pattern.upper()
        self.m = len(self.pattern)
        self.states = list(range(self.m + 1))  # States 0 to m
        self.start_state = 0
        self.accept_states = [self.m]
        self.transition_table = self._build_transition_table()

    def _build_transition_table(self):
        """
        Builds the standard string-matching DFA transition table delta(state, symbol).
        Uses exact prefix function matching for KMP automaton over Sigma = {A, T, G, C}.
        """
        delta = {}
        for q in self.states:
            delta[q] = {}
            for a in self.ALPHABET:
                if q < self.m and a == self.pattern[q]:
                    delta[q][a] = q + 1
                else:
                    # Find longest proper prefix of pattern that matches suffix of pattern[0:q] + a
                    prefix = self.pattern[:q] + a
                    next_state = 0
                    for k in range(len(prefix) - 1, 0, -1):
                        if self.pattern.startswith(prefix[-k:]):
                            next_state = k
                            break
                    delta[q][a] = next_state
        return delta

    def get_formal_definition(self):
        """
        Returns the 5-tuple M = (Q, Sigma, delta, q0, F) mathematical representation.
        """
        return {
            'Q': [f"q{s}" for s in self.states],
            'Sigma': self.ALPHABET,
            'start_state': 'q0',
            'F': [f"q{s}" for s in self.accept_states],
            'tuple_string': f"M = (Q, Σ, δ, q₀, F) where |Q| = {len(self.states)}, |Σ| = 4, q₀ = q₀, F = {{q{self.m}}}"
        }

    def get_graph_data(self):
        """
        Generates nodes and directed edges for UI visual rendering (e.g. Vis.js / Canvas).
        """
        nodes = []
        for s in self.states:
            is_accept = (s in self.accept_states)
            is_start = (s == self.start_state)
            prefix_match = self.pattern[:s] if s > 0 else 'ε'
            nodes.append({
                'id': s,
                'label': f"q{s}",
                'title': f"State q{s} (Match: '{prefix_match}')",
                'is_start': is_start,
                'is_accept': is_accept,
                'shape': 'doubleCircle' if is_accept else 'circle'
            })

        # Group transitions by (from_state, to_state) to combine character labels
        edge_groups = {}
        for u in self.states:
            for char, v in self.transition_table[u].items():
                key = (u, v)
                if key not in edge_groups:
                    edge_groups[key] = []
                edge_groups[key].append(char)

        edges = []
        for (u, v), chars in edge_groups.items():
            chars_label = ",".join(sorted(chars))
            edges.append({
                'from': u,
                'to': v,
                'label': chars_label,
                'is_self_loop': (u == v)
            })

        return {'nodes': nodes, 'edges': edges}

    def search(self, sequence, record_steps=False, max_steps=1000):
        """
        Scans a DNA sequence through the DFA.
        Returns match positions, processing time, state progression, and stats.
        """
        start_time = time.perf_counter()
        matches = []
        state_history = []
        current_state = 0

        if record_steps:
            state_history.append({
                'step': 0,
                'index': -1,
                'char': 'START',
                'state': current_state,
                'state_name': f"q{current_state}",
                'is_accept': current_state in self.accept_states
            })

        for i, char in enumerate(sequence):
            next_state = self.transition_table[current_state].get(char, 0)
            current_state = next_state

            if record_steps and len(state_history) < max_steps:
                state_history.append({
                    'step': i + 1,
                    'index': i,
                    'char': char,
                    'state': current_state,
                    'state_name': f"q{current_state}",
                    'is_accept': current_state in self.accept_states
                })

            if current_state == self.m:
                match_start = i - self.m + 1
                match_end = i
                matches.append({
                    'start': match_start,
                    'end': match_end,
                    'start_1based': match_start + 1,
                    'end_1based': match_end + 1,
                    'subseq': sequence[match_start:match_end + 1]
                })

        end_time = time.perf_counter()
        elapsed_ms = (end_time - start_time) * 1000.0

        return {
            'matches': matches,
            'match_count': len(matches),
            'time_ms': round(elapsed_ms, 4),
            'states_count': len(self.states),
            'transitions_count': len(self.states) * len(self.ALPHABET),
            'state_history': state_history if record_steps else []
        }
