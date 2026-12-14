import time

class PatternNFA:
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
        Builds non-deterministic transition table delta(state, symbol) -> set(next_states).
        State 0 accepts any character to remain in state 0 (loop), and transitions to state 1 if symbol == P[0].
        State i transitions to state i+1 on symbol == P[i].
        """
        delta = {}
        for q in self.states:
            delta[q] = {}
            for a in self.ALPHABET:
                next_set = set()
                if q == 0:
                    # Self-loop on state 0 for pattern search anywhere
                    next_set.add(0)
                    if self.m > 0 and a == self.pattern[0]:
                        next_set.add(1)
                elif q < self.m:
                    if a == self.pattern[q]:
                        next_set.add(q + 1)
                elif q == self.m:
                    # Accepting state resets to 0 or loops
                    pass
                delta[q][a] = sorted(list(next_set))
        return delta

    def get_formal_definition(self):
        """
        Returns formal NFA 5-tuple representation M = (Q, Sigma, delta, q0, F).
        """
        formatted_delta = {}
        for q in self.states:
            formatted_delta[f"q{q}"] = {a: [f"q{ns}" for ns in self.transition_table[q][a]] for a in self.ALPHABET}

        return {
            'Q': [f"q{s}" for s in self.states],
            'Sigma': self.ALPHABET,
            'start_state': 'q0',
            'F': [f"q{s}" for s in self.accept_states],
            'tuple_string': f"M = (Q, Σ, δ, q₀, F) NFA where |Q| = {len(self.states)}, |Σ| = 4, q₀ = q₀, F = {{q{self.m}}}"
        }

    def get_graph_data(self):
        """
        Generates NFA nodes and directed edges for graph visualization.
        """
        nodes = []
        for s in self.states:
            is_accept = (s in self.accept_states)
            is_start = (s == self.start_state)
            nodes.append({
                'id': s,
                'label': f"q{s}",
                'title': f"NFA State q{s}",
                'is_start': is_start,
                'is_accept': is_accept,
                'shape': 'doubleCircle' if is_accept else 'circle'
            })

        # Group transitions
        edge_groups = {}
        for u in self.states:
            for char in self.ALPHABET:
                for v in self.transition_table[u][char]:
                    key = (u, v)
                    if key not in edge_groups:
                        edge_groups[key] = set()
                    edge_groups[key].add(char)

        edges = []
        for (u, v), chars in edge_groups.items():
            chars_label = ",".join(sorted(list(chars)))
            if u == 0 and v == 0:
                chars_label = "A,T,G,C"
            edges.append({
                'from': u,
                'to': v,
                'label': chars_label,
                'is_self_loop': (u == v)
            })

        return {'nodes': nodes, 'edges': edges}

    def search(self, sequence, record_steps=False, max_steps=1000):
        """
        Scans sequence using multi-state NFA simulation set.
        """
        start_time = time.perf_counter()
        matches = []
        state_history = []
        active_states = set([0])

        if record_steps:
            state_history.append({
                'step': 0,
                'index': -1,
                'char': 'START',
                'active_states': sorted(list(active_states)),
                'active_names': [f"q{s}" for s in sorted(list(active_states))],
                'is_accept': self.m in active_states
            })

        for i, char in enumerate(sequence):
            next_active = set([0])  # State 0 always active
            for s in active_states:
                for ns in self.transition_table[s].get(char, []):
                    next_active.add(ns)

            active_states = next_active

            if record_steps and len(state_history) < max_steps:
                state_history.append({
                    'step': i + 1,
                    'index': i,
                    'char': char,
                    'active_states': sorted(list(active_states)),
                    'active_names': [f"q{s}" for s in sorted(list(active_states))],
                    'is_accept': self.m in active_states
                })

            if self.m in active_states:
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

        total_nfa_transitions = sum(
            len(dest_list) 
            for q in self.states 
            for dest_list in self.transition_table[q].values()
        )

        return {
            'matches': matches,
            'match_count': len(matches),
            'time_ms': round(elapsed_ms, 4),
            'states_count': len(self.states),
            'transitions_count': total_nfa_transitions,
            'state_history': state_history if record_steps else []
        }
