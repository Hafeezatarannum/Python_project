# Pure Python implementation of Needleman-Wunsch algorithm


class MutationDetector:
    MATCH_SCORE = 2
    MISMATCH_SCORE = -1
    GAP_PENALTY = -2

    @classmethod
    def align_and_detect(cls, ref_seq, obs_seq):
        """
        Performs Needleman-Wunsch global alignment between reference and observed DNA sequences.
        Detects substitutions, insertions, and deletions with exact genomic positions.
        """
        ref_seq = ref_seq.upper().strip()
        obs_seq = obs_seq.upper().strip()

        n = len(ref_seq)
        m = len(obs_seq)

        if n == 0 or m == 0:
            return {
                'valid': False,
                'error': 'Reference or observed sequence is empty.',
                'mutations': [],
                'counts': {'substitution': 0, 'insertion': 0, 'deletion': 0, 'total': 0}
            }

        # Initialize scoring matrix (n+1) x (m+1)
        score_matrix = [[0] * (m + 1) for _ in range(n + 1)]

        for i in range(n + 1):
            score_matrix[i][0] = i * cls.GAP_PENALTY
        for j in range(m + 1):
            score_matrix[0][j] = j * cls.GAP_PENALTY

        # Fill matrix
        for i in range(1, n + 1):
            for j in range(1, m + 1):
                match_val = cls.MATCH_SCORE if ref_seq[i - 1] == obs_seq[j - 1] else cls.MISMATCH_SCORE
                diag = score_matrix[i - 1][j - 1] + match_val
                up = score_matrix[i - 1][j] + cls.GAP_PENALTY
                left = score_matrix[i][j - 1] + cls.GAP_PENALTY
                score_matrix[i][j] = max(diag, up, left)

        # Traceback
        align_ref = []
        align_obs = []
        i, j = n, m

        while i > 0 or j > 0:
            if i > 0 and j > 0:
                match_val = cls.MATCH_SCORE if ref_seq[i - 1] == obs_seq[j - 1] else cls.MISMATCH_SCORE
                if score_matrix[i][j] == score_matrix[i - 1][j - 1] + match_val:
                    align_ref.append(ref_seq[i - 1])
                    align_obs.append(obs_seq[j - 1])
                    i -= 1
                    j -= 1
                    continue

            if i > 0 and (j == 0 or score_matrix[i][j] == score_matrix[i - 1][j] + cls.GAP_PENALTY):
                align_ref.append(ref_seq[i - 1])
                align_obs.append('-')
                i -= 1
            else:
                align_ref.append('-')
                align_obs.append(obs_seq[j - 1])
                j -= 1

        align_ref.reverse()
        align_obs.reverse()

        # Classify mutations & calculate match visual
        mutations = []
        match_symbol_line = []

        ref_pos = 0
        obs_pos = 0
        matches_count = 0
        substitutions_count = 0
        insertions_count = 0
        deletions_count = 0

        for k in range(len(align_ref)):
            r_char = align_ref[k]
            o_char = align_obs[k]

            if r_char != '-':
                ref_pos += 1
            if o_char != '-':
                obs_pos += 1

            if r_char == o_char:
                match_symbol_line.append('|')
                matches_count += 1
            elif r_char != '-' and o_char != '-':
                match_symbol_line.append('*')
                substitutions_count += 1
                mutations.append({
                    'type': 'Substitution',
                    'position': ref_pos,
                    'ref_base': r_char,
                    'obs_base': o_char,
                    'details': f"SNP at pos {ref_pos}: {r_char} → {o_char}"
                })
            elif r_char == '-' and o_char != '-':
                match_symbol_line.append('+')
                insertions_count += 1
                mutations.append({
                    'type': 'Insertion',
                    'position': ref_pos,
                    'ref_base': '-',
                    'obs_base': o_char,
                    'details': f"Insertion after pos {ref_pos}: +{o_char}"
                })
            elif r_char != '-' and o_char == '-':
                match_symbol_line.append('-')
                deletions_count += 1
                mutations.append({
                    'type': 'Deletion',
                    'position': ref_pos,
                    'ref_base': r_char,
                    'obs_base': '-',
                    'details': f"Deletion at pos {ref_pos}: -{r_char}"
                })

        aligned_ref_str = "".join(align_ref)
        aligned_obs_str = "".join(align_obs)
        alignment_symbols = "".join(match_symbol_line)

        align_len = len(aligned_ref_str)
        identity_percent = round((matches_count / align_len) * 100, 2) if align_len > 0 else 0.0

        return {
            'valid': True,
            'alignment_score': score_matrix[n][m],
            'alignment_length': align_len,
            'aligned_ref': aligned_ref_str,
            'aligned_obs': aligned_obs_str,
            'alignment_symbols': alignment_symbols,
            'identity_percent': identity_percent,
            'mutations': mutations,
            'counts': {
                'substitution': substitutions_count,
                'insertion': insertions_count,
                'deletion': deletions_count,
                'total': len(mutations),
                'matches': matches_count
            }
        }
